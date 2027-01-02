# Task T1038 — Code review and security review of T1035 to T1037

**ID:** T1038
**Owner:** tech-lead
**Status:** done
**Priority:** P1
**Tier:** standard
**Depends on:** T1035
**Affects:** —
**Created:** 2027-01-01
**Completed:** 2027-01-02
**Based on:** docs/plans/plan-243-gitlab-token.md

## Objective

Two reviews per merge request (A the check, B the guide), one by the tech lead and one by the security engineer, because token handling is security-relevant (ADR-018).

## Inputs

- `docs/plans/plan-243-gitlab-token.md`; `docs/tracked-debt.md`

## Expected outputs

- `docs/artifacts/tech-lead-t1038-v1.md`, `docs/artifacts/security-review-t1038-v1.md`, and later versions

## Acceptance criteria

- A verdict for each merge request, with the exact commit.

## Constraints

- No agent creates, holds or reads a real token. No change on the user's computer, in a GitLab project or on a server without the user.
- Subagents never merge, push, tag or release. No `docker`. `tests/golden/` is protected; `tests/golden/held-out/` is never opened.
- Derived platform folders, published release documents and `-vN` artifacts are not edited by hand.
- Report a blocker with type and severity; at most two retries.
