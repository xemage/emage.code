# Task T1034 — Reviews of parts B and C

**ID:** T1034
**Owner:** tech-lead
**Status:** in_progress
**Priority:** P1
**Tier:** standard
**Depends on:** T1030
**Affects:** —
**Created:** 2027-01-01
**Completed:** —
**Based on:** docs/plans/plan-242-installer-own-files.md

## Objective

Code review by the tech-lead and security review by the security-engineer, once for each part.

## Inputs

- `docs/plans/plan-242-installer-own-files.md`; `docs/tracked-debt.md`

## Expected outputs

- One review document for each reviewer and part in `docs/artifacts/`

## Acceptance criteria

- No open finding above LOW before a merge.

## Constraints

- Subagents never merge, push, tag or release. No `docker`. `tests/golden/` is protected; `tests/golden/held-out/` is never opened.
- Derived platform folders, published release documents and `-vN` artifacts are not edited by hand.
- Report a blocker with type and severity; at most two retries.
