# Task T1028 — The debt file after v14.0.0

**ID:** T1028
**Owner:** orchestrator
**Status:** done
**Priority:** P1
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2027-01-01
**Completed:** 2027-01-01
**Based on:** docs/plans/plan-242-installer-own-files.md

## Objective

Mark in `docs/tracked-debt.md` what v14.0.0 met, with evidence, and keep what recurs (plan part A).

## Inputs

- `docs/plans/plan-242-installer-own-files.md`; `docs/tracked-debt.md`

## Expected outputs

- `docs/tracked-debt.md`; no limit or date of an accepted risk changes

## Acceptance criteria

- Each row named in the plan says met, ended or recurs, and names a record that holds it.

## Constraints

- Subagents never merge, push, tag or release. No `docker`. `tests/golden/` is protected; `tests/golden/held-out/` is never opened.
- Derived platform folders, published release documents and `-vN` artifacts are not edited by hand.
- Report a blocker with type and severity; at most two retries.
