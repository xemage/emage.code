# T970 — Tech-lead review by area for v13.0.0

**ID:** T970
**Owner:** tech-lead
**Status:** done
**Priority:** P0
**Tier:** judgment
**Depends on:** T967
**Affects:** —
**Created:** 2026-12-10
**Completed:** 2026-12-10
**Based on:**
- `docs/plans/plan-232-next-release.md` (§ Task Decomposition item 9; Addenda 1 to 10)
- The user's words, verbatim: "release preparation go"; "Approve (Recommended)"; "Yes, probe first (Recommended)"; "v13.0.0, MAJOR (Recommended)" (2026-12-10); "Accept for v13.0.0 (Recommended)" (SEC-T660-01 and SEC-T665-01, 2026-12-10)

## 1. What and why

Carry out plan-232 § Task Decomposition item 9, for `v13.0.0`, on `release/v13.0.0` at the commit named in the dispatch message. Review by area of the delta `v12.0.0..release/v13.0.0` and of `docs/releases/v13.0.0.md`: the B and A entries against the code, MI-1 to MI-9 by hand (TL-T780-09), TD-T723-01's `install.sh` lines on the release branch, the 11 must-not-assume points of T962 § 9.

## 2. Output

`docs/artifacts/tech-lead-release-v13-v1.md`, committed on `agent/tech-lead/T970` (worktree `../worktrees/agent-tech-lead-T970`).

## 3. Constraints

- Read-only review: no source, document or ledger edit; your artifact is your only output.
- Every commit message ends with the `Co-Authored-By:` trailer of the model that does the work.
- No push, merge, tag or release. No `docker`.
- Never open `tests/golden/held-out/`; recursive greps over `tests/` use `--exclude-dir=held-out`.
- Never read secrets, token files, `.env*`, or the user's `.claude/settings*.json` and `.vscode/*.json`.
- Token budget: 100k.

## 4. Acceptance criteria

- A verdict PASS, CONDITIONAL_PASS or FAIL with findings `TL-T970-NN`; each batch Q route that T962 gave T970 is checked.

## 5. Blocker protocol

Report each blocker with its type and severity.
