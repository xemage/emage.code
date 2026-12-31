# T998 — What `modify` does not block, and the Python floor 3.11

**ID:** T998
**Owner:** devops-engineer
**Status:** done
**Priority:** P1
**Tier:** standard
**Depends on:** —
**Affects:** —
**Debt ids:** SEC-T978-01, SEC-T978-03
**Created:** 2026-12-21
**Based on:**
- `docs/plans/plan-238-due-now-debt-y-ab.md` (§ Facts found while planning)
- `docs/artifacts/security-review-t978-batch-ad-v1.md` (SEC-T978-01, SEC-T978-03)
- The user's answer of 2026-12-21, verbatim: "3.11, checked once (Recommended)"

**Model:** Sonnet 5.5. **Worktree:** `/home/emage/Code/emage/worktrees/agent-devops-engineer-T998`, branch `agent/devops-engineer/T998`.

## 1. What and why

1. **SEC-T978-01.** The docs say what `GITLAB_PERMISSION_MODE=modify` blocks, but not that it leaves `update_protected_branch`, `rebase_merge_request` and `update_file_patch` allowed. The orchestrator read the code of the pinned server; the facts are in plan-238 § Facts. You put them into the docs with the texts below.
2. **SEC-T978-03.** `implementation/PREREQUISITES.md` requires "Python 3.10+", and 3.10 reached end of life in October 2026. The user chose 3.11. You check once that the scripts and the two MCP server locks work on 3.11, then change the text.

## 2. Read first

- plan-238 § Facts found while planning
- `implementation/PREREQUISITES.md` lines 1 to 10, § "Server-side limits" (around line 187 to 200) and the verification block near line 226
- `docs/wiki/mcp-servers.md` § GitLab token ("Server-side limit", around line 71) and the "GitLab grants" paragraph (around line 146)
- `docs/wiki/mcp-pin-bump-checklist.md` § 2 (the runtime lock lines, around line 27 to 29)
- `implementation/knowledge/mcp/servers.yaml` lines 83 to 92

## 3. Steps

### Step 1. SEC-T978-01 in `implementation/PREREQUISITES.md`

a) In the paragraph that starts "The generated `gitlab` entry sets `GITLAB_PERMISSION_MODE=modify`", after the sentence that ends "and it does not narrow create, update, push or merge tools.", insert:

> It also leaves three tools of 3.x allowed: `update_protected_branch`, which can lower a protected branch's access levels or allow force pushes, `rebase_merge_request`, which force-pushes a merge request's source branch, and `update_file_patch`, which commits a change to a file **(code of 3.1.2)**. No agent of this set holds them, but your own session, Opencode's built-in agents and your own agent files reach them once their toolset is active. Keep the token below the Maintainer role, or deny the three with `GITLAB_DENIED_TOOLS_REGEX` (below) (SEC-T978-01).

b) In the paragraph that starts "The pinned server reads five operator controls", after the sentence that ends "...marked **(README of 3.1.2)**, and where marked **(code)** also in that tarball's `build/` code; none was observed in a run of the server.", insert:

> The list of tools that `modify` refuses and the rules of `GITLAB_DENIED_TOOLS_REGEX` were read in the code of the same tarball on 2026-12-21 (plan-238; integrity of the npm tarball checked), marked **(code of 3.1.2)**.

c) In the table, row `GITLAB_PERMISSION_MODE`, column "What the README says it does": after "...teardown endpoints included **(README of 3.1.2)**" append:

> . In the code, `modify` refuses exactly the 40 names of `deleteTools` (33 `delete_` or `erase_` tools, `purge_dependency_proxy_cache` and the six teardown tools above); `update_protected_branch`, `rebase_merge_request`, `update_file_patch`, `protect_branch`, `merge_merge_request`, `push_files` and `update_default_branch` stay allowed **(code of 3.1.2)**

Same row, column "Limits and unverified points": after "Binds your own session in that client too" append:

> . Does not block `update_protected_branch`, `rebase_merge_request` or `update_file_patch` (SEC-T978-01)

d) Same table, row `GITLAB_DENIED_TOOLS_REGEX`. Replace the first sentence of the column "Limits and unverified points", "The README gives no syntax, case rule or match target (unverified); test a pattern against a scratch project before relying on it.", with:

> A JavaScript regular expression without flags, so case-sensitive, tested against each tool name; it matches anywhere in the name unless you anchor it, for example `^(update_protected_branch|rebase_merge_request|update_file_patch)$`. A matching tool is left out of the tool list, of `discover_tools` and of direct calls. At most 200 characters, only letters, digits, whitespace and `_|^$().*+?{}[]\:,-`, no nested quantifiers. **A pattern that breaks a rule is ignored with an error in the server log, and the server starts without the deny**, so read the log after you set one **(code of 3.1.2)**. Test a pattern against a scratch project before relying on it.

Keep the rest of that cell unchanged.

### Step 2. SEC-T978-01 in `docs/wiki/mcp-servers.md`

a) In the bullet "**Server-side limit.**", after the sentence "It does not stop a shell that holds the token from calling the API." insert:

> It also leaves `update_protected_branch`, `rebase_merge_request` and `update_file_patch` (new in 3.x) allowed **(code of 3.1.2)**: keep the token below the Maintainer role, or deny the three with `GITLAB_DENIED_TOOLS_REGEX` and the anchored pattern in `implementation/PREREQUISITES.md`, "Server-side limits" (SEC-T978-01).

Write the reference to `PREREQUISITES.md` in the link style this bullet already uses for that file.

b) In the "GitLab grants" paragraph:
- replace "`GITLAB_DENIED_TOOLS_REGEX` (a deny-list by pattern; the server's README gives no syntax or matching rules)" with "`GITLAB_DENIED_TOOLS_REGEX` (a deny-list by pattern: a case-sensitive JavaScript regular expression tested against each tool name; an invalid pattern is ignored, see PREREQUISITES)";
- after "`GITLAB_PERMISSION_MODE` takes `readonly`, `modify` or `full` (per the README of 3.1.2; not observed in a run, see PREREQUISITES)" insert "; `modify` does not block `update_protected_branch`, `rebase_merge_request` or `update_file_patch` (code of 3.1.2, SEC-T978-01)".

If a quoted text is not found word for word, stop and report (section 6).

### Step 3. The comment in `implementation/knowledge/mcp/servers.yaml`

In the comment above the `gitlab` entry, change "the server refuses\n    # every delete and teardown tool for every client." so that it reads: "the server refuses every delete and teardown tool for every client, but not `update_protected_branch`, `rebase_merge_request` or `update_file_patch` (SEC-T978-01)." Keep the comment lines under 120 characters and keep the `#` prefix. Change no YAML value.

Then run `node implementation/scripts/sync.mjs --root implementation --check` and `python3 implementation/scripts/generate-registry.py --check`. If either reports drift, run the generator without `--check` (`node implementation/scripts/sync.mjs --root implementation`, `python3 implementation/scripts/generate-registry.py`), and list every file it changed in your report. A change to a file outside `implementation/` is a blocker (stop).

### Step 4. SEC-T978-03: the check on Python 3.11

Use a scratch directory outside the repository for everything in this step:

```bash
SCR=/tmp/claude-1000/s/670097500169/scratchpad/t998-py311
mkdir -p "$SCR"
export UV_PYTHON_INSTALL_DIR="$SCR/python" UV_CACHE_DIR="$SCR/uv-cache" PYTHONPYCACHEPREFIX="$SCR/pycache"
uv python install 3.11
PY=$(uv python find 3.11); "$PY" --version
```

Then, from the worktree root, each with `timeout 600`, and keep the exit code and the last lines of each:

1. `"$PY" -I -m compileall -q implementation/scripts implementation/runtime scripts` (syntax of every shipped and maintainer script on 3.11)
2. `"$PY" -I implementation/scripts/check.py --root implementation`
3. `"$PY" -I implementation/scripts/generate-registry.py --check`
4. `"$PY" -I implementation/scripts/package.py list --root implementation`
5. For each of `implementation/runtime/security/requirements-mcp-server.lock.txt` and `implementation/runtime/memory/requirements-mcp-server.lock.txt`:
   ```bash
   uv venv --python "$PY" "$SCR/venv-<name>"
   uv pip install --python "$SCR/venv-<name>/bin/python" --require-hashes -r <lock>
   "$SCR/venv-<name>/bin/python" -I -c "import mcp; print('mcp ok')"
   ```
   and `"$SCR/venv-<name>/bin/python" -I -m py_compile <the server's entry file>`. Find the entry file from the `command`/`args` of the server's entry in `implementation/knowledge/mcp/servers.yaml`.
6. The unit tests that cover these scripts, on 3.11: create `"$SCR/venv-ci"` with `"$PY"`, install `ci/requirements-ci.txt` with `--require-hashes`, then run `CI=true timeout 600 "$SCR/venv-ci/bin/python" -m unittest <modules>` for the test modules found by `grep -lE 'check\.py|package\.py|generate-registry|requirements-mcp-server' tests/functional/*.py`. If `ci/requirements-ci.txt` does not install on 3.11, record the error line and skip this point; that is not a blocker.

A step that fails because of Python 3.11 (a syntax or import error, a package without a 3.11 build) is a blocker: stop, change no text, and report (section 6).

### Step 5. SEC-T978-03: the text

Only if Step 4 had no blocker:

- `implementation/PREREQUISITES.md` § Required, replace the Python line with:
  > - **Python 3.11+** — for `check.py`, `package.py`, registry generation and the `security-audit` and `memory` MCP servers. Python 3.10 reached end of life in October 2026 and is not supported (SEC-T978-03). CI runs 3.12; 3.11 was checked once on 2026-12-21 (plan-238, T998).

  Adjust the list of what needs Python if Step 4 showed it differently, and use the date of your run.
- The verification block: `python3 --version        # ≥ 3.10` becomes `python3 --version        # ≥ 3.11` (keep the alignment).
- `docs/wiki/mcp-pin-bump-checklist.md` § 2: in the `uv pip compile` command, `--python-version 3.10` becomes `--python-version 3.11`, and add after that line's sentence: "The locks in the tree were compiled for 3.10 and install on 3.11 (checked in plan-238, T998); the next regeneration compiles for 3.11 (SEC-T978-03)."
- Search the live docs for other statements of the floor: `grep -rn --exclude-dir=held-out -E 'Python 3\.10|3\.10\+|>= ?3\.10|≥ ?3\.10' README.md CONTRIBUTING.md implementation/*.md implementation/knowledge docs/wiki`. Change each that states a floor; list each in your report. Do not change `docs/artifacts/`, `docs/releases/`, `docs/plans/`, `docs/tasks/` or `tests/`.
- If a test pins one of the changed texts (`grep -rn --exclude-dir=held-out -E 'Python 3\.10|3\.10\+|python-version 3\.10' tests`), report it as a blocker instead of changing the test.

### Step 6. Check and commit

```bash
python3 docs/tasks/validate-tasks.py
CI=true timeout 900 python3 -m unittest tests.functional.test_link_integrity tests.functional.test_root_install_parity tests.functional.test_context_size
node implementation/scripts/sync.mjs --root implementation --check
python3 implementation/scripts/generate-registry.py --check
python3 implementation/scripts/check-maturity.py --root implementation
git diff --stat
```

Expected: every command exits 0; `git diff --stat` lists only the files of section 4. Then one commit: `docs(security): what modify does not block, and Python 3.11 as the floor (T998)`, with a body that names SEC-T978-01 and SEC-T978-03, ending with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## 4. Rules

- Change only: `implementation/PREREQUISITES.md`, `docs/wiki/mcp-servers.md`, `docs/wiki/mcp-pin-bump-checklist.md`, the comment in `implementation/knowledge/mcp/servers.yaml`, files that the generators of Step 3 rewrite inside `implementation/`, and other live docs found in Step 5.
- No `docker`. No paid API call. Install nothing outside `$SCR`. Do not run the full test suite.
- Never open `tests/golden/held-out/`; use `--exclude-dir=held-out` in every recursive grep over `tests/`. Never read `.env*`, credential or token files, or the user's settings files.
- No push, no merge, no edit of the plan, this brief, the task lists or `docs/tracked-debt.md`. Do not estimate your token use.

## 5. Acceptance criteria

- The commands of Step 6 exit 0.
- The texts of Steps 1 to 3 are in the files word for word, apart from the link form in Step 2a.
- Step 4 has a result line for each of its points 1 to 6 (or the reason a point was skipped).
- No file outside section 4 changed.

## 6. Blocker protocol

Stop and report (type, severity, step, full output) if a quoted text is not found word for word, if a check of Step 4 fails because of 3.11, if a test pins a changed text, or if a generator changes a file outside `implementation/`.

## 7. Report

The commit hash; for Step 4 one line per point with the exit code; the files that Step 3's generators changed (if any); the other floor statements of Step 5; decisions you made inside the brief, one line each.
