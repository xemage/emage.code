# Task T1037 — The guide for the narrower token and the isolation

**ID:** T1037
**Owner:** technical-writer
**Status:** done
**Priority:** P1
**Tier:** standard
**Depends on:** T1035, T1036
**Affects:** —
**Created:** 2027-01-01
**Completed:** 2027-01-02
**Based on:** docs/plans/plan-243-gitlab-token.md

## Objective

`implementation/PREREQUISITES.md` and the wiki follow the results of the live check and of the run in the virtual machine.

## Inputs

- `docs/plans/plan-243-gitlab-token.md`; `docs/tracked-debt.md`

## Expected outputs

- `implementation/PREREQUISITES.md`, `docs/wiki/`

## Acceptance criteria

- The guide states only what was tried, and names what was not.
- The permission table matches the one in the check.

## Constraints

- No agent creates, holds or reads a real token. No change on the user's computer, in a GitLab project or on a server without the user.
- Subagents never merge, push, tag or release. No `docker`. `tests/golden/` is protected; `tests/golden/held-out/` is never opened.
- Derived platform folders, published release documents and `-vN` artifacts are not edited by hand.
- Report a blocker with type and severity; at most two retries.
