# Task T1030 — The small installer fixes

**ID:** T1030
**Owner:** devops-engineer
**Status:** done
**Priority:** P1
**Tier:** standard
**Depends on:** T1029
**Affects:** —
**Created:** 2027-01-01
**Completed:** 2027-01-01
**Based on:** docs/plans/plan-242-installer-own-files.md

## Objective

Do the table "Part B in detail" of the plan. The full wording of each item is its row in `docs/tracked-debt.md`.

## Inputs

- `docs/plans/plan-242-installer-own-files.md`; `docs/tracked-debt.md`

## Expected outputs

- `scripts/install.sh`, its tests, the closed rows of `docs/tracked-debt.md`

## Acceptance criteria

- Each fix has a test that fails without it; a new notice-body pin has a stated reason; no function is longer than the limit of `test_function_size`.

## Constraints

- Subagents never merge, push, tag or release. No `docker`. `tests/golden/` is protected; `tests/golden/held-out/` is never opened.
- Derived platform folders, published release documents and `-vN` artifacts are not edited by hand.
- Report a blocker with type and severity; at most two retries.
