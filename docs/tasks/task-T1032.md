# Task T1032 — One method for all assistant folders

**ID:** T1032
**Owner:** devops-engineer
**Status:** pending
**Priority:** P1
**Tier:** standard
**Depends on:** T1030, T1031
**Affects:** —
**Created:** 2027-01-01
**Completed:** —
**Based on:** docs/plans/plan-242-installer-own-files.md

## Objective

Implement ADR-020: the five older folders use `scripts/install-owned-tree.py`, and `AGENTS.md` and `CLAUDE.md` get a record.

## Inputs

- `docs/plans/plan-242-installer-own-files.md`; `docs/tracked-debt.md`

## Expected outputs

- `scripts/install.sh`, `scripts/install-owned-tree.py`, tests, the closed rows of `docs/tracked-debt.md`

## Acceptance criteria

- The acceptance criteria of the plan for part C.

## Constraints

- Subagents never merge, push, tag or release. No `docker`. `tests/golden/` is protected; `tests/golden/held-out/` is never opened.
- Derived platform folders, published release documents and `-vN` artifacts are not edited by hand.
- Report a blocker with type and severity; at most two retries.
