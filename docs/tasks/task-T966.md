# T966 — Open release/v12.1.0 and bump the version markers

**ID:** T966
**Owner:** release-manager
**Status:** in_progress
**Priority:** P0
**Tier:** standard
**Depends on:** T962, T963, T964, T973
**Affects:** —
**Created:** 2026-12-09
**Based on:**
- `docs/plans/plan-232-next-release.md` (§ Task Decomposition item 5; Addenda 1 to 6)
- The user's answers of 2026-12-09, verbatim: "release preparation go"; "Approve (Recommended)"; "v12.1.0, MINOR (Recommended)"; "Yes, probe first (Recommended)"; "Accept for v12.1.0 (Recommended)" (SEC-T660-01); "Accept for v12.1.0 (Recommended)" (SEC-T665-01)

## 1. What and why

Carry out plan-232 § Task Decomposition item 5, for `v12.1.0`.

## 2. Output

The version-marker commits, on `release/v12.1.0` (worktree `../worktrees/release-v12.1.0`).

## 3. Constraints

- Every commit message ends with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- No push, merge, tag or release.
- No `docker`.
- Never open `tests/golden/held-out/`; recursive greps over `tests/` use `--exclude-dir=held-out`.
- Never read secrets or the user's settings files.
- A change to any script in `SCRIPT_SHA256` (`tests/functional/test_ci_hash_pins.py`) needs the pin update in the same task.
- Token budget: 40k.

## 4. Acceptance criteria

See plan-232 item 5. `python3 scripts/check-version-consistency.py` passes for v12.1.0. These must pass: `validate-tasks.py`, `test_link_integrity` and `test_team_health*`.

## 5. Blocker protocol

Report each blocker with its type and severity.
