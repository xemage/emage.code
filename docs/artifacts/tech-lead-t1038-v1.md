# Artifact: tech-lead-t1038-v1.md

> Immutable once produced. A revision is a new version.

**Task:** T1038, part A (code review of T1035)
**Reviewer:** tech-lead, read-only
**Date:** 2027-01-01
**Reviewed:** branch `agent/devops-engineer/T1035`, commit `462f3cd0a0b21cc1f2783dce59e6b06c0ff4061e`; base `develop` `9d95535d`
**Based on:** `docs/plans/plan-243-gitlab-token.md` and `docs/tasks/task-T1035.md`, both on the plan's branch

## Code Review: `--check-permissions` for a fine-grained GitLab token

### Status: CONDITIONAL_PASS

### Summary

I found no case in which an answer is read wrongly. The forbidden requests are harmless when they are allowed. The behaviour for a legacy token is unchanged. One point should be fixed before the user runs the check: its last line says "ok" also for a token that can write in ways that the check does not try (TL-T1038-01).

### Findings

#### Critical (must fix)

- None.

#### Important (should fix)

- **TL-T1038-01, medium. `scripts/check-gitlab-token.py`, `_report_permissions` and the help; `scripts/gitlab_token_permissions.py:100`.** "result: ok, each needed permission is allowed and each forbidden one is refused" is true only for the ten forbidden permissions of the table. GitLab has more permissions that write.
  - Tried: the wanted token with one more permission. The result is "ok" and exit code 0 for each of these:

    | One more permission | What it opens (GitLab's table for REST) |
    |---|---|
    | Repository: Delete | deletes a file on a branch, which is a commit |
    | Merge Train Merge Request: Add | puts a merge request on a merge train, which merges it |
    | Deploy Key: Create | adds a key, which can have the right to push |
    | Resource Access Token: Create | creates another token |

  - Why it matters: the user will run the check again with the real token and take "ok" as "cannot push or merge".
  - Fix, enough for this finding: the result line and the help say that only the listed permissions were tried, and that the token must have no other one. Compare it with the token's page in GitLab.
  - Better, as an addition: also try `Repository: Delete` and `Merge Train Merge Request: Add` on an absent thing. `Repository: Update` is already in the table for the same reason, beyond the plan.

#### Suggestion (low)

- **TL-T1038-02, low. `scripts/gitlab_token_permissions.py:7` and `:137-138`.** Two requests of the pinned package 3.1.2 are not in the table.
  - `get_merge_request` with `include_summaries` also reads `/projects/<id>/deployments`. That needs **Deployment: Read**, which neither the plan nor the table has. The tool does not fail: its answer then has `unavailable_reason` in place of the deployments. The default is without summaries.
  - `get_merge_request_approval_state` asks `/approval_state` first and `/approvals` only after it. The table has only the second. Both need Merge Request: Read, so the result is the same.
  - Fix: name both in the docstring. The orchestrator decides whether Deployment: Read belongs in the plan's table; I would leave it out.
- **TL-T1038-03, low. `tests/functional/test_gitlab_token_permissions.py`.** These broken copies pass both test files:
  - `ABSENT_ID = 1` or `ABSENT = "bug"`. This is the important one: the request that updates an issue would then rename issue 1 of the project. The test takes the value from the module itself. Fix: compare with fixed limits, for example at least 1,000,000,000 and below 2,147,483,648, and the text `does-not-exist`.
  - A warning about the token file, or `--strict-storage`, does not change the exit code in the new mode. The docstring promises that it does.
  - Any answer with status 200 counts as a list.
  - Two tools have changed places in the table. The test compares only the set of names.

### 1. Can an answer be read wrongly?

I read GitLab's public source (branch master, 2027-01-01) and its three documentation pages, without a login.

**The claims about the order are right:**

- The check of the token runs when the request first asks for `current_user` (`lib/api/helpers.rb`). A `before` block asks for it in the classes that the docstring names. In `files.rb` it is the endpoint itself (`authenticate!`), before the branch is checked. `commits.rb` has a `before` block too, so there the check runs even earlier than the docstring says.
- **"refused" cannot come from the role.** GitLab looks only at the permissions of the token for this (`app/policies/authz/boundary_policy.rb`). The role is checked afterwards and gives `403 Forbidden` without a named permission.
- Git checks the token before the role and before the archived state (`lib/gitlab/git_access.rb`). Its text is the same sentence.
- A `404` from before the check has a capital "Found" and is not accepted. `404 Not found` comes only from a search for a row, and that search needs the user first.
- The permission of each of the 53 REST requests, and of git push, is the one in GitLab's tables. I compared the REST requests by program.

**Tried** with my own stand-in server, written from GitLab's source and not from the tests. It knows the true permissions, so each wrong reading shows:

| State | Wanted token | Token with all permissions | Token with Project: Read only |
|---|---|---|---|
| Owner, Developer | exit 0 | nothing "refused" | nothing "allowed" except Project: Read |
| Role too low (Guest, Reporter) | exit 1, some unclear | nothing "refused" | as above |
| Issues, merge requests, CI or repository off | exit 1, some unclear | nothing "refused" | as above |
| 429 (text and JSON), 500, 502, 503, a 403 page of a proxy, for all or every third request | exit 1, these are unclear | nothing "refused" | as above |

60 runs, no wrong reading. Two remarks for the guide (T1037):

- "allowed" speaks of the token, not of the user's role. Requests that stop at a missing parameter are "allowed" for a Guest too.
- After 429 the run goes on and sends the rest. That is correct, but it then has to be repeated later.

### 2. Is each forbidden request harmless when it is allowed?

Yes, by GitLab's source:

| Request | What happens |
|---|---|
| Merge, approve | The merge request is looked up first: 404. The wrong `sha` is a second guard |
| Push | Only the offer is asked for. Nothing is sent |
| Commit, file create, file update | The number as `branch` is refused before the branch is used: 400 |
| Branch, tag, release | The required name is missing: 400 before the endpoint |
| Variable: Read | The name does not exist: 404 |
| CI lint | A static check. With `dry_run: false` no pipeline is simulated or created |

The same holds for the needed requests that write: each one lacks a parameter or names an absent thing.

### 3. Does the table cover every tool?

Yes. The agents hold 44 GitLab tools. 43 are in the table, and `discover_tools` sends nothing to GitLab. I compared the addresses with the code of the package 3.1.2; the two gaps are in TL-T1038-02.

The test fails when a tool is added (tried). It does not see `mcp__gitlab` or `mcp__gitlab__*`, but `test_mcp_package_pins` forbids both.

### 4. Is the behaviour for a legacy token unchanged?

Yes. I ran the old and the new script with 2,688 combinations of scopes, expiry, state, owner and `--strict-storage`: output, exit code and requests are equal. Only a token that GitLab itself calls fine-grained gets the new text and no warning for the scope `granular`.

### 5. Do the tests notice broken copies?

27 broken copies; 19 are noticed. The eight others:

- Six belong to TL-T1038-03: two values for the absent thing, two for the exit code, one for the list, one for the tools in each other's place.
- Two put the whole server or a wildcard into an agent file. Another test forbids that, see section 3.

One of the 19 is noticed only because a mutation test no longer finds its line: git's refusal counts although it names another permission. A case for it, such as `[Code: Download]`, would be better.

### 6. Readability, size, two files

- Two files are justified. The script has 713 lines without the table. The module has one job (the table and the reading of answers), prints nothing and can be tested alone.
- All functions are below 50 lines and have at most 4 parameters; a test checks it for the module.
- The docstring of the module explains each reading with its source. That is worth its length, because the next version of GitLab can change it.

### Positive notes

- Anything unexpected is "unclear". A refusal counts only when GitLab names this very permission.
- The stand-in of the tests has its own table and is not derived from the code.

### What I did not do

- No request with a token, and nothing against a real project. Whether gitlab.com runs the source that I read shows only in the user's run.
- Not run: the full test suite. I ran the two test files of this change.
- The security engineer reviews the same commit and grades security points. TL-T1038-01 can interest that review too.

### Security checklist (OWASP)

- **A01 (access):** the mode grants nothing; TL-T1038-01 concerns what its result says.
- **A05 (configuration):** it stops at a legacy token, and at a public, archived or empty project.
- **A07 (authentication):** the token goes only to the pinned host, and a redirect is refused. It is in no output that I saw.
- **A09 (logging):** server text is printed only as the name of a permission, and it is cleaned.
- The other categories are not touched.

## Gate Verdict

**Gate:** implementation
**Verdict:** CONDITIONAL_PASS
**Reason:** The reading of the answers is correct and the requests are harmless. One medium finding on what the result says is open.

## VERDICT: CONDITIONAL_PASS

### Reviewed Artifacts

- Implementation: `462f3cd0a0b21cc1f2783dce59e6b06c0ff4061e`
- Against requirements: `plan-243-gitlab-token.md` (option 1), `task-T1035.md`
- Against architecture: no architecture document covers this script

### Decision IDs Referenced

- ADR-018 (review depth; this change is security-relevant), ADR-015 (the findings that this plan serves)

### Conditions

- [ ] TL-T1038-01: owner devops-engineer; before the user runs the check

### Low findings to record (no condition)

- [ ] TL-T1038-02 and TL-T1038-03: owner devops-engineer; best in the same change, otherwise as rows in `docs/tracked-debt.md`

### Blocking Issues

- None

### Merge Authorization

- Merge permitted: Yes, with conditions tracked. The review of the security engineer, the full suite on the exact commit and a green pipeline are also needed.
- Reviewed by: Tech Lead
- Review mode: read-only (no modifications made to source)

[VERDICT] gate=code-review | result=CONDITIONAL_PASS | reviewer=tech-lead | artifact_ref=tech-lead-t1038-v1.md | date=2027-01-01
