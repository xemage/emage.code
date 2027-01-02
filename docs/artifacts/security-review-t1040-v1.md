# Artifact: security-review-t1040-v1

> Immutable once produced; a revision is `security-review-t1040-v2.md`.

# Security review of T1040: the plain check reads the permissions of a fine-grained token

- **Date:** 2027-01-02
- **Reviewer:** security-engineer (read-only)
- **Reviewed:** commit `fed60ea910754ca49d1bab1c0f3aa2060e4628cf`:
  - `scripts/check-gitlab-token.py`, `scripts/gitlab_token_permissions.py`
  - `tests/functional/test_gitlab_token_granted.py`, `test_check_gitlab_token.py`, `test_gitlab_token_permissions.py`, and the documentation tests in `test_gitlab_token_handling.py`
  - `implementation/PREREQUISITES.md`, `docs/wiki/mcp-servers.md`, `docs/wiki/mcp-pin-bump-checklist.md`, the changed places
- **Based on:** `docs/tasks/task-T1040.md`; `docs/plans/plan-243-gitlab-token.md`; SEC-T1038-03 in `docs/artifacts/security-review-t1038-v2.md` and `docs/tracked-debt.md`

## Answer

**CONDITIONAL_PASS** for commit `fed60ea910754ca49d1bab1c0f3aa2060e4628cf`.

| Question | Answer |
|---|---|
| Can a token that may do too much end with exit code 0? | Not in a form that GitLab's source describes. One unclear form can (SEC-T1040-03) |
| Can a token that reaches too far end with exit code 0? | A group, all projects or the whole server: no. A wrong single project, or one too many: yes (SEC-T1040-01) |
| Can the output hold the token or a project? | Not the token, and no number. A name only in an unlikely form (SEC-T1040-04) |
| Is a legacy token treated as before? | Yes |
| Do the texts say what is not known yet? | "Not tried": yes. "Stored, not enforced": not in the guide (SEC-T1040-02) |
| May the user check the two real tokens with it? | The first one yes, after the fixes. The second one no |
| Is SEC-T1038-03 closed? | Not yet. See "What closes SEC-T1038-03" |

| Finding | Grade | State |
|---|---|---|
| SEC-T1040-01: a wrong project gives no warning, and the guide says it is noticed | SECURITY:LOW | Open |
| SEC-T1040-02: exit code 0 replaces the comparison by eye before anyone has seen a real answer | SECURITY:LOW | Open |
| SEC-T1040-03: an answer of an unclear kind is read as a legacy token | SECURITY:LOW | Open |
| SEC-T1040-04: the lines to send us can hold a name that is a key | SECURITY:LOW | Open |

## What I tried to get past the check

By reading, not by running.

| Case | What happens |
|---|---|
| A forbidden permission, or one outside the table | Warning with its name |
| The right permission in the wrong place, such as "Project: Read" for the user | Warning |
| A whole group, all groups and projects, all personal projects, the whole server | Warning |
| An unknown access word, or one in capitals | "NOT checked completely", exit code 1 |
| A permission in capitals or in the words of the form | The same |
| An empty list, no list, another type, a key more or less | The same |
| `true`, 0 or a text as the number of a project; both numbers; none | The same |
| The same permission or the same project twice | Counted once. Two entries that each hold only a part give a warning too many, never one too few |
| A fine-grained token without the list | "NOT checked completely", if `granular` is `true`; else see SEC-T1040-03 |
| A good entry next to an unknown one | Warning. What is forbidden is still named |
| More than 40 permissions outside the table | The rest is counted. The forbidden ones come first and are never cut |
| A further scope next to `granular` | Warning |
| A permission whose name is wrong in our table | Warning, so an error there is on the safe side |

Two properties make this strong. Everything that is not exactly as expected is a warning. And exit code 0 needs a list with exactly the 17 permissions for each project and the two for the user.

**The source.** I compared the form with GitLab's source at the named commit, as extracts. The four keys, the five access words and the rule for the two numbers agree with it. I did not see the helper that loads the list, so I cannot say that it never leaves an entry out.

## Findings

### SEC-T1040-01: a wrong project gives no warning, and the guide says it is noticed

- **Severity:** SECURITY:LOW
- **Category:** OWASP A01
- **Location:** `implementation/PREREQUISITES.md:154`, `:159`, `:163`; `scripts/gitlab_token_permissions.py:574-587`; `docs/wiki/mcp-pin-bump-checklist.md:60`

**What is wrong.** The check counts single projects and cannot know which ones are right. That is a sensible limit. But line 154 says that the plain check notices another project, and the output does not ask the user to look.

**Concrete case.** The user picks one project too many in the form. The check prints "the token covers 3 single project(s)" and ends with "result: ok" and exit code 0.

**What can happen.** The agents can read and write issues in a project that was not meant for them.

**Why this grade.** The user chooses the projects, the number is printed, and line 163 says where to look.

**Fix, in the code.** One more information line for a fine-grained token, next to `NOT_COMPARED`:

```python
WHICH_PROJECTS = "not checked: whether these are the right projects; look at the page of the token in GitLab"
...
infos += [WHICH_PROJECTS, NOT_COMPARED]   # before: infos.append(NOT_COMPARED)
```

**Fix, in the guide.**

Line 154, old:

```text
The plain check does (SEC-T1038-03).
```

New:

```text
The plain check names another permission and counts the projects (SEC-T1038-03).
```

Line 159, old:

```text
- **Exit code 0:** the token has exactly these permissions, for single projects only, and nothing else is wrong.
```

New:

```text
- **Exit code 0:** GitLab lists exactly these permissions for the token, for single projects only, and nothing else is wrong. A wrong project, or one too many, gives no warning.
```

Line 163: see SEC-T1040-02.

**Fix, in the checklist,** line 60, old:

```text
it also compares the token's permissions and projects with our table (not yet tried with a real token).
```

New:

```text
it also compares the token's permissions with our table and counts its projects; look at the token's page in GitLab to see which ones they are (not yet tried with a real token).
```

### SEC-T1040-02: exit code 0 replaces the comparison by eye before anyone has seen a real answer

- **Severity:** SECURITY:LOW
- **Category:** OWASP A04
- **Location:** `implementation/PREREQUISITES.md:163`, `:165`

**What is wrong.** Until now the guide asked the user to compare the page of the token with the table by eye. Now it asks for that only when the check does not understand the answer. But what the check understands was only read in the source. The guide also does not say that the list shows what GitLab stored, not what it enforces. Only the description at the top of the script says so.

**Concrete case.** GitLab leaves an entry out of the list, for a reason that we did not see in the source. The rest is exactly the table. The check ends with exit code 0, and nobody looks at the page.

**What can happen.** A permission too many stays in the real token.

**Why this grade.** I found no sign that GitLab leaves something out. One look at the page is enough to settle it.

**Fix.** Line 163, old:

```text
The check counts the projects and does not name them. Look at the page of the token in GitLab to see which ones they are. The comparison is for the first token only; the second one has other permissions.
```

New:

```text
The check counts the projects and does not name them. So always look at the page of the token in GitLab: are these the right projects, and only these? The list shows what GitLab stored for the token, not what GitLab enforces. What GitLab refuses is shown by the first check, with a throwaway token. The comparison is for the first token only; the second one has other permissions, so compare that one by eye with what you need.
```

Line 165, old:

```text
> **Not yet tried with a real token (2027-01-02).** We read the form of GitLab's list in its source. GitLab sends the list since version 19.5. If it is missing or has another form, the check says "permissions NOT checked completely" and ends with exit code 1. Then compare the page of the token with step 4 and the first table by eye, and send us the lines "form of the answer". They hold no values.
```

New:

```text
> **Not yet tried with a real token (2027-01-02).** We read the form of GitLab's list in its source. So for now, also compare the page of the token with step 4 and the first table by eye, even after exit code 0. GitLab sends the list since version 19.5. If it is missing or has another form, the check says "permissions NOT checked completely" and ends with exit code 1. Then send us the lines "form of the answer". They hold no values.
```

### SEC-T1040-03: an answer of an unclear kind is read as a legacy token

- **Severity:** SECURITY:LOW
- **Category:** OWASP A04
- **Location:** `scripts/check-gitlab-token.py:458-467`

**What is wrong.** The check treats a token as fine-grained only if `granular` is exactly `true` or the list is not empty. Everything else goes the way of a legacy token, also when the answer contradicts that.

**Concrete case.** Each of these answers ends with exit code 0 and "result: ok (scope, expiry and owner only ...)", if the rest is good:

- `"granular": "true"`, `"scopes": ["api"]`, no list
- `"granular": 1`, `"scopes": []`, no list
- `"granular_scopes": []`, `"scopes": []`, no `granular`

If `scopes` holds `granular`, there is already a warning.

**What can happen.** After a change in GitLab, a token whose permissions nobody compared gets a good result. That is against the acceptance criterion "An answer in an unknown form is never read as good".

**Why this grade.** By its source, GitLab sends `true` or `false`, and the list only for a fine-grained token. So this cannot happen today.

**Fix.** A warning at the start of the legacy way:

```python
# Before
    if granular:
        _check_fine_grained(self_info, out)
        return

# After
    if granular:
        _check_fine_grained(self_info, out)
        return
    if self_info.get("granular", False) is not False or "granular_scopes" in self_info:
        out.warnings.append("the answer does not say clearly whether the token is fine-grained; its power is unknown")
```

A legacy token has `"granular": false` or no such key, and no list, so nothing changes for it. Add the three cases above as tests. The older test with `"granular": "true"` then sees two warnings instead of one.

### SEC-T1040-04: the lines to send us can hold a name that is a key

- **Severity:** SECURITY:LOW
- **Category:** OWASP A09
- **Location:** `scripts/gitlab_token_permissions.py:557-565`; `implementation/PREREQUISITES.md:165`

**What is wrong.** The lines "form of the answer" show the names of keys. A key of small letters and underscores is shown as it is. The comment says that a key that could be a name is not shown. That holds for a name with a slash, a hyphen, a capital or a digit, but not for a simple one.

**Concrete case.** A later GitLab sends the list as `{"acme": {...}}`, with the name of a private group as the key. The output then shows `acme`, and the guide asks the user to send us these lines.

**What can happen.** The name of a private group becomes public.

**Why this grade.** GitLab's answer has fixed keys today. It would need another form and a simple name. The user also sees the lines before sending them.

**Fix.** Show only words from a fixed list:

```python
# Before
        keys = {key if re.fullmatch(r"[a-z][a-z_]{0,39}", key) else "(another key)": item for key, item in value.items()}

# After
FORM_KEYS = SCOPE_KEYS | {"granular", "scopes", "granular_scopes", "id", "name", "type", "project", "projects", "group",
                          "groups", "namespace", "namespace_id", "resource", "action", "boundary", "read"}
...
        keys = {key if key in FORM_KEYS else "(another key)": item for key, item in value.items()}
```

Add a test with a key such as `acme`, and correct the sentence in the description of `_form`.

## The output

- **The token.** The code puts it into no line. If GitLab sent it back, it would be replaced before the line is cut. A test covers this, also for a token that looks like a permission.
- **Projects and groups.** Their numbers are never printed. The name of the token is not printed.
- **Text of the server.** The name of a permission is printed only if it has small letters, digits and underscores. Every line is cleaned and cut at 200 characters.
- **The owner.** The user name of the token's owner is printed, as before. The user should know this before sharing the whole output.

## The legacy token

I compared the function with the version before. For a legacy token the lines, the warnings and the exit code are the same. The new module is not loaded. A test holds the kinds of lines and their order.

## The two real tokens

**The first token, for the `gitlab` server: yes,** after the fixes above:

1. The user runs the plain check, not an agent, in a terminal that no assistant opened.
2. The user compares the page of the token with the table by eye, once, and looks at the projects.
3. The mode `--check-permissions` stays for a throwaway token.
4. The old token is revoked only when the new one works.

**The second token, for `glab` and git: no.** It has other permissions, so the check would warn about them. Without the two user permissions it stops with exit code 2. Do not add these two only for the check. The user compares this token by eye: only the permissions that are needed, only the right projects, at most 90 days.

## What closes SEC-T1038-03

1. SEC-T1040-01 to -04 are fixed.
2. The user has run the plain check with the first real token, and the check understood the list: no line "NOT checked completely".
3. The user has compared the page of the token once, and it shows the same permissions and the same number of projects as the output.
4. The date, the version of the script and the result stand in plan-243, without the token, a user name or a project.
5. The sentences "not yet tried" are replaced by what was tried. They stand in the guide, the wiki, the checklist, the help and the two scripts.
6. The row moves to "Closed since v47" with this evidence, and security-engineer reads that change.

If the check does not understand the answer, the item stays open and the comparison by eye stays valid. The due date does not move.

**The row until then.** I agree with this text. It replaces the column "What" of SEC-T1038-03 in `docs/tracked-debt.md`; owner and due date stay:

```text
SECURITY:LOW. `scripts/check-gitlab-token.py` reads `granular_scopes`, the token's own list of permissions and projects, since T1040 and warns about every permission that is not in the table. Nobody has seen a real answer yet, and a wrong single project gives no warning. To close: a run with the real token of the `gitlab` server, and one comparison with the token's page in GitLab by eye (`security-review-t1040-v1.md`, "What closes SEC-T1038-03"). Until then the user compares by eye, also after exit code 0.
```

## To the last review

- **R-7 is met** by the user's report of 2027-01-02: the throwaway token is revoked and the machine is deleted.
- **The restart.** In `security-review-t1038-v3.md` I called R-1 met. The user has now said about the restart: "Not sure but I think no". So that part of R-1 was probably not done. An open root session of the agent could have read the throwaway token. The result of the run stays valid, because the check ran as the user without rights, and the token is revoked. Record the answer in plan-243. For a run with a token that matters, the restart is necessary.

## What I did not check

- I ran nothing: no test, no script, no request with a token. I did not receive test results for this commit.
- I did not look up the names of the permissions in GitLab's files. A wrong name would give a warning, not a good result.
- I did not see the helper in GitLab that loads the list.
- I read the files in the worktree that was named to me, and the commit id in the repository's files.
- Read at GitLab on 2027-01-02, as extracts: the four files that the script names, at commit `93c4c1e9c17b`, and [personal access tokens API](https://docs.gitlab.com/api/personal_access_tokens/).

## Gate Verdict: Security

- **Gate:** security
- **Executor:** security-engineer
- **Date:** 2027-01-02
- **Target:** `fed60ea910754ca49d1bab1c0f3aa2060e4628cf`

The verdict also holds for a later commit that adds only the fixes as written here with their tests, the text of the debt row, this artifact, and entries in the plan, the task list or a checkpoint. If a fix is made in another way, security-engineer takes a short look first.

### Verdict: CONDITIONAL_PASS

### Findings

| Id | Severity | State |
|---|---|---|
| SEC-T1040-01 | SECURITY:LOW | open |
| SEC-T1040-02 | SECURITY:LOW | open |
| SEC-T1040-03 | SECURITY:LOW | open |
| SEC-T1040-04 | SECURITY:LOW | open |
| SEC-T1038-03 | SECURITY:LOW | open, tracked as debt; the code is there, the proof is missing |

### Conditions

- [ ] N-1: SEC-T1040-01 to SEC-T1040-04 are fixed. Owner: devops-engineer. Deadline: before the merge.
- [ ] N-2: the row of SEC-T1038-03 has the text above. Owner: orchestrator. Deadline: before the merge.
- [ ] N-3: the full suite and the pipeline are green on the exact commit. Owner: orchestrator. Deadline: before the merge.
- [ ] N-4: the run with the first real token and the comparison by eye. Owner: the user; the orchestrator records it. Deadline: 2027-01-26, and before T1039.
- [ ] N-5: the texts "not yet tried" are replaced and the row is closed, or it stays open with the reason. Owner: devops-engineer, then a look by security-engineer. Deadline: 2027-01-26, and before T1039.

### Summary

The comparison is strict: whatever is not exactly as expected is a warning. Four small gaps are left, most of them in what the guide promises. The list must be seen once from a real token before the comparison by eye can go.

## VERDICT: CONDITIONAL_PASS

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 5 | 0 | 5 |

### Justification

There is no CRITICAL, HIGH or MEDIUM finding. I found no breach of an Immutable Security Constraint, and no required control is removed or weakened. The five LOW findings have a fix, an owner and a deadline.

### Conditions

- SEC-T1040-01 to SEC-T1040-04: owner=@devops-engineer, remediation=the fixes above, deadline=before the merge
- N-2, N-3: owner=@orchestrator, remediation=the debt row; suite and pipeline on the exact commit, deadline=before the merge
- SEC-T1038-03 (N-4, N-5): owner=@user for the run, @devops-engineer for the texts, remediation=see "What closes SEC-T1038-03", deadline=2027-01-26 and before T1039

### Blockers

None.

### OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 2 |
| A02: Cryptographic Failures | Yes (the token is in no output) | 0 |
| A03: Injection | Yes (text of the server is cleaned) | 0 |
| A04: Insecure Design | Yes | 2 |
| A05: Security Misconfiguration | Yes | 0 |
| A06: Vulnerable Components | Yes (standard library only) | 0 |
| A07: Auth Failures | Yes | 0 |
| A08: Data Integrity Failures | Yes (unknown forms of the answer) | 0 |
| A09: Logging & Monitoring | Yes | 1 |
| A10: SSRF | Yes (the two requests and the fixed host are unchanged) | 0 |

[VERDICT] gate=security | result=CONDITIONAL_PASS | reviewer=security-engineer | artifact_ref=docs/artifacts/security-review-t1040-v1.md | target=fed60ea910754ca49d1bab1c0f3aa2060e4628cf | date=2027-01-02
