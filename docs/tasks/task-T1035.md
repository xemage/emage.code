# Task T1035 — A permission check for a fine-grained GitLab token

**ID:** T1035
**Owner:** devops-engineer
**Status:** done
**Priority:** P0
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2027-01-01
**Completed:** 2027-01-02
**Based on:** docs/plans/plan-243-gitlab-token.md

## Objective

A mode of `scripts/check-gitlab-token.py` that the user runs: it tries each permission of the plan's two tables in a private scratch project and prints allowed or refused, never the token.

## Inputs

- `docs/plans/plan-243-gitlab-token.md`; `docs/tracked-debt.md`

## Expected outputs

- `scripts/check-gitlab-token.py`, its tests against a stand-in for GitLab

## Acceptance criteria

- Every GitLab tool that an agent holds is covered by a permission that the mode tries.
- A forbidden action is tried only on something that does not exist, so nothing happens if it is allowed by mistake.
- The mode stops at a project that is not private.
- No token value in an output, an error or a traceback.
- The present behaviour for a legacy token is unchanged.

## Constraints

- No agent creates, holds or reads a real token. No change on the user's computer, in a GitLab project or on a server without the user.
- Subagents never merge, push, tag or release. No `docker`. `tests/golden/` is protected; `tests/golden/held-out/` is never opened.
- Derived platform folders, published release documents and `-vN` artifacts are not edited by hand.
- Report a blocker with type and severity; at most two retries.
