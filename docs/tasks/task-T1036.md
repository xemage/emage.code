# Task T1036 — Steps to isolate the GitLab server

**ID:** T1036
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

The `gitlab` server runs as a second OS user who alone can read the token, and the assistant may start only this one server. Written first, then run from start to end in the user's throwaway virtual machine with a throwaway token.

## Inputs

- `docs/plans/plan-243-gitlab-token.md`; `docs/tracked-debt.md`

## Expected outputs

- `docs/artifacts/gitlab-server-isolation-steps-v2.md` (draft steps, checks and, after the run, its results)

## Acceptance criteria

- The assistant's user can use the server and cannot read the token: not as a file, not in the environment, not through `/proc`.
- One fixed command, in a file that only the administrator can change.
- The steps say what they do not solve.
- What is not run yet is marked as not run.

## Constraints

- No agent creates, holds or reads a real token. No change on the user's computer, in a GitLab project or on a server without the user.
- Subagents never merge, push, tag or release. No `docker`. `tests/golden/` is protected; `tests/golden/held-out/` is never opened.
- Derived platform folders, published release documents and `-vN` artifacts are not edited by hand.
- Report a blocker with type and severity; at most two retries.
