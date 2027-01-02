# Artifact: tech-lead-t1037-v1.md

> Immutable once produced. A revision is a new version.

**Task:** T1038, part B (code review of T1037)
**Reviewer:** tech-lead, read-only
**Date:** 2027-01-02
**Reviewed:** branch `agent/technical-writer/T1037`, commit `f06bac729d75da4b8fd445392a1d6093325bce39`, against `develop` at `d8b4dc49`
**Based on:** `docs/plans/plan-243-gitlab-token.md` (§ Results so far, on the branch of T1036); `docs/tasks/task-T1037.md`; `scripts/check-gitlab-token.py`; `scripts/gitlab_token_permissions.py`

## Code Review: the guide for the narrower token

### Status: CONDITIONAL_PASS

### Summary

The guide is clear, and the new order "token, permissions, check, limits" is right. Both permission tables are exactly those of the check, and the results agree with the plan. The guide says openly that the token alone does not prevent a merge.

Three points should be fixed:

- A reader who follows the steps exactly gets an error in the plain check.
- The guide does not say that the `gitlab` server itself was never started with such a token.
- `implementation/SECURITY.md` still asks for the scope `api`.

The places marked "Open (2027-01-02)" are known and are not findings.

### Issues Found

#### Critical (must fix)

- None.

#### Important (should fix)

**TL-T1037-01, medium. Who follows the steps exactly gets a result that the guide calls impossible or does not explain.**

- **The plain check.** The guide says "Give the first token these permissions and no others". Step 5 of "Recommended setup" then asks for the plain check. That check needs two more permissions, "Personal Access Token: Read" and "User: Read". Tried with a stand-in for GitLab:

  | Token | Result of the plain check |
  |---|---|
  | with the two user permissions | exit code 1, one warning, as the guide says |
  | with the first table only | error, HTTP 403, **exit code 2** |

  Yet three places say that the exit code is always 1: "Check the token" ("For **every** fine-grained token"), "File mode" step 6, and the wiki page. The right sentence about HTTP 403 stands only at the end of one paragraph. Put the two permissions into the first table or directly into step 4, and say "with these two permissions" in the other places. The pin-bump checklist has the same gap.

- **The check of the permissions.** Somebody who already uses file mode has `GITLAB_PERSONAL_ACCESS_TOKEN_FILE` set. The command of the guide then warns that both variables are set, and ends with exit code 1, although every permission is right. Tried with the stand-in of the repository's tests. The guide explains only exit code 0. Add `unset GITLAB_PERSONAL_ACCESS_TOKEN_FILE` inside the brackets of the command; it does not change the user's own shell.

**TL-T1037-02, medium. The guide puts the fine-grained token first, but does not say that the `gitlab` server was never started with one.** The live check sends its own requests. "Permissions of a fine-grained token" says only that the token "allowed what the agents' tools need". That the tools were not run stands at the very end, in live check 1. Nothing says that the server itself was not started with such a token. The acceptance criterion of T1037 asks the guide to name what was not tried. Put one sentence under the heading or into the open box. The user's next run can close this point; then replace it by the result.

**TL-T1037-03, medium. `implementation/SECURITY.md`, section 2, contradicts the guide.** It still says "scope `api` limited by role". A reader who starts there makes the strong token. Say "a fine-grained token, or a legacy one with scope `api`", as the wiki table does.

#### Suggestion (nice to have)

**TL-T1037-04, low. Three sentences are not exact.**

- "Run the server as a second user" says that none of the 43 tools is for "tags or releases". Four of them read these: `get_tag`, `list_tags`, `get_release` and `list_releases`. Say "creating tags or releases".
- "The first five sections lead you to a working token." Step 5 also needs "File mode", which stands later.
- The wiki says "Use two tokens" and three points later "One token". The second one means the token of the `gitlab` server. Add "for the server".

**TL-T1037-05, low. Two gaps for a newcomer.**

- "Check the token" asks for a project "that you own". Step 1 has just made a second GitLab user. Say which of the two users creates the throwaway token. The user must be Owner of the scratch project; otherwise forbidden requests can come back as "unclear".
- The skill `gitlab-api-push-fallback` creates commits and merge requests with the login of `glab`. With a narrow second token this fails. One sentence in the row of the second token is enough.

**TL-T1037-06, low. Tests: one pins too much, two numbers are not pinned.** See "The tests".

### Is each statement true?

| Statement | Result |
|---|---|
| Both permission tables | the same as `NEEDED` (17) and `FORBIDDEN` (19) |
| "allowed", "refused", "unclear", exit code 0 | as in the code |
| Neither check prints the token or changes anything | as in the code: each request that could write is incomplete or names an absent thing |
| The results of 2027-01-01, with the exception "Repository Tag: Read" | as in the plan |
| Comments `/merge` and `/create_merge_request` | as in the plan. Issue 642861 exists, is open, and holds the sentence that the plan quotes |
| Menu path, all tiers, generally available since 19.2, token shown once | as on GitLab's page, read on 2027-01-02 |
| "Code: Download" and "Code: Push" for git | as on GitLab's page |
| `/approve`, `/rebase`, `/run_pipeline`, `/tag` | GitLab's page names them |
| "Pipeline: Read" and "Job: Read" show variables and job logs | as on GitLab's page |
| The run in the virtual machine is half done | as in version 2 of the isolation steps |
| "for every fine-grained token exit code 1" | **not true,** TL-T1037-01 |
| no tool for "tags or releases" | **not exact,** TL-T1037-04 |

I did not compare the plan with the raw output of the user's check.

### Can a newcomer follow it?

Yes, apart from TL-T1037-01 and TL-T1037-05. Tried with a made-up token in an empty environment:

- The command of "Check the token" works as written. It stops with HTTP 401 before it tries a permission, and the variable does not stay in the shell.
- The plain check ends with HTTP 401 and exit code 2.
- The commands of "File mode" make a folder with mode 0700 and a file with mode 0600.
- With an own server and without `--expected-host`, the check refuses and names the option.
- Each section link from the two documents to the token section has its target.

### The tests

They are sound. The best one compares both tables with the lists of the check, so a change of one alone fails. The order of the token types and the sentence about the merge are pinned only by their first words.

- `test_the_old_result_of_the_fine_grained_token_stands_only_as_out_of_date` looks at the whole of both documents. A later sentence such as "the browser is not usable here" would fail it. It also fails when the old result is deleted for good. Limit it to the token section and drop the demand that an old sentence exists.
- "19 permissions" and "43 tools" are written by hand in the guide. No test compares them with the lists. If a list grows, the numbers become wrong silently.

### Other texts in the repository

| Text | Contradicts now? | What to do |
|---|---|---|
| `implementation/SECURITY.md`, section 2 | yes | **change in this plan** (TL-T1037-03) |
| `docs/tracked-debt.md`, TD-T1016-01 | yes: "still calls that token not usable" | **change in this plan:** close it when "Repository Tag: Read" is proven. The grade of SEC-T660-01 belongs to T1039 |
| TD-T697-01 | yes: the token is called not usable, the legacy token the default | **close in this plan** |
| TD-T1016-02 | yes, once the run is complete: "gives no tested steps" | **close in this plan,** after the parts with a real token |
| TD-T1000-01 | its reason is gone from the guide with this commit | **close in this plan** |
| The skill `gitlab-management` | yes, but already before this change: it knows only the variable, and file mode leaves that variable empty. It also creates a project, which the first token may not | not needed here. A change also needs the generated folders and a root refresh, which the user sees first. Record it as a row in `docs/tracked-debt.md` |
| `docs/wiki/quick-start.md` | no, it points to the guide | nothing |

T1039 already has the rows of `docs/tracked-debt.md`. It can close these there.

### Order of the merges

The guide links to version 2 of the isolation steps, and version 2 links to a new section of the guide. Merge T1036 and T1037 together or shortly after each other. The two branches merge without a conflict (tried without writing a branch).

### Tried, only read, not run

**Tried:** the 196 tests of the token check and the guide, and 147 tests of six other files that read these documents: all pass, one is skipped. Also the commands above, and the public pages of GitLab, without a login.

**Only read:** the reference sections that this commit does not change.

**Not run:** a real token, a request that could change something in GitLab, the full test suite, a CI pipeline.

### Security checklist (OWASP)

- **A01 (access):** the guide asks for the smallest token, a user with a low role, and protected branches and tags. It says that GitLab's protection was not tried.
- **A02 (secrets at rest):** the token stays in memory, as before.
- **A05 (configuration):** `SECURITY.md` still leads to the stronger token (TL-T1037-03).
- The other categories do not apply. The security engineer grades security points.

## Gate Verdict

**Gate:** implementation
**Verdict:** CONDITIONAL_PASS
**Reason:** The guide is right in its main points and its tables are tested against the check. Three medium findings are open: a step that ends in an unexplained error, an untried point that is not named, and one document that says the opposite.

## VERDICT: CONDITIONAL_PASS

### Reviewed Artifacts

- Implementation: `f06bac729d75da4b8fd445392a1d6093325bce39`
- Against requirements: `plan-243-gitlab-token.md` (option 1), `task-T1037.md`
- Against architecture: `gitlab-token-handling-design-v1.md`

### Decision IDs Referenced

- ADR-018 (review depth; this change is security-relevant), ADR-015 (the findings that this plan serves)

### Conditions

- [ ] TL-T1037-01: owner technical-writer; before the merge
- [ ] TL-T1037-02: owner technical-writer; before the merge, by a sentence or by the user's result
- [ ] TL-T1037-03: owner technical-writer; before the merge

### Low findings to record (no condition of this merge)

- [ ] TL-T1037-04 to TL-T1037-06: owner technical-writer; best with the same change, otherwise as rows in `docs/tracked-debt.md`

### Blocking Issues

- None

### Merge Authorization

- Merge permitted: Yes, with conditions tracked. The open places must be filled or still say what is not known. The verdict of the security engineer, the full suite on the exact commit and a green pipeline are also needed.
- Reviewed by: Tech Lead
- Review mode: read-only (no modifications made to source)

[VERDICT] gate=code-review | result=CONDITIONAL_PASS | reviewer=tech-lead | artifact_ref=tech-lead-t1037-v1.md | date=2027-01-02
