# Artifact: security-review-t1040-v2

> Immutable once produced; a revision is `security-review-t1040-v3.md`.

# Security review of T1040: second look at the fixes

- **Date:** 2027-01-02
- **Reviewer:** security-engineer (read-only)
- **Reviewed:** commit `4d0da8e1e98cf5c76f32c5cd8c552615e006e032`, with the fixes of `8384359f`: `scripts/check-gitlab-token.py`, `scripts/gitlab_token_permissions.py`, their tests, `implementation/PREREQUISITES.md`, `docs/wiki/mcp-servers.md`, `docs/wiki/mcp-pin-bump-checklist.md`, the row in `docs/tracked-debt.md`, and the user's answers in `docs/plans/plan-243-gitlab-token.md`
- **Based on:** `docs/artifacts/security-review-t1040-v1.md`

## Answer

**CONDITIONAL_PASS** for commit `4d0da8e1e98cf5c76f32c5cd8c552615e006e032`.

| Question | Answer |
|---|---|
| Are the four findings resolved? | Yes |
| Can the lines "form of the answer" hold anything private? | No, in no form of the answer |
| Can a cut or a missing list end with exit code 0? | No |
| Is there a new finding? | No |

## The findings

| Finding | Grade | State | What I read |
|---|---|---|---|
| SEC-T1040-01: a wrong project gives no warning | SECURITY:LOW | Resolved | The output, the guide, the wiki, the help and the checklist say that projects are only counted |
| SEC-T1040-02: exit code 0 replaces the comparison by eye too early | SECURITY:LOW | Resolved | The guide asks for the comparison "even after exit code 0", and says "stored, not what GitLab enforces" |
| SEC-T1040-03: an unclear kind is read as a legacy token | SECURITY:LOW | Resolved | The warning is there. Five cases are tests, and two for a normal legacy token |
| SEC-T1040-04: a key can be a name | SECURITY:LOW | Resolved | Only the words of `FORM_KEYS` are shown. A group with the name `acme` is a test |
| SEC-T1038-03: further permissions or another project are not noticed | SECURITY:LOW | Open, tracked | The row has the agreed text |

## The lines for a public issue

`_form` can print only these things:

- words from our own fixed list `FORM_KEYS`
- the names of types: string, number, boolean, null, list
- how many other keys there are
- how many lines were cut

It prints no value, no other key and no text of the server. So the two changes are fine: a hidden key shows only its number and the type behind it. At most, the count tells how many groups or projects are in an answer of an unknown form.

**The rest of the output is not made for a public place.** It names the user of the token and the address of the GitLab server. The guide asks only for the lines "form of the answer", and that is right. I recommend saying why:

`implementation/PREREQUISITES.md`, the box "Not yet tried", old:

```text
with them. They hold no values.
```

New:

```text
with these lines only. They hold no values. The issue is public, and the rest of the output names your user and the address of your server.
```

This is a recommendation and does not hold up the merge.

## Is the check still strict?

| Case | What happens |
|---|---|
| More than 40 lines about what the token covers | Only the display is cut, and a line says so. The comparison uses every entry |
| More than 40 permissions outside the table | There are warnings already, so exit code 1. Forbidden ones are never cut |
| A fine-grained token without a list | "NOT checked completely", exit code 1 |
| An empty list, or an unclear kind | Warning, exit code 1 |
| An answer that is too long, or breaks off | Exit code 2 |
| HTTP 403 | Exit code 2, with our own text about the two user permissions. The text of the server is not read |

If GitLab itself left an entry out of its list, the check could not see it. For that reason the comparison by eye stays until the run with the real token.

## What I did not check

- I ran nothing. By the orchestrator's report, 64 changed copies were all noticed in the end, and the affected modules pass with normal and with BusyBox tools.
- The full suite and the pipeline on this commit: I have no result.

## Gate Verdict: Security

- **Gate:** security
- **Executor:** security-engineer
- **Date:** 2027-01-02
- **Target:** `4d0da8e1e98cf5c76f32c5cd8c552615e006e032`

The verdict also holds for a later commit that adds only this artifact, the recommended sentence, and entries in the plan, the task list or a checkpoint.

### Verdict: CONDITIONAL_PASS

### Findings

| Id | Severity | State |
|---|---|---|
| SEC-T1040-01 | SECURITY:LOW | resolved |
| SEC-T1040-02 | SECURITY:LOW | resolved |
| SEC-T1040-03 | SECURITY:LOW | resolved |
| SEC-T1040-04 | SECURITY:LOW | resolved |
| SEC-T1038-03 | SECURITY:LOW | open, tracked as debt |

### Conditions

- [x] N-1: SEC-T1040-01 to SEC-T1040-04 are fixed.
- [x] N-2: the row of SEC-T1038-03 has the agreed text.
- [ ] N-3: the full suite and the pipeline are green on the exact commit. Owner: orchestrator. Deadline: before the merge.
- [ ] N-4: the run with the first real token and the comparison by eye. Owner: the user; the orchestrator records it. Deadline: 2027-01-26, and before T1039.
- [ ] N-5: the texts "not yet tried" are replaced and the row is closed, or it stays open with the reason. Owner: devops-engineer, then a look by security-engineer. Deadline: 2027-01-26, and before T1039.

### Summary

All four points are fixed, and the additions open no new gap. The lines for the public issue hold nothing private. What is left is the suite, the pipeline and one run with a real token.

## VERDICT: CONDITIONAL_PASS

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 5 | 4 | 1 |

### Justification

There is no CRITICAL, HIGH or MEDIUM finding. I found no breach of an Immutable Security Constraint, and no required control is removed or weakened. The one open LOW finding has a row in `docs/tracked-debt.md`. It is not a PASS, because N-3 to N-5 are still to be met.

### Conditions

- N-3: owner=@orchestrator, remediation=suite and pipeline on the exact commit, deadline=before the merge
- SEC-T1038-03 (N-4, N-5): owner=@user for the run, @devops-engineer for the texts, remediation=see `security-review-t1040-v1.md`, "What closes SEC-T1038-03", deadline=2027-01-26 and before T1039

### Blockers

None.

### OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 2 (1 resolved) |
| A02: Cryptographic Failures | Yes (the token is in no output) | 0 |
| A03: Injection | Yes (text of the server is cleaned) | 0 |
| A04: Insecure Design | Yes | 2 (resolved) |
| A05: Security Misconfiguration | Yes | 0 |
| A06: Vulnerable Components | Yes (standard library only) | 0 |
| A07: Auth Failures | Yes | 0 |
| A08: Data Integrity Failures | Yes (cut, missing and unknown answers) | 0 |
| A09: Logging & Monitoring | Yes | 1 (resolved) |
| A10: SSRF | Yes (requests and fixed host unchanged) | 0 |

[VERDICT] gate=security | result=CONDITIONAL_PASS | reviewer=security-engineer | artifact_ref=docs/artifacts/security-review-t1040-v2.md | target=4d0da8e1e98cf5c76f32c5cd8c552615e006e032 | date=2027-01-02
