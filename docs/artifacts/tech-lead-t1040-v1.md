# Artifact: tech-lead-t1040-v1.md

> Immutable once produced. A revision is a new version.

**Task:** T1040 (code review)
**Reviewer:** tech-lead, read-only
**Date:** 2027-01-02
**Reviewed:** branch `agent/devops-engineer/T1040`, commit `fed60ea910754ca49d1bab1c0f3aa2060e4628cf`, the changes since `0b593758`
**Based on:** `docs/tasks/task-T1040.md`; `docs/plans/plan-243-gitlab-token.md`. I read `docs/artifacts/security-review-t1040-v1.md` after my own reading of the code; where a finding is the same, its number is named.

## Code Review: the plain check reads the permissions of a fine-grained token

### Status: CONDITIONAL_PASS

### Summary

The comparison is right and strict. All 38 names are correct, the claims about GitLab's answer hold in its source, and no answer that GitLab's source describes is read as good when it should not be.

Two points should be fixed before the merge:

- An answer that does not say clearly whether the token is fine-grained can still end with exit code 0. The task forbids that.
- The guide says that the plain check notices another project. It only counts the projects.

### Issues Found

#### Critical (must fix)

- None.

#### Important (should fix)

**TL-T1040-01, medium. An unclear answer is read as that of a legacy token and can end with exit code 0.** Same as SEC-T1040-03.

- **Where:** `scripts/check-gitlab-token.py:460`. Only `granular: true` or a list that is not empty makes a token fine-grained.
- **Tried:** `"granular": "yes"`, `"scopes": ["api"]`, no list: exit 0, "result: ok (scope, expiry and owner only; the role was not verified)". `"granular": false` with an empty list and the scope `api` gives the same.
- **Why medium:** acceptance criterion 2 says "An answer in an unknown form is never read as good: the check says so and ends with exit code 1". GitLab sends `true` or `false` today, and the list only for a fine-grained token, so no real token is affected now.
- **Fix:** the one in SEC-T1040-03 is right. By reading, a real legacy token stays as it is: GitLab sends `false` (or, in older versions, no such key) and no list. Add the cases as tests. The case `"granular": "true"` in `tests/functional/test_check_gitlab_token.py:801` then has two warnings, not one.

**TL-T1040-02, medium. The guide promises more about projects than the check does.** Same as SEC-T1040-01.

- **Where:** `implementation/PREREQUISITES.md:154`: "It does not notice another permission or another project. The plain check does".
- **Tried:** a second project with the right permissions gives "the token covers 2 single project(s), with 17 permission(s)" and exit 0. This result is sensible, because the check cannot know which projects are right. The sentence is not.
- **Also:** line 159 says "the token has exactly these permissions". The script says more carefully "the permissions that GitLab lists for the token".
- **Fix:** the sentences and the extra output line in SEC-T1040-01.

#### Suggestion (nice to have)

**TL-T1040-03, low. Parts of the output are cut without a word.** The lines "form of the answer" stop after 6 (`scripts/gitlab_token_permissions.py:568`). Tried with 26 unknown entries: the text ends in the middle, after "or". The lines "the token covers ..." stop after 40 (line 581; only read). The list of warnings does it better: "5 more permission(s) outside the table". Add such a line in both places.

**TL-T1040-04, low. Several unknown keys become one.** In `_form` (line 560) each hidden key gets the name "(another key)", and the last one replaces the others (only read). If SEC-T1040-04 is fixed with a fixed list of words, more keys are hidden, and this happens more often. Then the lines that the user sends us say too little. Show the number of hidden keys and all their types.

**TL-T1040-05, low. On an older GitLab server the advice does not help.** Without the list, the warning says "GitLab does so since version 19.5" and then "send us the lines". For an own server with an older version nothing is unknown, and there is nothing to send. Better for this case: "compare them in GitLab; an older server does not send the list".

**TL-T1040-06, low. Exit code 2 does not say what to do.** If one of the two user permissions is missing, the output is only "error: GET /user failed: HTTP 403" (or "/personal_access_tokens/self"). The guide and the help text explain it; the output does not. A first-time user meets this case easily. Add to a 403 in the plain check: "a fine-grained token needs the user permissions 'Personal Access Token: Read' and 'User: Read'". This was so before T1040.

**TL-T1040-07, low. "Send us the lines" does not say where.** `implementation/PREREQUISITES.md:165` and the warning. Name the place once in the guide, for example an issue in the project.

### Positive Notes

- Everything that is not exactly as expected is a warning. That is the right default for a form that nobody has seen yet.
- Forbidden permissions come first and are never cut.
- What is missing is only named when the whole list could be read, so there is no false alarm next to an unknown entry.
- The output says for which of the two tokens the comparison is.
- The source of each claim is written in the code, with the commit.

## The claims about GitLab's answer

Compared with the public source, without a login: `master`, and commit `93c4c1e9c17b` for the names and the quoted lines.

| Claim in the script | Result |
|---|---|
| Each entry has exactly `access`, `permissions`, `project_id`, `group_id` | Right (`lib/api/entities/granular_scope.rb`) |
| Five words for `access`; a group includes everything below it | Right (`app/models/authz/granular_scope.rb`) |
| `permissions` holds the "assignable" names | Right (the same file, `expanded_permissions`) |
| The list is there only for a fine-grained token, for `self` since 19.5 | Right (`lib/api/entities/personal_access_token.rb`, `doc/api/personal_access_tokens.md:150`) |
| `scopes` is `["granular"]` and `granular` is `true` | Right for a token from GitLab's form (`create_granular_service.rb`). The example in GitLab's documentation shows `["api"]` next to the list; that is a mixed example. If a real token did answer so, the check would warn |
| The quoted line numbers | Right, for those of the entities, `self_information.rb` and the documentation |

**Does GitLab leave an entry out?** The security review had to leave this open. I read the helper (`lib/api/helpers/authz/granular_scopes_helpers.rb`): it loads all entries of the token and does not filter them by what the user can see. An entry whose project cannot be found has no number, and then the check says "it is not clear what an entry covers", exit 1.

**The 38 names.** I compared them with all 984 definitions below `config/authz/permission_groups/assignable_permissions`:

- All 38 (17 needed, 19 forbidden, 2 for the user) exist with exactly the name of the rule "action, then resource".
- No name occurs twice, and none of the 38 is marked as deprecated.
- The pattern of the script accepts all 984 names.

**The form in GitLab.** It keeps project permissions and user permissions apart, and stores each where the user chose it. So a user who follows the guide gets the expected two kinds of entries. A project permission chosen for the user gives a clear warning: "permission outside the table: Project: Read (read_project), for the user itself".

## Tried with a stand-in

With my own stand-in inside the process; nothing left the computer.

| Answer | Exit code | Right? |
|---|---|---|
| Exactly the table and the two user permissions; also for two projects | 0 | Yes, but see TL-T1040-02 |
| One permission more, one forbidden, one missing | 1, each by name | Yes |
| A group, all groups and projects, all personal projects, the whole server | 1, by name | Yes |
| Two projects with different permissions | 1, both differences named | Yes |
| Unknown key, a project name as key, wrong type, no number for a project | 1, "NOT checked completely" | Yes |
| Empty list, `null`, no list | 1, "NOT checked completely" | Yes |
| The same permission twice | 0 | Yes |
| The same project twice, one entry with a part only | 1, 16 warnings | Too many, on the safe side; GitLab does not allow two entries for one project |
| Only the user entry | 1, "the token covers no project" | Yes |
| The further scope `sudo` | 1 | Yes |
| 403 on the first or the second request | 2 | Yes, but see TL-T1040-06 |
| Legacy token with `api` | 0, no new line | Yes |
| Legacy token with `api` and `sudo` | 1 | Yes |
| `granular` is a text, scope `api`, no list | 0 | **No, TL-T1040-01** |
| `granular` is `false`, empty list, scope `api` | 0 | **No, TL-T1040-01** |
| A new, unknown word at the top of the answer | 0 | Acceptable: GitLab adds such words often, and a warning each time would be noise |

## Messages and guide

The warnings are clear: each names the permission as in GitLab's form, GitLab's own name, and where it applies. Exit codes 0, 1 and 2 in the guide, the wiki, the checklist and the help text agree with the script. No fixed sentence is cut. What is missing stands in TL-T1040-02 and -05 to -07.

SEC-T1040-02 (also compare by eye for now, even after exit code 0) is right, and I agree with its text. The row of SEC-T1038-03 in `docs/tracked-debt.md` still says that the script does not read the list; the security review has the new text.

## The three replaced tests

Judged by reading; I changed no code to try the tests.

| Older test | Now | Judgement |
|---|---|---|
| `test_fine_grained_tokens_are_noted_not_evaluated` | `test_a_token_without_a_scope_list_is_a_warning`, and the new module | Stronger: 18 unknown forms of an entry and 7 of the list, instead of one |
| `test_the_plain_check_of_a_fine_grained_token_is_exit_1_and_says_what_it_did_not_check` | `test_a_fine_grained_token_without_its_permissions_is_exit_1_and_says_so` | Equal: exit code and result line |
| `test_the_scope_of_a_fine_grained_token_is_not_named_and_a_legacy_token_gets_no_exception` | `test_only_a_boolean_true_or_a_list_of_permissions_makes_a_token_fine_grained`, and `test_a_further_scope_is_a_warning_also_one_that_is_right_for_a_legacy_token` | Stronger: exact texts. It does not cover `"granular": "true"` with the scope `api` (TL-T1040-01) |

The new module runs through `main()`, compares whole lists of warnings, and looks for the token and the numbers in every output. Its names are written by hand, so the rule is compared with something else.

## Test runs

One module at a time, each with the normal tools and with the BusyBox tools. All passed in both.

| Module | Tests |
|---|---|
| `test_gitlab_token_granted` | 20 |
| `test_check_gitlab_token` | 103 |
| `test_gitlab_token_permissions` | 48 |
| `test_gitlab_token_handling` | 48 |
| `test_pin_bump_checklist` | 24 |
| `test_gitlab_exposure_docs` | 35 |
| `test_mcp_grant_pins` | 30 |

**Not run:** the full suite, a request with a token, `scripts/gitlab-isolation/check.py`, broken copies of the code. Nobody has seen the answer of a real token yet.

## Security (OWASP, short)

- **Access control, secrets, logging:** no token, number or name of a project in any output that I saw. SEC-T1040-04 names an unlikely exception.
- **Input:** the answer is checked strictly before use; text from the server is limited to small letters, digits and underscores.
- **Requests:** no new request; the same two as before.
- The grades of the security points are those of the security review.

## Gate Verdict

- **Gate:** implementation
- **Verdict:** CONDITIONAL_PASS
- **Reason:** no critical or high finding; two medium findings with a small fix; five low ones.

## VERDICT: CONDITIONAL_PASS

### Reviewed Artifacts

- Implementation: commit `fed60ea910754ca49d1bab1c0f3aa2060e4628cf`
- Against requirements: `docs/tasks/task-T1040.md`. Criteria 1, 3 and 4 are met; criterion 2 is met except for TL-T1040-01
- Against architecture: `docs/plans/plan-243-gitlab-token.md`

### Decision IDs Referenced

- ADR-015, ADR-018

### Conditions

- [ ] TL-T1040-01: an unclear answer is a warning, with tests. Owner: devops-engineer. Due: before the merge.
- [ ] TL-T1040-02: the sentences about projects in the guide. Owner: devops-engineer. Due: before the merge.

If both are fixed with the texts and the code of the security review, I do not need to look again. The conditions of the security review stay as they are there.

### Low findings

- TL-T1040-03 to TL-T1040-07. Fix them in the same commit if it is easy; TL-T1040-04 together with SEC-T1040-04. Else record them as debt.

### Blocking Issues

- None.

### Merge Authorization

- Merge permitted: Yes, with conditions tracked (both due before the merge), and with a green full suite and pipeline on the exact commit
- Reviewed by: Tech Lead
- Review mode: read-only (no modifications made to source)

[VERDICT] gate=code-review | result=CONDITIONAL_PASS | reviewer=tech-lead | artifact_ref=tech-lead-t1040-v1.md | date=2027-01-02
