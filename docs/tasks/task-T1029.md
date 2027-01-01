# Task T1029 — Security review of T1028

**ID:** T1029
**Owner:** security-engineer
**Status:** done
**Priority:** P1
**Tier:** standard
**Depends on:** T1028
**Affects:** —
**Created:** 2027-01-01
**Completed:** 2027-01-01
**Based on:** docs/plans/plan-242-installer-own-files.md

## Objective

Review the change of `docs/tracked-debt.md` under rule 1 of that file.

## Inputs

- `docs/plans/plan-242-installer-own-files.md`; `docs/tracked-debt.md`

## Expected outputs

- `docs/artifacts/security-review-t1029-tracked-debt-v1.md`

## Acceptance criteria

- Every claim "met" or "ended" is checked against its source; the verdict names what must change.

## Constraints

- Subagents never merge, push, tag or release. No `docker`. `tests/golden/` is protected; `tests/golden/held-out/` is never opened.
- Derived platform folders, published release documents and `-vN` artifacts are not edited by hand.
- Report a blocker with type and severity; at most two retries.
