# Task T1040 — The plain token check reads the permissions of a fine-grained token

**ID:** T1040
**Owner:** devops-engineer
**Status:** done
**Priority:** P1
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2027-01-02
**Completed:** 2027-01-02
**Based on:** docs/plans/plan-243-gitlab-token.md

## Objective

SEC-T1038-03, due before T1039: `scripts/check-gitlab-token.py` reads the list of permissions and projects that GitLab gives for a fine-grained token, and warns about everything that is not in the table of `scripts/gitlab_token_permissions.py`. So the user can check the two real tokens without comparing a page by eye.

## Inputs

- `docs/tracked-debt.md` (SEC-T1038-03); `docs/artifacts/security-review-t1038-v1.md`; GitLab's source and documentation of `GET /personal_access_tokens/self`

## Expected outputs

- `scripts/check-gitlab-token.py`, `scripts/gitlab_token_permissions.py`, their tests; the sentences of `implementation/PREREQUISITES.md` that become wrong

## Acceptance criteria

- A permission outside the table, a forbidden one, and a token for all projects each give a warning by name; a missing needed permission is named too.
- An answer in an unknown form is never read as good: the check says so and ends with exit code 1.
- A token with exactly the table and the two user permissions ends with exit code 0, if nothing else is wrong.
- The behaviour for a legacy token is unchanged, and no token value is in any output.

## Constraints

- No agent creates, holds or reads a real token. No change on the user's computer, in a GitLab project or on a server without the user.
- Subagents never merge, push, tag or release. No `docker`. `tests/golden/` is protected; `tests/golden/held-out/` is never opened.
- Derived platform folders, published release documents and `-vN` artifacts are not edited by hand.
- Report a blocker with type and severity; at most two retries.
