# T963 — Dependency and image audit for v12.1.0

**ID:** T963
**Owner:** devops-engineer
**Status:** done
**Priority:** P0
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2026-12-09
**Completed:** 2026-12-09
**Based on:**
- `docs/plans/plan-232-next-release.md` (§ Task Decomposition, wave 1; Addendum 1)
- The user's words of 2026-12-09, verbatim: "release preparation go", "Approve (Recommended)", "v12.1.0, MINOR (Recommended)"

## 1. What and why

Write `docs/artifacts/mcp-pin-audit-next-v2.md` as plan-232 item 2 specifies, in the shape of `mcp-pin-audit-next-v1.md`: `python3 scripts/audit-mcp-pins.py audit --audit-level high --signatures` (no `--accept`), `audit-mcp-pins.py age`, `pip-audit` on the runtime locks and every `ci/requirements-*.txt`, the manual advisory reads per `docs/wiki/mcp-pin-bump-checklist.md` (including the status of Brave issue #377, batch P, and SEC-T925-01), the CI image digests read through the registry API (no Docker), and the CA scripts on the current images as far as runnable locally. Record each command, its exit code and the relevant output lines. Do not change any pin, lock or CI file: a needed change is reported as a finding for the orchestrator.

## 2. Output

`docs/artifacts/mcp-pin-audit-next-v2.md` only, committed on `agent/devops-engineer/T963` (worktree `../worktrees/agent-devops-engineer-T963`). Downloads only into a scratch directory you create under `/tmp/claude-1000/`.

## 3. Constraints

- Every commit message ends with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- No push, merge, tag or release.
- No ledger, brief or plan edits.
- No `docker`.
- Never open `tests/golden/held-out/`; recursive greps over `tests/` use `--exclude-dir=held-out`.
- Never read secrets, token files, `.env*`, or the user's `.claude/settings*.json` and `.vscode/*.json`.
- Token budget: 80k.

## 4. Acceptance criteria

- Every command named above was run, or its absence is explained.
- Every finding has a source link and a proposed grade.
- No pin, lock or CI file changed.
- These pass: `python3 docs/tasks/validate-tasks.py`, `timeout 300 python3 -m unittest tests.functional.test_link_integrity`.

## 5. Blocker protocol

Report each blocker with its type (`technical` | `dependency` | `unclear_requirements` | `external`) and severity (`critical` | `major` | `minor`). A new HIGH or an expired acceptance is reported at once.
