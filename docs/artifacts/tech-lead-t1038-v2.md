# Artifact: tech-lead-t1038-v2.md

> Immutable once produced. A revision is a new version.

**Task:** T1038, part A (second look at T1035)
**Reviewer:** tech-lead, read-only
**Date:** 2027-01-01
**Reviewed:** branch `agent/devops-engineer/T1035`, commit `4cf89bff79e766068468256bde876caaa43b1aa8`; only the difference to `462f3cd0`
**Based on:** tech-lead-t1038-v1.md; `docs/plans/plan-243-gitlab-token.md` and `docs/tasks/task-T1035.md`, both on the plan's branch

## Code Review: the fixes, and nine more forbidden requests

### Status: PASS

### Summary

All three findings of v1 are fixed. The nine new requests are harmless when they are allowed, and GitLab checks the token before it gives the expected answer. One new low finding concerns two texts and one test.

### State of the findings of v1

| Finding | State | How checked |
|---|---|---|
| TL-T1038-01 (medium) | Fixed | The result is now "ok for the requests above only". The line before it names what was not checked, also when there are problems. The help says to give the token no other permission. Three broken copies of these texts are noticed |
| TL-T1038-02 | Fixed | The docstring names both requests and why they are not tried. Deployment: Read stays out, as I advised |
| TL-T1038-03 | Fixed | I repeated six of the broken copies of v1, and the case of a git refusal that names another permission: all are noticed now |

Two more changes, both right:

- A forbidden request that GitLab does not offer to such tokens is now "unclear". The table is then out of date, and that must be seen.
- The plain check of a fine-grained token now ends with exit code 1 and says that the permissions were not checked. This holds for every such token, so the guide (T1037) should say it.

### The nine new requests

Read in GitLab's public source (branch master, 2027-01-01), without a login. In each row the token is checked first: in a `before` block, or for the file in the first line of the endpoint. Only then comes the expected answer.

| Permission | Request | Why nothing happens when it is allowed |
|---|---|---|
| Repository: Delete | `DELETE` of an absent file on an absent branch | See below |
| Branch: Protect | `PUT .../branches/<absent>/protect` | The branch is looked up first: 404 |
| Variable: Create | `POST /variables`, empty | `key` is missing: 400 before the endpoint |
| Variable: Update | `PUT /variables/<absent>`, empty | The variable is looked up first: 404. The request also changes no field |
| Merge Request: Update | `PUT` of an absent merge request, empty | At least one field is required: 400 before the endpoint |
| Pipeline: Create | `POST /pipeline`, empty | `ref` is missing: 400 |
| Deploy Key: Create | `POST /deploy_keys`, empty | `key` is missing: 400 |
| Resource Access Token: Create | `POST /access_tokens`, empty | `scopes` is missing: 400 |
| Webhook: Create | `POST /hooks`, empty | `url` is missing: 400 |

**Repository: Delete, the only complete request, is harmless for three reasons:**

1. `files.rb` takes the absent branch also as the start branch, because the request names none. `Commits::CreateService` then stops with "You can only create or edit files when you are on a branch". No commit is made, and no branch.
2. That rule does not hold for an empty repository. The check stops before, at a project without a commit.
3. The file does not exist either. If somebody had a branch of this name, there would still be nothing to delete.

**Tried:**

- Each of the nine with 12 kinds of answers (allowed, refused, role too low, branch rule, 429, 500, hidden project, a success and others): 108 answers, none read wrongly.
- The permission of all 62 REST requests against GitLab's documentation table, by program: equal.
- Old and new script with 2,688 combinations for a legacy token: output, exit code and requests are equal.
- 17 broken copies: 16 are noticed, among them a deletion on `main`, a deletion of the README and a complete deploy key. The other one is in TL-T1038-04.
- Both test files pass on the unchanged copy.

### The merge train

I agree that it can stay out: a project without Premium has no merge train, and the output says that other ways to merge are not checked. Two corrections to the reason:

- The tier does not prevent the test. GitLab checks the token before the tier, so the wanted token gets a clear "refused" on a free project too.
- The request would be harmless: `POST /merge_trains/merge_requests/<absent>` with the wrong `sha` answers 404.

If the script changes again, one row is worth it for teams with Premium. A GitLab without the paid edition would answer "unclear" there, as it already does for the burndown events of a milestone.

### New finding

- **TL-T1038-04, low. Two texts and a test.**
  - `scripts/check-gitlab-token.py:61-62` says that none of the writing requests is complete. Since this commit one is: the deletion of a file. The help and the other docstring say it correctly. Fix: "each is incomplete or names a thing that does not exist".
  - `scripts/gitlab_token_permissions.py`, "Two requests ... are deliberately not tried": the merge train belongs there too, with its reason.
  - The tests pass when the deletion gets `"start_branch": "main"`. It would still delete nothing, because the file is absent, but the first guard is then gone. Fix: compare the body of this request with the exact wanted one, as for merge and approve.

### What I did not do

- No request with a token, and nothing against a real project. Whether gitlab.com runs the source that I read shows only in the user's run.
- Not run: the full test suite.

### Security checklist (OWASP)

- **A01 (access):** the result no longer promises more than was tried.
- **A08 (integrity):** no request can write, see the table.
- The other categories are as in v1. The security engineer grades security points.

## Gate Verdict

**Gate:** implementation
**Verdict:** PASS
**Reason:** All findings of v1 are fixed. The new requests are harmless and are read correctly. One low finding on texts and a test is open.

## VERDICT: PASS

### Reviewed Artifacts

- Implementation: `4cf89bff79e766068468256bde876caaa43b1aa8`
- Against requirements: `plan-243-gitlab-token.md` (option 1), `task-T1035.md`
- Against architecture: no architecture document covers this script

### Decision IDs Referenced

- ADR-018 (review depth; this change is security-relevant), ADR-015 (the findings that this plan serves)

### Low finding to record (no condition of this merge)

- [ ] TL-T1038-04: owner devops-engineer; with the next change of these files, otherwise as a row in `docs/tracked-debt.md`

### Blocking Issues

- None

### Merge Authorization

- Merge permitted: Yes, from the code review. The review of the security engineer, the full suite on the exact commit and a green pipeline are also needed.
- Reviewed by: Tech Lead
- Review mode: read-only (no modifications made to source)

[VERDICT] gate=code-review | result=PASS | reviewer=tech-lead | artifact_ref=tech-lead-t1038-v2.md | date=2027-01-01
