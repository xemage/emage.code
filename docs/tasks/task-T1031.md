# Task T1031 — ADR-020: who owns which file in the five older folders

**ID:** T1031
**Owner:** orchestrator
**Status:** done
**Priority:** P1
**Tier:** standard
**Depends on:** T1029
**Affects:** —
**Created:** 2027-01-01
**Completed:** 2027-01-01
**Based on:** docs/plans/plan-242-installer-own-files.md

## Objective

Write the decision for option 1, with the first update of an older install.

## Inputs

- `docs/plans/plan-242-installer-own-files.md`; `docs/tracked-debt.md`

## Expected outputs

- `docs/decisions/ADR-020-*.md`, status Proposed until the user accepts it

## Acceptance criteria

- The user accepts it in their own words before T1032 starts.

## Constraints

- Subagents never merge, push, tag or release. No `docker`. `tests/golden/` is protected; `tests/golden/held-out/` is never opened.
- Derived platform folders, published release documents and `-vN` artifacts are not edited by hand.
- Report a blocker with type and severity; at most two retries.
