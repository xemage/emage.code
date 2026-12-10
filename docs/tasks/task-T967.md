# T967 — Write docs/releases/v13.0.0.md

**ID:** T967
**Owner:** release-manager
**Status:** done
**Priority:** P0
**Tier:** standard
**Depends on:** T966
**Affects:** —
**Created:** 2026-12-09
**Completed:** 2026-12-10
**Based on:**
- `docs/plans/plan-232-next-release.md` (§ Task Decomposition item 6; Addenda 1 to 9)
- The user's answers of 2026-12-09, verbatim: "release preparation go"; "Approve (Recommended)"; "v12.1.0, MINOR (Recommended)" (2026-12-09, superseded by Addendum 7); "Yes, probe first (Recommended)"; "v13.0.0, MAJOR (Recommended)" (2026-12-10); "Accept for v13.0.0 (Recommended)" (SEC-T660-01, 2026-12-10); "Accept for v13.0.0 (Recommended)" (SEC-T665-01, 2026-12-10)

## 1. What and why

Carry out plan-232 § Task Decomposition item 6, for `v13.0.0`. Sources: `docs/artifacts/release-next-audit-v2.md` (§§ 3 to 9: B-1 to B-8, MI-1 to MI-9, batch Q routes, item 54, the 11 must-not-assume points, TL-T962-01), T964 and T871 for the Conditions lines, T973 for the LOW findings, and Addendum 6 for the citation form of the question and the answers.

## 2. Output

`docs/releases/v13.0.0.md`, on `release/v13.0.0` (worktree `../worktrees/release-v13.0.0`).

## 3. Constraints

- Every commit message ends with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- No push, merge, tag or release.
- No `docker`.
- Never open `tests/golden/held-out/`; recursive greps over `tests/` use `--exclude-dir=held-out`.
- Never read secrets or the user's settings files.
- A change to any script in `SCRIPT_SHA256` (`tests/functional/test_ci_hash_pins.py`) needs the pin update in the same task.
- Token budget: 90k.

## 4. Acceptance criteria

See plan-232 item 6. `python3 scripts/verify-release-docs.py --tag v13.0.0` passes except for the verdict lines that T972 fills; every batch Q route of T962 § 6 is carried out; the SEC-T660-01 and SEC-T665-01 Conditions lines carry ADR-011's form and ADR-017 R1 and R3 (cited section, commit, question date, T964 and T871 with dates). These must pass: `validate-tasks.py`, `test_link_integrity` and `test_team_health*`.

## 5. Blocker protocol

Report each blocker with its type and severity.
