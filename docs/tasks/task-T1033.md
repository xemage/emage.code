# Task T1033 — Guides: what an update keeps

**ID:** T1033
**Owner:** technical-writer
**Status:** pending
**Priority:** P1
**Tier:** standard
**Depends on:** T1032
**Affects:** —
**Created:** 2027-01-01
**Completed:** —
**Based on:** docs/plans/plan-242-installer-own-files.md

## Objective

Correct every guide that says an update replaces a folder, and say where rules of the user stand.

## Inputs

- `docs/plans/plan-242-installer-own-files.md`; `docs/tracked-debt.md`

## Expected outputs

- `README.md`, `docs/wiki/`, `implementation/AGENTS.md`, `implementation/README.md`, sources in `implementation/knowledge/`

## Acceptance criteria

- No living guide still says that an update deletes own files in the assistant folders.

## Constraints

- Subagents never merge, push, tag or release. No `docker`. `tests/golden/` is protected; `tests/golden/held-out/` is never opened.
- Derived platform folders, published release documents and `-vN` artifacts are not edited by hand.
- Report a blocker with type and severity; at most two retries.
