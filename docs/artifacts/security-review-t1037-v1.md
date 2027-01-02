# Artifact: security-review-t1037-v1

> Immutable once produced; a revision is `security-review-t1037-v2.md`.

# Security review of T1037: the guide for the narrower GitLab token

- **Date:** 2027-01-02
- **Reviewer:** security-engineer (read-only)
- **Reviewed:** commit `f06bac729d75da4b8fd445392a1d6093325bce39`: `implementation/PREREQUISITES.md` (section "GitLab token"), `docs/wiki/mcp-servers.md`, `docs/wiki/mcp-pin-bump-checklist.md`, `tests/functional/test_gitlab_token_handling.py`; compared with the text before it
- **Based on:** `docs/plans/plan-243-gitlab-token.md` (T1037, T1038); `docs/artifacts/security-review-t1038-v2.md` (condition C-3)

## Answer

**CONDITIONAL_PASS** for commit `f06bac729d75da4b8fd445392a1d6093325bce39`.

| Question | Answer |
|---|---|
| Is condition C-3 met? | Yes. SEC-T1038-01 is resolved |
| Is a needed warning lost? | One half-sentence about Opencode (SEC-T1037-04). Nothing else |
| Are the three additions right? | Yes, all three |
| Is the command with `read -rsp` acceptable? | Yes, with one small addition (SEC-T1037-01) |

| Finding | Grade | State |
|---|---|---|
| SEC-T1038-01: the result claimed more than was tried | SECURITY:MEDIUM | Resolved |
| SEC-T1037-01: the check can take the real token, and a good run can end with exit code 1 | SECURITY:LOW | Open |
| SEC-T1037-02: the cited GitLab issue says less than the guide | SECURITY:LOW | Open |
| SEC-T1037-03: `SECURITY.md` still names the older, broader token only | SECURITY:LOW | Open |
| SEC-T1037-04: a warning about Opencode's own agents is lost | SECURITY:LOW | Open |
| SEC-T1037-05: the tries of 2027-01-01 have no record in the repository | SECURITY:LOW | Open |

## Condition C-3

| C-3 asks | Where it stands | Met |
|---|---|---|
| The result has the limits of the check | "Check the token": only the two tables, only this one project, the token and not the role. "Live checks", check 1: the tools were not run one by one | Yes |
| The token is not shown as the only protection | "What the token does not prevent" starts with "The token alone does not prevent a merge". The wiki says the same | Yes |
| A user of its own with a low role | Step 1, and "What the token does not prevent" | Yes |
| Protected branches and protected tags | Step 2, and "What the token does not prevent" | Yes |
| What is tried and what is only read stays apart | A table of four tries; the other commands and the three controls are marked as not tried | Yes, but see SEC-T1037-02 and SEC-T1037-05 |

The two permission tables are the same as the lists in `scripts/gitlab_token_permissions.py`: 17 needed, 19 forbidden. A test compares them.

## Statements that were moved or dropped

- **`bash: deny` for Opencode.** The rule itself still stands under "The token is not per role". The second half of the old sentence is gone: SEC-T1037-04.
- **"Live check 5, unverified".** Not lost. The guide now says "We tried none of these three, neither directly nor with a comment". The open question also still stands in the rule about a Developer token (SEC-T665-07) and at the end of "Live checks".
- **The default "legacy token with scope `api`".** It is right to replace it, because the fine-grained token limits more. The warnings that a legacy token needs are all still there:
  - the role is its only limit;
  - scope `api` also covers Git over HTTP;
  - for a project or group token, assume the same;
  - no further scopes;
  - at most 90 days.

## The three additions

1. **If no agent may merge, the agents' account must hold no token or login of a user who may merge.** Right, and needed. Every agent with a shell can use each login of that account.
2. **"Pipeline: Read" and "Job: Read" also show pipeline variables and job logs; a merge request can start a pipeline.** Right. GitLab's list of REST permissions has `GET …/pipelines/:pipeline_id/variables` under "Pipeline: Read" and `GET …/jobs/:job_id/trace` under "Job: Read". The answer for variables holds their values. Our tools do not read these two, but a shell with the token can. Which role GitLab asks for is not on the page that I read.
3. **The second token: "Code: Download" and "Code: Push", no tested list for `glab`.** Right. GitLab's page on other permissions names them for clone, pull and push. It is good that the gap for `glab` is stated.

## The command that reads the throwaway token

Acceptable as described:

- The value is typed without being shown. It is in no shell history and in no argument of a process.
- It is only in the environment of the one Python process. Other programs of the same user can read it there; the guide says so and asks to close the assistants first.
- The brackets start a subshell, so the variable is gone afterwards and `unset` is not needed. They also keep `read` from taking the next pasted line as the token.
- The guide names bash, a private scratch project and the revocation afterwards.

The addition of SEC-T1037-01 is still needed.

## Findings

### SEC-T1037-01: the check can take the real token, and a good run can end with exit code 1

- **Severity:** SECURITY:LOW
- **Category:** OWASP A07
- **Location:** `implementation/PREREQUISITES.md:145-152`; behaviour in `scripts/check-gitlab-token.py:363-380`, `:667`
- **What is wrong:** the guide recommends that `GITLAB_PERSONAL_ACCESS_TOKEN_FILE` is set. The command does not take this into account.
- **Concrete case 1:** the user presses Enter without a token. The variable is empty, so the script reads the token file and uses the real token.
- **Concrete case 2:** the user types the throwaway token and everything is right. The script warns that both variables are set and ends with exit code 1. The guide says that a good run ends with 0.
- **What can happen:** the real token is used for a check that is meant for a throwaway one. Or the user thinks that a good result is a bad one, and gets used to ignoring exit code 1.
- **Why this grade:** the token goes only to GitLab, no request can create anything, and the script stops for a legacy token and for a project that the token cannot read. The output also names the source of the token.
- **Fix:** empty the file variable for this one command. Then an empty input ends with "no token" and exit code 2, and the warning does not appear.

  ```bash
  # Before
  ( read -rsp 'Throwaway token: ' t; echo
    GITLAB_PERSONAL_ACCESS_TOKEN="$t" python3 scripts/check-gitlab-token.py --check-permissions --project GROUP/PROJECT )
  # After
  ( read -rsp 'Throwaway token: ' t; echo
    GITLAB_PERSONAL_ACCESS_TOKEN_FILE= GITLAB_PERSONAL_ACCESS_TOKEN="$t" \
      python3 scripts/check-gitlab-token.py --check-permissions --project GROUP/PROJECT )
  ```

### SEC-T1037-02: the cited GitLab issue says less than the guide

- **Severity:** SECURITY:LOW
- **Category:** OWASP A04
- **Location:** `implementation/PREREQUISITES.md:170`
- **What is wrong:** the guide says "GitLab describes this in issue 642861". The issue is an open task of two lines. It says that GitLab's "personal agents" get only a short list of these commands until each command declares the permission that it needs. It does not say that a comment ignores the permissions of a token.
- **What can happen:** a reader looks there for the proof, does not find it, and doubts the warning. Or a reader thinks that the gap is closed when that task is closed.
- **Why this grade:** the warning itself does not depend on the issue.
- **Fix:**

  ```text
  Before: GitLab describes this in [issue 642861](…).
  After:  GitLab has an open task that points to the same gap: its own "personal agents" get only a short
          list of commands until each command declares the permission that it needs ([issue 642861](…)).
          It does not speak of other tokens.
  ```

### SEC-T1037-03: `SECURITY.md` still names the older, broader token only

- **Severity:** SECURITY:LOW
- **Category:** OWASP A05
- **Location:** `implementation/SECURITY.md:30`
- **What is wrong:** it still says "scope `api` limited by role". The guide and the wiki now put the fine-grained token first.
- **What can happen:** a reader who starts there creates the broader token.
- **Why this grade:** the line also links to the guide, and a token with scope `api` and a low role is still allowed.
- **Fix:**

  ```text
  Before: scope `api` limited by role, expiry at most 90 days
  After:  a fine-grained token, or a legacy one with scope `api`, of a user with a low role; expiry at most 90 days
  ```

### SEC-T1037-04: a warning about Opencode's own agents is lost

- **Severity:** SECURITY:LOW
- **Category:** OWASP A01
- **Location:** `implementation/PREREQUISITES.md:89`
- **What is wrong:** the old introduction said that on Opencode "your own agents and the built-in agents keep the default", which is a shell. The new text only says that every *generated* agent without `execute` has none.
- **What can happen:** an Opencode user thinks that agents without `execute` cannot read the token through a shell. That is not true for the built-in agents and for agents of their own.
- **Why this grade:** the wiki page still says that the built-in agents get no deny of their own.
- **Fix:** add to the introduction: "On Opencode the built-in agents and agents of your own have a shell by default."

### SEC-T1037-05: the tries of 2027-01-01 have no record in the repository

- **Severity:** SECURITY:LOW
- **Category:** OWASP A09
- **Location:** `implementation/PREREQUISITES.md:91`, `:110`, `:161-168`; `docs/wiki/mcp-servers.md:99-100`; `docs/plans/plan-243-gitlab-token.md:31`
- **What is wrong:** the guide sends the reader to plan-243 for the "plan and results". At this commit the plan says "Nothing of this is tried yet". I found no other record, and I have not seen the output. So I can judge the wording, not the result.
- **What can happen:** nobody can check later what was tried, with which role and on which branch. This matters, because the warning about comments rests on two tries.
- **Why this grade:** the statements lead to more care, not to less.
- **Fix:** add an addendum to the plan before merge request B, without private names and without a token. It should hold: the date, the permissions of the token, the role of its user, whether the branch was protected, each request or comment, and GitLab's answer.

## Recommendations

1. Name in "What the token does not prevent" that the way through comments cannot be closed in the token. "Work Item: Create" covers comments on issues and merge requests, and "Merge Request: Create" covers discussions there. The agents need both.
2. "None of them for merging, pushing, tags or releases" (line 186) is not exact: four of the 43 tools *read* tags and releases. Better: "none of them merges, pushes, or creates a tag or a release".
3. Add a test that holds the three controls and the sentence that they were not tried. At present one could delete them and every test stays green.
4. For the second token, add: leave out "Code: Push" if your agents do not need to push.
5. Say in "Check the token": use a terminal that no assistant opened. The steps for the isolation already say it.
6. Worth a try later: a Developer user writes `/merge` on a merge request into a protected branch. The guide's main advice rests on this, and it is only read so far.

## What I did not check

- I ran nothing: no test, no script, no request with a token.
- I read the files in the worktree that was named to me. I did not verify the commit id.
- In the wiki page I compared the part up to "Package pins" (line 206), not the rest.
- I did not follow the path through GitLab's menus.
- Read at GitLab on 2027-01-02, as extracts: [fine-grained tokens](https://docs.gitlab.com/auth/tokens/fine_grained_access_tokens/), [REST permissions](https://docs.gitlab.com/auth/tokens/fine_grained_access_tokens_rest/), [other permissions](https://docs.gitlab.com/auth/tokens/fine_grained_access_tokens_other/), [quick actions](https://docs.gitlab.com/user/project/quick_actions/), [protected branches](https://docs.gitlab.com/user/project/repository/branches/protected/), [pipelines](https://docs.gitlab.com/api/pipelines/), [issue 642861](https://gitlab.com/gitlab-org/gitlab/-/issues/642861).

## Gate Verdict: Security

- **Gate:** security
- **Executor:** security-engineer
- **Date:** 2027-01-02
- **Target:** `f06bac729d75da4b8fd445392a1d6093325bce39`

### Verdict: CONDITIONAL_PASS

### Findings

| Id | Severity | State |
|---|---|---|
| SEC-T1038-01 | SECURITY:MEDIUM | resolved |
| SEC-T1037-01 | SECURITY:LOW | open |
| SEC-T1037-02 | SECURITY:LOW | open |
| SEC-T1037-03 | SECURITY:LOW | open |
| SEC-T1037-04 | SECURITY:LOW | open |
| SEC-T1037-05 | SECURITY:LOW | open |

### Conditions

- [ ] L-1: SEC-T1037-01 to SEC-T1037-04 are fixed in the text. Owner: technical-writer. Deadline: before merge request B.
- [ ] L-2: the record of the tries of 2027-01-01 is in plan-243 (SEC-T1037-05). Owner: orchestrator. Deadline: before merge request B.
- [ ] G-1, "Repository Tag: Read": a run of `--check-permissions` with a throwaway token that has exactly the first table. Expected: every needed request allowed, the 19 forbidden permissions refused, none unclear, exit code 0, last line "result: ok for the requests above only". Only then the "Open" box goes. Without such a run the box stays. Owner: the user runs it, technical-writer writes it. Deadline: before merge request B, or, if the box stays, before the real token is created (2027-01-26).
- [ ] G-2, the isolation: the box under "Run the server as a second user" says exactly what `docs/artifacts/security-review-t1038-isolation-v3.md`, R-1 to R-7, shows. Owner: technical-writer. Deadline: before merge request B.
- [ ] G-3: security-engineer reads the changed places. If a result differs from G-1 or G-2, merge request B waits for that look. Owner: security-engineer. Deadline: before merge request B.
- [ ] G-4: the full suite on the exact commit and the pipeline are green. Owner: orchestrator. Deadline: before merge request B.

### Summary

The guide now says plainly that the token does not prevent a merge, and what helps instead. Five small points remain, all in the text or in the record.

## VERDICT: CONDITIONAL_PASS

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 1 | 1 | 0 |
| LOW | 5 | 0 | 5 |

### Justification

There is no CRITICAL or HIGH finding, no breach of an Immutable Security Constraint, and no required control is removed or weakened. SEC-T1038-01 is resolved. The five LOW findings have a fix, an owner and a deadline.

### Conditions

- SEC-T1037-01 to -04: owner=@technical-writer, remediation=the texts above, deadline=before merge request B
- SEC-T1037-05: owner=@orchestrator, remediation=addendum to plan-243, deadline=before merge request B
- G-1 to G-4: owners and deadlines as above

### Blockers

None.

### OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 2 (1 resolved) |
| A02: Cryptographic Failures | Yes | 0 |
| A03: Injection | Yes | 0 |
| A04: Insecure Design | Yes | 1 |
| A05: Security Misconfiguration | Yes | 1 |
| A06: Vulnerable Components | No (no component changed) | 0 |
| A07: Auth Failures | Yes | 1 |
| A08: Data Integrity Failures | No (documentation only) | 0 |
| A09: Logging & Monitoring | Yes | 1 |
| A10: SSRF | No (documentation only) | 0 |

[VERDICT] gate=security | result=CONDITIONAL_PASS | reviewer=security-engineer | artifact_ref=docs/artifacts/security-review-t1037-v1.md | target=f06bac729d75da4b8fd445392a1d6093325bce39 | date=2027-01-02
