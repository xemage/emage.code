# T1004 — Remove the MCP server `supabase`

**ID:** T1004
**Owner:** devops-engineer
**Status:** done
**Priority:** P1
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2026-12-21
**Based on:**
- `docs/plans/plan-239-benchmark-pilot.md`, Addendum 1
- The user's answer of 2026-12-21, verbatim: "A but first remove supabase"
- `docs/tasks/task-T991.md` (how plan-237 removed `filesystem`, `git` and `sequential-thinking`: the model for this task)

**Model:** Sonnet 5.5. **Worktree:** `/home/emage/Code/emage/worktrees/agent-devops-engineer-T998`, branch `agent/devops-engineer/T998` (merge request E; the branch already holds T998, T999 and T1002, do not change their files beyond what this removal needs).

## 1. What and why

The user decided to remove the MCP server `supabase` (`@supabase/mcp-server-supabase`, an `extended` server that needs `SUPABASE_ACCESS_TOKEN`) from emage.code before the benchmark pilot. No agent holds a `supabase` tool. Remove it the way T991 removed three servers: the source entry, every live statement about it, the tests' expectations, the generated files; and declare the difference to the installed copy in the repository root. **Do not refresh the root**: that needs the user's approval, and the orchestrator does it.

## 2. Read first

- `docs/tasks/task-T991.md` in full (its steps 3 to 5 are your steps 3 to 5) and the T991 commit (`git log --all --oneline --grep='T991'`, then `git show --stat <hash>`), to see which kinds of files a server removal touched
- `docs/wiki/mcp-servers.md` § "Servers removed after v13" (T991's migration text)
- `implementation/knowledge/mcp/servers.yaml`

## 3. Steps

**Step 1. Find every live mention.**

```bash
grep -rIn --exclude-dir=held-out --exclude-dir=node_modules --exclude-dir=.git -i 'supabase' . \
  | grep -vE '^\./(\.[a-z]+/|docs/(artifacts|releases|plans|tasks|checkpoints)/|implementation/\.[a-z]+/|implementation/registry/)' \
  | grep -vE '^\./(AGENTS\.md|CLAUDE\.md|\.mcp\.json)'
```

The excluded paths are generated (the platform folders, the registry, the root copy) or immutable records. Every other hit is yours to handle. Also check `docs/tracked-debt.md`: do not edit it (the orchestrator does), but list each row that names `supabase` or `SUPABASE_ACCESS_TOKEN` in your report.

**Step 2. Change the sources.**
- `implementation/knowledge/mcp/servers.yaml`: remove the `supabase` entry and every mention in comments or lists (for example a `denyUnlessGranted` or exemption list).
- Live docs (`implementation/AGENTS.md`, `implementation/PREREQUISITES.md`, `implementation/SECURITY.md`, `README.md`, `docs/wiki/*.md` and any other hit of Step 1): remove `supabase` from server lists and counts, and correct sentences that name it (for example "a non-exempt server that no agent lists (…, supabase)"). Correct every server count that the removal changes.
- `docs/wiki/mcp-servers.md` § "Servers removed after v13": add `supabase` with what changes for a user: the server is gone from every generated configuration; a user who wants it adds their own entry (name the pinned package `@supabase/mcp-server-supabase@0.13.0` and its `SUPABASE_ACCESS_TOKEN`); what `install.sh --update` does with a user-owned entry of that name (check `scripts/install.sh` and the merge code; do not guess); on Opencode, whether a generated agent still denies `supabase_*` (check the generator after Step 3). Cite the user's decision as "the user's decision of 2026-12-21 (plan-239)".
- `scripts/audit-mcp-pins.py` and any other script that lists the npm pins: remove the package.
- Tests in `tests/functional/` that expect the server, its pin or the counts: change them to the new numbers. Do not weaken a test: change only the expected values and lists.

**Step 3. Write the derived files** (T991 step 3):

```bash
node implementation/scripts/sync.mjs --root implementation > /dev/null && python3 implementation/scripts/generate-registry.py > /dev/null && echo generated
```

**Step 4. Measure the always-loaded text** (T991 step 4): `python3 scripts/context_size.py --json`. Report both numbers; they may fall a little. Do not change `tests/_baselines/context-size.json`.

**Step 5. Declare the root drift** (T991 step 5, the same script, writing `tests/_baselines/root-install-drift.json` with every path that differs between the root and a fresh install, and a `note` that names T1004, plan-239 and "root refresh pending the user's approval"). Do not run `scripts/install.sh`.

**Step 6. Check.**

```bash
python3 docs/tasks/validate-tasks.py
node implementation/scripts/sync.mjs --root implementation --check
python3 implementation/scripts/generate-registry.py --check
python3 implementation/scripts/check-maturity.py --root implementation
python3 -m tests.functional.test_root_install_parity --print-drift | python3 -c 'import json,sys; print(len(json.load(sys.stdin)), "drift paths")'
CI=true timeout 900 python3 -m unittest tests.functional.test_link_integrity tests.functional.test_root_install_parity tests.functional.test_context_size \
  $(grep -rlE --exclude-dir=held-out -i 'supabase|server count|n_servers|len\(servers' tests/functional/*.py | sed 's#/#.#g; s#\.py$##' | sort -u)
```

Expected: exit 0 everywhere. If `ci/js/node_modules` is missing, run `npm ci --ignore-scripts --prefix ci/js` first.

**Step 7. Commit.** One commit: `feat(mcp)!: remove the supabase MCP server (T1004)`, with a body that says why (the user's decision of 2026-12-21, plan-239 Addendum 1), the new server count, and a `BREAKING CHANGE:` footer, ending with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## 4. Rules

- Do not edit: the root copy (`AGENTS.md`, `CLAUDE.md`, `.mcp.json`, `.claude/`, `.opencode/`, `.cline/`, `.clinerules/`, `.github/` at the top level), `docs/artifacts/`, `docs/releases/`, `docs/plans/`, `docs/tasks/`, `docs/checkpoints/`, `docs/tracked-debt.md`, `docs/benchmarks/`. Generated folders change only through Step 3.
- No `docker`. No paid API call. No `scripts/install.sh`. Do not run the full test suite.
- Never open `tests/golden/held-out/`; use `--exclude-dir=held-out` in every recursive grep over `tests/`. Never read `.env*`, credential or token files, or the user's settings files.
- No push, no merge. Do not estimate your token use.

## 5. Acceptance criteria

- Step 1's search, run again after Step 7, finds no live mention except the new migration text and lines that only record history.
- Step 6 exits 0 everywhere; `sync.mjs --check` shows no drift; the drift baseline lists exactly the paths that differ.
- The commit changes no file of section 4's "do not edit" list.

## 6. Blocker protocol

Stop and report (type, severity, step, full output) if an agent's source tool list names `supabase`, if a test would have to be weakened rather than updated, if a generator changes a file outside `implementation/`, or if the removal needs a change in a file of section 4's list.

## 7. Report

The commit hash; the files changed by kind (source, docs, scripts, tests, generated count); the new server count; the two context-size numbers; the number of drift paths; the `docs/tracked-debt.md` rows that name `supabase`; decisions you made inside the brief, one line each.
