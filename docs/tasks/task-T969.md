# T969 — QA gate for v13.0.0

**ID:** T969
**Owner:** qa-engineer
**Status:** done
**Priority:** P0
**Tier:** standard
**Depends on:** T967
**Affects:** —
**Created:** 2026-12-10
**Completed:** 2026-12-10
**Based on:**
- `docs/plans/plan-232-next-release.md` (§ Task Decomposition item 8; Addenda 1 to 10)
- The user's words, verbatim: "release preparation go"; "Approve (Recommended)"; "Yes, probe first (Recommended)"; "v13.0.0, MAJOR (Recommended)" (2026-12-10); "Accept for v13.0.0 (Recommended)" (SEC-T660-01 and SEC-T665-01, 2026-12-10)

## 1. What and why

Carry out plan-232 § Task Decomposition item 8, for `v13.0.0`, on `release/v13.0.0` at the commit named in the dispatch message. The full suite, the golden suite and the scorecard; `verify-release-docs.py --tag v13.0.0` (only the pending verdict lines may remain), `check-version-consistency.py`, `check-main-develop-drift.py`; a fresh install and an `--update` from v12.0.0 on a throwaway target under `/tmp/claude-1000/`, including the A-01 to A-05 refusals and MI-1.

## 2. Output

`docs/artifacts/qa-gate-release-v13-v1.md`, committed on `agent/qa-engineer/T969` (worktree `../worktrees/agent-qa-engineer-T969`).

## 3. Constraints

- Read-only review: no source, document or ledger edit; your artifact is your only output.
- Every commit message ends with the `Co-Authored-By:` trailer of the model that does the work.
- No push, merge, tag or release. No `docker`.
- Never open `tests/golden/held-out/`; recursive greps over `tests/` use `--exclude-dir=held-out`.
- Never read secrets, token files, `.env*`, or the user's `.claude/settings*.json` and `.vscode/*.json`.
- Token budget: 120k.

## 4. Acceptance criteria

- Each command with its exit code; a verdict PASS, CONDITIONAL_PASS or FAIL with findings `QA-T969-NN`.

## 5. Blocker protocol

Report each blocker with its type and severity.
