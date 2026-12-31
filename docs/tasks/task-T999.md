# T999 — Batch AB: user-name check, `taskMap` parameters, the SEC-T856-02 recheck

**ID:** T999
**Owner:** devops-engineer
**Status:** done
**Priority:** P1
**Tier:** standard
**Depends on:** —
**Affects:** —
**Debt ids:** SEC-T867-03, TL-T876-02, SEC-T856-02
**Created:** 2026-12-21
**Based on:**
- `docs/plans/plan-238-due-now-debt-y-ab.md`
- `docs/tracked-debt.md`, batch AB (rows SEC-T856-02, SEC-T867-03, TL-T876-02)

**Model:** Sonnet 5.5. **Worktree:** `/home/emage/Code/emage/worktrees/agent-devops-engineer-T999`, branch `agent/devops-engineer/T999`.

## 1. What and why

1. **SEC-T867-03.** `T861EvidenceRedactionTests` in `tests/functional/test_mcp_agent_denials.py` must find the local user name in evidence files. Today the user-name pattern is `/<user>/`, and in the artifact `.md` it counts only when a path-segment character follows. So `"/srv/<user>"` or `/srv/<user> ` (a quote, a space or the end of the line after the name) passes. The user name never appears in the artifact's own Redaction line (that line says `/<username>/`), so it needs no exception there.
2. **TL-T876-02.** `taskMap(slug, data, sourceTools, cfg, agentNames)` in `implementation/scripts/sync.mjs` has 5 parameters; the standard is 4.
3. **SEC-T856-02.** Point 2 changes the Opencode permission generator, which is this item's trigger. What is due is a check that the docs and the counts still hold (T862 ruled that the parent directory is not denied), not a new deny. The orchestrator found all counts matching before your change (plan-238 § Facts); you repeat it after.

## 2. Read first

- `tests/functional/test_mcp_agent_denials.py` lines 1470 to 1560 (`EVIDENCE_PATH_LEAKS`, `PATH_SEGMENT_FOLLOWS`, `evidence_leak_patterns`, `T861EvidenceRedactionTests`)
- `implementation/scripts/sync.mjs` lines 700 to 735 (`taskMap`) and 1360 to 1375 (`patternMaps`, its only caller)
- `docs/wiki/mcp-servers.md` § Opencode, bullets "Built-in tools denied unless granted" to "Evidence runs: the redaction rule"

## 3. Steps

### Step 1. SEC-T867-03

a) In `tests/functional/test_mcp_agent_denials.py`, add below `PATH_SEGMENT_FOLLOWS`:

```python
# SEC-T867-03: the local user name counts as a path segment when no name character follows it (a slash, a quote, a
# space, a bracket or the end of the line), in a raw file and in the artifact .md alike. `.` and `-` count as name
# characters, so the repository name in a URL is not a hit.
USER_SEGMENT_ENDS = r"(?![A-Za-z0-9_.-])"
```

b) Replace the body of `evidence_leak_patterns` with (keep its docstring and add one sentence to it: "The user-name pattern is the same in both, SEC-T867-03."):

```python
    fixed = [leak + PATH_SEGMENT_FOLLOWS for leak in EVIDENCE_PATH_LEAKS] if artifact else list(EVIDENCE_PATH_LEAKS)
    return fixed + ([re.escape(f"/{user}") + USER_SEGMENT_ENDS] if len(user) > 2 else [])
```

c) Add this test method to `T861EvidenceRedactionTests`:

```python
    def test_user_name_counts_whatever_follows_it(self):
        """SEC-T867-03: a quote, a space or the end of the line after the user name is still a leak."""
        hits = ["/srv/someone/x", '"/srv/someone"', "'/srv/someone' ", "/srv/someone ", "see /srv/someone",
                "(/srv/someone)"]
        misses = ["/srv/someone.code/x", "/srv/someoneelse/x", "/srv/someone-x/y", "someone"]
        for artifact in (False, True):
            patterns = evidence_leak_patterns("someone", artifact)
            for sample in hits:
                with self.subTest(sample=sample, artifact=artifact):
                    self.assertTrue(evidence_leaks(sample, patterns))
            for sample in misses:
                with self.subTest(sample=sample, artifact=artifact):
                    self.assertEqual(evidence_leaks(sample, patterns), [])
```

d) Run `CI=true timeout 600 python3 -m unittest tests.functional.test_mcp_agent_denials`. Then, to show the new test can fail, put the old body back in a scratch copy of the file outside the repository and run the new method there against it; it must fail. Report both results. If the real-evidence test `test_no_scratch_path_in_raw_files_or_artifact_newer_than_v3` fails, stop: do not change an evidence file; report the file and line (section 6).

e) In `docs/wiki/mcp-servers.md`, bullet "**Evidence runs: the redaction rule (T861, SEC-T856-01).**", after the sentence "In the `.md`, which names these prefixes in its own Redaction line, a match counts only when a path-segment character follows the prefix." insert: "The local user name counts in both, also when a quote, a space or the end of the line follows it (SEC-T867-03)."

### Step 2. TL-T876-02

In `implementation/scripts/sync.mjs`:
- `function taskMap(slug, data, sourceTools, cfg, agentNames) {` becomes `function taskMap(slug, data, cfg, agentNames) {`, and its first line becomes `const sourceTools = sourceToolList(data);`, followed by the existing lines unchanged.
- In `patternMaps`, `taskMap(slug, data, source, cfg, agentNames)` becomes `taskMap(slug, data, cfg, agentNames)`.

Change nothing else. Then:

```bash
node implementation/scripts/sync.mjs --root implementation --check
python3 implementation/scripts/generate-registry.py --check
CI=true timeout 900 python3 -m unittest tests.functional.test_mcp_agent_denials tests.functional.test_function_size $(grep -lE 'sync\.mjs' tests/functional/test_*.py | grep -iE 'opencode|denial|permission|manifest|function_size' | sed 's#/#.#g; s#\.py$##' | sort -u)
```

All must exit 0 and `--check` must report no drift: the generated files are byte-identical.

### Step 3. SEC-T856-02 recheck

Run, from the worktree root:

```bash
d=implementation/.opencode/agents
echo "agents: $(ls $d/*.md | wc -l)"
for k in 'bash: deny' 'edit: deny' 'edit: allow' 'webfetch: deny' 'websearch: deny' 'task: deny' 'read:' 'external_directory:'; do
  echo "$k: $(grep -l -E "^\s+$k" $d/*.md | wc -l)"; done
```

Expected: agents 28; `bash: deny` 13; `edit: deny` 8; `edit: allow` 20; `webfetch: deny` 6; `websearch: deny` 6; `task: deny` 26; `read:` 13; `external_directory:` 13. Compare each with `docs/wiki/mcp-servers.md` § Opencode. A difference is a finding: report it; do not change the docs for it.

### Step 4. Check and commit

```bash
python3 docs/tasks/validate-tasks.py
CI=true timeout 600 python3 -m unittest tests.functional.test_link_integrity
git diff --stat
```

Expected: exit 0; `git diff --stat` lists only `tests/functional/test_mcp_agent_denials.py`, `implementation/scripts/sync.mjs` and `docs/wiki/mcp-servers.md`. Then one commit: `fix(test): user-name check whatever follows, taskMap with four parameters (T999)`, with a body that names SEC-T867-03, TL-T876-02 and the SEC-T856-02 counts, ending with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## 4. Rules

- Change only the three files of Step 4.
- No `docker`. No paid API call. Do not run the full test suite.
- Never open `tests/golden/held-out/`; use `--exclude-dir=held-out` in every recursive grep over `tests/`. Never read `.env*`, credential or token files, or the user's settings files. Do not print the content of an evidence file beyond the one line of a hit.
- No push, no merge, no edit of the plan, this brief, the task lists or `docs/tracked-debt.md`. Do not estimate your token use.

## 5. Acceptance criteria

- The commands of Steps 1d, 2 and 4 give the expected results; the new test fails against the old body.
- The counts of Step 3 are reported with the comparison.
- No file outside the list of Step 4 changed.

## 6. Blocker protocol

Stop and report (type, severity, step, full output) if the real-evidence test fails, if `sync.mjs --check` reports drift after Step 2, or if you would have to change another file.

## 7. Report

The commit hash; the results of Steps 1d, 2 and 4; the counts of Step 3 with the comparison; decisions you made inside the brief, one line each.
