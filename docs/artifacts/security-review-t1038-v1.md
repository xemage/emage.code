# Artifact: security-review-t1038-v1.md

> Immutable once produced; a revision is `security-review-t1038-v2.md`.

# Security review of T1035: the permission check for a fine-grained GitLab token (plan-243, part A)

**Date:** 2027-01-01
**Reviewed:** commit `462f3cd0a0b21cc1f2783dce59e6b06c0ff4061e` on `develop` `9d95535d`
**Based on:** `docs/plans/plan-243-gitlab-token.md`; `docs/tasks/task-T1035.md`

I read the code, GitLab's documentation and parts of GitLab's public code (branch master). I ran nothing, and no real token was used.

## Answer

**CONDITIONAL_PASS.** One `SECURITY:MEDIUM` and two `SECURITY:LOW` findings.

| Question | Answer |
|---|---|
| 1. Can the token leak? | I found no way. Two remarks (section 2) |
| 2. Is a protection weakened? | One: the plain check now says "ok" for a fine-grained token that it did not judge (SEC-T1038-02) |
| 3. Can a forbidden request change something? | No, also not with a stronger token or in a wrong private project (section 3) |
| 4. Can the result be falsely good? | Yes. The needed permissions very probably allow a merge through a comment (SEC-T1038-01), and the forbidden list is not complete (SEC-T1038-03) |
| 5. Is the project name validated? | Yes, before any request (section 2) |

## 1. What a token with only the needed permissions can still do

"Documented" means GitLab's pages. "Code" means that I read it in the public code. Nothing was tried.

| Way | Permission that is enough | Basis |
|---|---|---|
| **Merge** with the comment `/merge` on a merge request, with the head commit in `merge_request_diff_head_sha` | Work Item: Create | The permission of `POST /projects/:id/merge_requests/:noteable_id/notes` and the field "Required for the `/merge` quick action" are documented. Code: only the rights of the user are checked |
| **Approve** with `/approve`; also `/rebase`, `/target_branch`, `/ready`, `/run_pipeline` | Work Item: Create | The commands are documented. Code for the first four: as above. `/run_pipeline`: documented only |
| **Create a branch** and a merge request with `/create_merge_request` in an issue | Work Item: Create | Documented. Code: the user needs the right to push, the token is not asked |
| **Create a tag** with `/tag` in a comment on a commit, through the GraphQL mutation `CreateNote` | Work Item: Create | Command and permission are documented. That both work together is my conclusion |
| Add a first CI configuration with `POST /projects/:id/create_ci_config` | Merge Request: Create | The permission is documented. By GitLab's own merge request 111353 it is for a project without such a file. What it does in a project that has one is not clear to me |
| Start a pipeline by opening a merge request for an existing branch | Merge Request: Create | Normal GitLab behaviour, if the CI rules ask for it. It runs only code that is already pushed |
| Read the variables with which a pipeline was started, and job logs | Pipeline: Read, Job: Read | Documented: `GET .../pipelines/:pipeline_id/variables` and `GET .../jobs/:job_id/trace`. "Variable: Read" is not needed |

**Not possible with only the needed permissions.** By the documentation each has a permission of its own:

- merge through the API or `MergeRequestAccept`; auto-merge through the merge request's own endpoint; the merge train
- run, retry or cancel a pipeline or a job; triggers and schedules
- write CI variables; change approval rules or protected branches
- create deploy keys, deploy tokens, project access tokens, webhooks or members; assign runners
- change, move, import or fork a project
- change a merge request (Merge Request: Update), its target branch included, except through the commands above

**Not clear:** "Work Item: Update" also covers mutations such as `WorkItemImplementInSoftwareFactory`. I did not check what they do.

### SEC-T1038-01. The check can say "ok" for a token that can merge

- **Severity:** SECURITY:MEDIUM
- **Category:** A01 (Broken Access Control)
- **Location:** `scripts/gitlab_token_permissions.py:95-102` (`NEEDED`, `FORBIDDEN`); `scripts/check-gitlab-token.py:655-656` (the result line) and `:575-578` (help)
- **What is wrong:** GitLab checks the permission of the request. A command in a comment is then carried out with the rights of the user. In the public code of the notes API, `Notes::CreateService`, `Notes::QuickActionsService`, `QuickActions::InterpretService`, the merge services and `Ability` I found no check of the token's permissions.
- **Concrete case:** the user creates the token exactly as in the plan. The check ends with "each forbidden one is refused". A misled agent with a shell sends a comment with the body `/merge` and the head commit. GitLab merges, because the user may merge. The same user may push, so `/create_merge_request` also works.
- **What can happen:** the guide recommends the token as one that cannot merge, and SEC-T660-01 is judged on a wrong result.
- **Why MEDIUM:** the change opens nothing new, because today's token can merge as well. But its result is the basis for a decision on a MEDIUM finding. It is not LOW, because it concerns exactly the goal of the plan.
- **Fix, before the merge:** text T-1. The check must not claim more than it tried.
- **Fix, in T1037 and T1039:** the guide does not say that such a token cannot merge or tag. What forbids it is the user behind the token:
  - a user of its own, with the role Developer at most
  - protected branches where only Maintainers may merge and push
  - protected tags for the release names
  - fewer tools in the `gitlab` server, for an agent that has no shell. An issue text or an issue comment can also carry commands

## 2. The token

| Way | Result |
|---|---|
| Output and errors | Only fixed text, a status, the type of an error and a permission name of limited characters. Every line is cleaned |
| Traceback | `main` names only the type. `Session` hides the token in `repr` |
| Server text | Not printed, except a permission name that matches a narrow pattern |
| Redirect | Refused for every request, the git question included |
| Wrong host | `https` only, and the host is fixed before the token is read. The git address is built from the same base |
| Git request | The token goes as a Basic login (`oauth2:<token>`) in a header to the same host, never in the address. No git program is started |
| Process list | The command holds only the name of the variable. `read -s` shows nothing, and the token is not in the shell history |
| Project name | `PROJECT_RE` allows a number or a path of plain names, without `..`, `?`, `#` or spaces. The path in GitLab's answer is checked in the same way. A token typed there by mistake is refused and not repeated |

**Two remarks without a grade:**

- While the check runs, the token is in the environment of one process. Another program of the same user can read it there, an assistant too. Tell the user to close the assistants first and to revoke the token at once.
- The command is for bash. In zsh, `read -p` means something else, and the check then ends with "no token". Say "in bash" in the instructions.

## 3. The forbidden requests

They change nothing, also when they are allowed:

- **Merge and approve** name a merge request that does not exist, and a commit that none has.
- **Commit and file requests** lack required fields and send a branch that is not a text.
- **Branch, tag and release** are sent without a name.
- **Push** only asks whether git would receive one. No data is sent.

A legacy token stops after one request. A public project stops after two. In a private project that matters, the same requests are sent and also change nothing. If GitLab accepts one against expectation, the check says so and no longer claims that it created nothing.

**A refusal for another reason does not count as "refused".** GitLab must name this very permission. A role that is too low, a block, a hidden project or an odd answer is "unclear", and the result is then not "ok".

**One remark without a grade:** a request that GitLab does not offer to fine-grained tokens at all also counts as "refused" (`classify`). By the documentation every forbidden row is offered. So for a forbidden row this answer means that the table is out of date, and "unclear" would be the better word.

## 4. Two more findings

### SEC-T1038-02. The plain check says "ok" for a fine-grained token that it did not judge

- **Severity:** SECURITY:LOW
- **Category:** A09 (Logging & Monitoring Failures)
- **Location:** `scripts/check-gitlab-token.py`, `_check_scopes` (`:434-450`) and `_checks_text` (`:534-538`)
- **What is wrong:** before, the scope `granular` gave a warning and exit code 1. Now it is accepted, and the result is "ok (scope, expiry and owner only; the role was not verified)" with exit code 0. One information line says that the permissions were not checked, but the result line does not.
- **Concrete case:** a fine-grained token with "Code: Push" and "Merge Request: Merge" gets "ok" and exit code 0. Someone who reads only the last line or the exit code takes it for a weak token.
- **Why LOW:** the information line is there, and the token does not get more power.
- **Fix:** text T-2.

### SEC-T1038-03. An extra permission or another project is not noticed

- **Severity:** SECURITY:LOW
- **Category:** A01 (Broken Access Control)
- **Location:** `scripts/gitlab_token_permissions.py:100-102` (`FORBIDDEN`) and `:161-171`
- **What is wrong:** the check tries ten forbidden permissions in one project. Others would also let somebody change code or a pipeline, and the check does not try them.
- **Concrete cases:**
  - The user also ticks "Merge Request: Update", "Pipeline: Create", "Variable: Update", "Branch: Protect", "Deploy Key: Create" or "Resource Access Token: Create". The result is still "ok".
  - GitLab keeps the permissions per project. A token can have "Merge" in a second project, and the check in the scratch project does not see it.
- **Why LOW:** the user has to choose the extra permission or project by hand.
- **Fix:** the result line of T-1 says it. Better, and more complete than more rows: GitLab's answer to `GET /personal_access_tokens/self` has `granular_scopes`, with the permissions and the project of each entry. If the token may read it ("Personal Access Token: Read"), print the permissions and the number of projects, and warn about everything outside the needed list. This also shows permissions for groups and for the user. I do not know GitLab's internal names of all permissions, so take them from a real answer.

If you add rows instead, these requests name an absent thing or lack a field. They are not tried, and the expected answers must be read in GitLab's code first:

| Permission | Request |
|---|---|
| Merge Request: Update | `PUT /merge_requests/<absent>` with a title |
| Pipeline: Create, Pipeline: Update | `POST /pipeline` with `{}`, `POST /pipelines/<absent>/retry` |
| Job: Run | `POST /jobs/<absent>/play` |
| Variable: Create, Variable: Update | `POST /variables` with `{}`, `PUT /variables/<absent>` |
| Branch: Protect, Protected Branch: Update | `POST /protected_branches` with `{}`, `PATCH /protected_branches/<absent>` |
| Deploy Key, Deploy Token, Resource Access Token, Member, Webhook, Trigger, Pipeline Schedule: Create | `POST` with `{}` |
| Repository Submodule: Update | `PUT /repository/submodules/<absent>` with `{}` |

## 5. Texts and a trial

**T-1. The result line** in `_report_permissions` of `scripts/check-gitlab-token.py` (SEC-T1038-01, SEC-T1038-03):

```python
# Before
"result: ok, each needed permission is allowed and each forbidden one is refused"
# After, two lines; the first before the result line
"NOT checked: commands in comments (/merge, /approve, /create_merge_request, /tag), which 'Work Item: Create' may "
"allow; other permissions; other projects"
"result: ok for the requests above only; this does not prove that the token cannot merge or tag"
```

`Reporter.clean` cuts a line at 200 characters, so check the length. The help text and the docstring say the same. A test asks for both lines.

**T-2. The plain check** (SEC-T1038-02): for a fine-grained token the result line says "the permissions of the fine-grained token were NOT checked". With an exit code of 1, as before, a script that reads only the code is not misled. I recommend that.

**Trial for the user's run.** It is the only way to know whether SEC-T1038-01 is real. It writes, so it belongs in the scratch project only and not in this mode:

1. In the scratch project, create a branch with one change and open a merge request by hand.
2. With the throwaway token that has only the needed permissions, send a comment to this merge request: body `/merge`, and `merge_request_diff_head_sha` with its head commit.
3. Look at the merge request. If it is merged, the token does not prevent a merge. If not, note GitLab's answer.
4. The same with `/create_merge_request trial-branch` in a comment on an issue. Look whether the branch exists.

The request must send the token in a header that is read from the environment, not in the command line. The devops-engineer writes the exact command.

**For the plan:** step 3 of the user runs the check again with the real tokens. This works only if the real token also covers a private scratch project. The result then holds for that project, not for the real one. Reading `granular_scopes` solves this too.

## 6. Sources

Read on 2027-01-01:

- `docs.gitlab.com/auth/tokens/fine_grained_access_tokens/` and its pages for REST, GraphQL and Git
- `docs.gitlab.com/api/notes/`, `docs.gitlab.com/api/merge_requests/`, `docs.gitlab.com/api/personal_access_tokens/`
- `docs.gitlab.com/user/project/quick_actions/`
- GitLab's public code: `lib/api/notes.rb`, `lib/api/helpers/notes_helpers.rb`, `lib/gitlab/quick_actions/issue_actions.rb` and `merge_request_actions.rb`, `app/models/ability.rb`, and the services named in SEC-T1038-01

## 7. What I did not check

- I ran neither the script nor its tests, and asked GitLab nothing with a token.
- I read GitLab's pages and code through a tool that gives extracts. A check of the token in a file that I did not see is possible. The trial decides.
- I did not check every expected answer in the table against GitLab's code. A wrong one gives "unclear", not a false "ok".
- I did not find whether a permission of the user (not of a project) can create an SSH key. If there is one, it must not be given: such a key could push.
- I did not read `tests/functional/test_check_gitlab_token.py`.
- I did not open `tests/golden/held-out/`, secrets, `.env` files or the user's settings files.

## Gate Verdict: Security

**Gate:** security
**Executor:** security-engineer
**Date:** 2027-01-01
**Target:** T1035, commit `462f3cd0a0b21cc1f2783dce59e6b06c0ff4061e`

### Verdict: CONDITIONAL_PASS

### Findings

| # | Severity | Category | Description | Recommendation |
|---|----------|----------|-------------|----------------|
| SEC-T1038-01 | SECURITY:MEDIUM | security | The check can say "ok" for a token that can merge through a comment | T-1 before the merge; the trial; the guide |
| SEC-T1038-02 | SECURITY:LOW | security | The plain check says "ok" for a fine-grained token that it did not judge | T-2 |
| SEC-T1038-03 | SECURITY:LOW | security | An extra permission or another project is not noticed | T-1; then read `granular_scopes` |

### Conditions (if CONDITIONAL_PASS)

- [ ] T-1 with its test. Owner: devops-engineer. Due: before the merge of part A and before the user's run
- [ ] T-2 with its test. Owner: devops-engineer. Due: before the merge of part A
- [ ] The trial of section 5, or its refusal by the user, is recorded. Owner: orchestrator. Due: before the merge of part B
- [ ] The guide says what such a token does not prevent, and names the role of its user and the protected branches and tags. Owner: technical-writer. Due: before the merge of part B
- [ ] `granular_scopes` is read, or a row for SEC-T1038-03 is in `docs/tracked-debt.md`. Owner: devops-engineer. Due: before the merge of part A
- [ ] The full suite and the pipeline are green on the final commit. Owner: orchestrator. Due: before the merge of part A

### Summary

The script handles the token well and changes nothing. Its "ok" says more than it can know, and that matters, because a security decision rests on it.

## VERDICT: CONDITIONAL_PASS

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 1 | 0 | 1 |
| LOW | 2 | 0 | 2 |

### Justification

No CRITICAL or HIGH finding is open, and no Immutable Security Constraint is breached. SEC-T1038-01 gives no token more power, but the wording must be right before somebody relies on it. So its first part is due before the merge, and no acceptance is asked for.

### Conditions

- SEC-T1038-01: owner=@devops-engineer, remediation=T-1, deadline=before the merge of part A; owner=@technical-writer, remediation=the guide after the trial, deadline=before the merge of part B
- SEC-T1038-02: owner=@devops-engineer, remediation=T-2, deadline=before the merge of part A
- SEC-T1038-03: owner=@devops-engineer, remediation=read `granular_scopes`, or a debt row, deadline=before the merge of part A
- Suite and pipeline: owner=@orchestrator, remediation=green on the final commit, deadline=before the merge of part A

### Blockers

None.

### OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 2 (SEC-T1038-01, SEC-T1038-03) |
| A02: Cryptographic Failures | Yes | 0 |
| A03: Injection | Yes | 0 |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 0 |
| A06: Vulnerable Components | Yes | 0 (standard library only) |
| A07: Auth Failures | Yes | 0 |
| A08: Data Integrity Failures | Yes | 0 |
| A09: Logging & Monitoring | Yes | 1 (SEC-T1038-02) |
| A10: SSRF | Yes | 0 |

[VERDICT] gate=security | result=CONDITIONAL_PASS | reviewer=security-engineer | artifact_ref=docs/artifacts/security-review-t1038-v1.md | target=462f3cd0a0b21cc1f2783dce59e6b06c0ff4061e | date=2027-01-01
