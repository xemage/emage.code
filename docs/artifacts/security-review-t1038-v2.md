# Artifact: security-review-t1038-v2

> Immutable once produced; a revision is `security-review-t1038-v3.md`.

# Security review of T1035: the permission check for a GitLab token, second look

- **Date:** 2027-01-01
- **Reviewer:** security-engineer (read-only)
- **Reviewed:** commit `4cf89bff79e766068468256bde876caaa43b1aa8`: `scripts/check-gitlab-token.py`, `scripts/gitlab_token_permissions.py`, `tests/functional/test_check_gitlab_token.py`, `tests/functional/test_gitlab_token_permissions.py`
- **Based on:** `docs/plans/plan-243-gitlab-token.md` (T1035, T1038); version 1 of this review, commit `462f3cd0`

**About version 1:** it is withheld on purpose. It holds details that are still being examined, and the user decides when it is published. This version names all its findings and their state.

## Answer

**CONDITIONAL_PASS** for commit `4cf89bff79e766068468256bde876caaa43b1aa8`.

| Finding | Grade | State |
|---|---|---|
| SEC-T1038-01: the result claimed more than was tried | SECURITY:MEDIUM | The part for this merge is met. The part for the guide is open, due before merge request B |
| SEC-T1038-02: the plain check said "ok" for a fine-grained token that it did not judge | SECURITY:LOW | Resolved |
| SEC-T1038-03: further permissions or another project are not noticed | SECURITY:LOW | Partly met; the rest becomes a debt row before this merge |

There is no new finding.

## The findings of version 1

### SEC-T1038-01: the result claimed more than was tried

- **Severity:** SECURITY:MEDIUM
- **Category:** OWASP A01
- **Location:** `scripts/check-gitlab-token.py:665-667`, help text `:584-586`, docstring `:65-66`; `scripts/gitlab_token_permissions.py:44-45`

**Met for this merge.** The run now ends with these lines:

```text
not checked: other permissions, other projects, and whether the token can merge or write in another way
result: ok for the requests above only
```

- The "not checked" line is also printed when there are problems.
- The help and both docstrings say the same.
- Tests compare the last three lines word for word and check that no line is cut.

**Open, for the guide (T1037).** The guide must state the result with the same limits as the check. It must not present the token as the only protection of a branch, a tag or a release. It names the usual further controls: a user of its own with a low role, protected branches and protected tags.

### SEC-T1038-02: the plain check said "ok" for a fine-grained token that it did not judge

- **Severity:** SECURITY:LOW
- **Category:** OWASP A09
- **Location:** `scripts/check-gitlab-token.py:437-447`, `:538-543`

**Resolved.** The plain check of such a token gives a warning, ends with exit code 1, and the result line says "the permissions of the token were NOT checked". A test covers the exit code and the line. A token of the older kind does not get this text.

### SEC-T1038-03: further permissions or another project are not noticed

- **Severity:** SECURITY:LOW
- **Category:** OWASP A01
- **Location:** `scripts/gitlab_token_permissions.py:115-119`, `:189-199`

**Partly met.** The "not checked" line names this gap, and nine more forbidden permissions are tried. I read each new row:

| New row | Why it changes nothing |
|---|---|
| Repository: Delete | Names an absent file on an absent branch |
| Branch: Protect | Names an absent branch |
| Variable: Update | Names an absent variable, with an empty body |
| Merge Request: Update | Names an absent merge request, with an empty body |
| Variable, Pipeline, Deploy Key, Resource Access Token, Webhook: Create | The body is empty, so a required field is missing |

If GitLab answers in another way than expected, the row is "unclear" and the exit code is 1. So a wrong guess about an answer cannot give a good result.

A forbidden request that GitLab does not offer to fine-grained tokens is now "unclear", with the note that the table is out of date. Before, it counted as "refused". A test covers this.

**Open.** The check does not read `granular_scopes`, the token's own list of permissions and projects. I agree with a debt row: the field names are only known for certain from a real answer, and code written on a guess could give a falsely good result.

| Id | What | Owner | Due |
|---|---|---|---|
| SEC-T1038-03 (rest) | SECURITY:LOW. `check-gitlab-token.py` does not read `granular_scopes`. A permission outside the table, or another project, is not noticed. Read it once a real answer shows the names, and warn about everything that is not in the table. Until then the user compares the token's page in GitLab with the table by eye | devops-engineer | 2027-01-26, and before T1039 |

The grade stays LOW: the output names the gap, and the user chooses the permissions and projects when creating the token.

## Do the public texts say too much or too little?

Neither. They say what was tried and what was not. I found no private detail of a user, a project or a token in the four files. The token in the tests is made up.

## What I did not check

- I ran nothing. I read the code and the tests.
- No request went to GitLab. The expected answers are read from public sources, not tried. The run with a throwaway token will show them.
- I did not see commit messages or merge request texts.

## Gate Verdict: Security

- **Gate:** security
- **Executor:** security-engineer
- **Date:** 2027-01-01
- **Target:** `4cf89bff79e766068468256bde876caaa43b1aa8`

### Verdict: CONDITIONAL_PASS

### Findings

| Id | Severity | State |
|---|---|---|
| SEC-T1038-01 | SECURITY:MEDIUM | part for this merge met; rest open |
| SEC-T1038-02 | SECURITY:LOW | resolved |
| SEC-T1038-03 | SECURITY:LOW | partly met; rest to be tracked as debt |

### Conditions

- [ ] C-1: the debt row for SEC-T1038-03 is in `docs/tracked-debt.md`. Owner: orchestrator. Deadline: before merge request A.
- [ ] C-2: the full suite on this exact commit and the pipeline are green. Owner: orchestrator. Deadline: before merge request A.
- [ ] C-3: the guide states the result with the limits of the check and names the further controls (SEC-T1038-01). Owner: technical-writer, then a look by security-engineer. Deadline: before merge request B.
- [ ] C-4: `granular_scopes` is read and judged (SEC-T1038-03). Owner: devops-engineer. Deadline: 2027-01-26, and before T1039.

### Summary

The check now says exactly what it tried. Merge request A may go on after C-1 and C-2. Only the user can accept a `SECURITY:MEDIUM` finding; nobody has to for this merge, because the open part has a fix, an owner and a deadline.

## VERDICT: CONDITIONAL_PASS

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 1 | 0 | 1 |
| LOW | 2 | 1 | 1 |

### Justification

No CRITICAL or HIGH finding, no breach of an Immutable Security Constraint, and no required control is removed or weakened. SEC-T1038-01 is met as far as this commit can meet it. SEC-T1038-03 is LOW and gets a debt row.

### Conditions

- SEC-T1038-01: owner=@technical-writer, remediation=guide with the limits of the check and the further controls, deadline=before merge request B
- SEC-T1038-03: owner=@devops-engineer, remediation=debt row before merge request A, then read `granular_scopes`, deadline=2027-01-26

### Blockers

None.

### OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 2 |
| A02: Cryptographic Failures | Yes | 0 |
| A03: Injection | Yes | 0 |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 0 |
| A06: Vulnerable Components | Yes (standard library only) | 0 |
| A07: Auth Failures | Yes | 0 |
| A08: Data Integrity Failures | Yes | 0 |
| A09: Logging & Monitoring | Yes | 1 (resolved) |
| A10: SSRF | Yes (host pinned, redirects refused) | 0 |

[VERDICT] gate=security | result=CONDITIONAL_PASS | reviewer=security-engineer | artifact_ref=docs/artifacts/security-review-t1038-v2.md | target=4cf89bff79e766068468256bde876caaa43b1aa8 | date=2027-01-01
