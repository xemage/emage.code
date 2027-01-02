# Artifact: security-review-t1038-v3

> Immutable once produced; a revision is `security-review-t1038-v4.md`.

# Security review of T1036 and T1037: last look before the merge

- **Date:** 2027-01-02
- **Reviewer:** security-engineer (read-only)
- **Reviewed:** commit `9172abba657b63e46adf3fdb0b6042da85d2f8d8` (merge request !787):
  - `docs/artifacts/gitlab-server-isolation-steps-v2.md`
  - `implementation/PREREQUISITES.md`, section "GitLab token"
  - `docs/wiki/mcp-servers.md` and `docs/wiki/mcp-pin-bump-checklist.md`, the changed places
  - `implementation/SECURITY.md`, section 2
  - `docs/plans/plan-243-gitlab-token.md`, section "Results so far"
- **Also read:** the orchestrator's notes of the user's output (parts 2 and 3 of the run) and the raw output of part 4. Both stay private.
- **Based on:** `docs/artifacts/security-review-t1037-v1.md`; `docs/artifacts/security-review-t1038-isolation-v3.md`; `docs/artifacts/security-review-t1038-v2.md`

This review closes both earlier ones, the guide (T1037) and the isolation (T1036), for this merge request.

## Answer

**CONDITIONAL_PASS** for commit `9172abba657b63e46adf3fdb0b6042da85d2f8d8`.

| Question | Answer |
|---|---|
| Are the findings of both reviews resolved? | Yes, all but SEC-T1038-03 (LOW), which is tracked as debt |
| Did the run with a real token show what it should show? | Yes |
| Do the public texts say only what was tried? | Yes, except for one row in the steps (T-1) |
| Is there a new finding? | No |
| May the merge happen before the token is revoked and the machine is deleted? | Yes. Both are due by 2027-01-03 |

## The findings

| Finding | Grade | State | Where |
|---|---|---|---|
| SEC-T1038-01: the result claimed more than was tried | SECURITY:MEDIUM | Resolved | "Permissions of a fine-grained token" and "Check the token" name the limits |
| SEC-T1038-03: further permissions or another project are not noticed | SECURITY:LOW | Open, tracked | Row in `docs/tracked-debt.md`, due 2027-01-26 and before T1039 |
| SEC-T1038-10: a proxy login in the process list | SECURITY:LOW | Resolved | Earlier look |
| SEC-T1038-11: swap is on, and the steps gave no command | SECURITY:LOW | Resolved | Step 3. `swapoff -a` and `swapon --show` are now also run |
| SEC-T1037-01: the check can take the real token | SECURITY:LOW | Resolved | The command sets both variables. The text explains exit code 1 |
| SEC-T1037-02: the cited GitLab issue says less than the guide | SECURITY:LOW | Resolved | The guide now says that the issue does not speak of other tokens |
| SEC-T1037-03: `SECURITY.md` names only the broader token | SECURITY:LOW | Resolved | Section 2 names the fine-grained token first |
| SEC-T1037-04: a warning about Opencode is lost | SECURITY:LOW | Resolved | First paragraph of "GitLab token" |
| SEC-T1037-05: the tries of 2027-01-01 have no record | SECURITY:LOW | Resolved | plan-243, "Results so far". It also says what was not recorded |

SEC-T1038-02 and SEC-T1038-04 to -09 were resolved in earlier looks.

## The conditions of both reviews

| Condition | State |
|---|---|
| G-1: a token with exactly the first table passes the permission check | Met. Every needed permission was allowed, "Repository Tag: Read" included; 19 were refused; none was unclear |
| G-2: the guide says exactly what the run showed | Met |
| G-3: security-engineer reads the changed places | Met with this review |
| R-1: the order in part 2 | Met, with a correction of the text (T-1) |
| R-2: the check with the scratch project | Met. 41 lines, all `PASS`. GitLab answered 404 for a project that does not exist |
| R-3: the token in the log | Met. 0 times |
| R-4: real calls | Met, with one limit (below) |
| R-5: the text agrees with the run and holds nothing private | Met. I found no token, private address, host, account or project name |
| R-6: the merged scripts are those of the run | Open, before the merge |
| R-7: the token is revoked and the machine deleted | Open, by 2027-01-03 |
| G-4 and K-6: suite and pipeline on the exact commit | Open, before the merge |

K-2, K-4 and K-5 of the older review are covered by R-1 and R-5 to R-7.

**Two results differ from what I asked for. I accept both.**

- **The exit code of the permission check.** I asked for 0. The check gave one warning, because the token file has the mode 0440. That mode is right for the isolated server. By the code the exit code is then 1; it was not printed. The result line was "result: ok for the requests above only".
- **The read call in part 4.** I asked for a call by the assistant. Claude Code showed the server as connected, and a small program sent the calls through the same command, as the user without rights. The isolation does not depend on who sends the call. The steps name this under "Not run yet".

## One correction in the steps (T-1)

`docs/artifacts/gitlab-server-isolation-steps-v2.md`, table "Parts 2 to 4", row "Part 2, by the user". The orchestrator checked the user's own account before the run. The row reads as if the user had checked it in part 2.

Old:

```text
The user's own account had no administrator rights and no key of the agent.
```

New:

```text
The user's own account had no administrator rights and no key of the agent; the agent had checked that before the run.
```

The same row says that the machine was restarted. The notes that I read do not name the restart. If the orchestrator has it from the user, the sentence stays. If not:

Old:

```text
The agent's key for root was removed, then the machine was restarted.
```

New:

```text
The agent's key for root was removed. Whether the machine was then restarted was not recorded.
```

This does not change the result of the run. The restart protects the throwaway token from a root session that is still open. The check of the isolation runs as the user without rights.

## The merge before the token is revoked

The merge may come first. In `security-review-t1038-isolation-v3.md` I had asked for R-7 before the merge. I change that, for these reasons:

- Nothing in the merge request depends on the token or on the machine.
- I found no token in the texts of this merge request.
- The token is limited to one private scratch project.

It should still happen soon. Until then the agent's user on that machine can use the server. A command in a comment has the rights of the token's user, and in the scratch project that is the highest role. So until the token is revoked, no agent works on that machine.

## Recommendations

None of these holds up the merge.

1. **Commands that name another project.** GitLab's documentation has `/move` and `/clone`, which move or copy an issue to another project. If they work in a comment like `/merge` did, they may reach a project outside the limit of the token, where the user has the rights. I only read this; nobody tried it. Step 1 of the guide already helps: the agents' user is a member only of the projects in which they work. A possible addition in "What the token does not prevent":

   Old:

   ```text
   and, in a comment on a commit, `/tag`. We did not try them.
   ```

   New:

   ```text
   and, in a comment on a commit, `/tag`. `/move` and `/clone` name another project, so a command may also reach a project outside the limit of the token, if the user has the rights there. We did not try any of these.
   ```

2. **Two debt rows are out of date with this merge:** TD-T1016-01 (the guide calls the fine-grained token not usable) and TD-T1016-02 (no tested steps). Close them with the evidence, in this merge request or at the end of the plan. SEC-T660-01 and SEC-T665-01 stay open; this review does not change them.
3. **Still worth a try:** a user with the role Developer writes `/merge` on a merge request into a protected branch. The main advice of the guide rests on this, and it is only read so far.
4. **Still worth a test:** one that holds the three controls in "What the token does not prevent", and one for a token of 4096 and of 4097 characters. I did not see either; I did not read all tests.

## What I did not check

- I ran nothing. The results of the run come from the orchestrator's notes and from the raw output of part 4.
- I did not compare `scripts/gitlab-isolation` with the commit of the run (R-6).
- I read the commit id in the repository's files. I did not verify that the worktree has no other changes.
- Not tried by anybody, and named in the steps: a tool call by an assistant itself, commands in comments through this server, a lasting change of the swap, `sudo-rs`, arm64, Ubuntu, a GitLab server of your own, a proxy.
- Read at GitLab on 2027-01-02, as an extract: [quick actions](https://docs.gitlab.com/user/project/quick_actions/).

## Gate Verdict: Security

- **Gate:** security
- **Executor:** security-engineer
- **Date:** 2027-01-02
- **Target:** `9172abba657b63e46adf3fdb0b6042da85d2f8d8`

The verdict also holds for a later commit of this merge request that adds only this artifact, the texts of T-1 and recommendations 1 and 2, and entries in the plan, the task list or a checkpoint.

### Verdict: CONDITIONAL_PASS

### Findings

| Id | Severity | State |
|---|---|---|
| SEC-T1038-01 | SECURITY:MEDIUM | resolved |
| SEC-T1038-03 | SECURITY:LOW | open, tracked as debt |
| SEC-T1038-10 | SECURITY:LOW | resolved |
| SEC-T1038-11 | SECURITY:LOW | resolved |
| SEC-T1037-01 | SECURITY:LOW | resolved |
| SEC-T1037-02 | SECURITY:LOW | resolved |
| SEC-T1037-03 | SECURITY:LOW | resolved |
| SEC-T1037-04 | SECURITY:LOW | resolved |
| SEC-T1037-05 | SECURITY:LOW | resolved |

### Conditions

- [ ] T-1: the row "Part 2, by the user" is corrected as above, and the restart is confirmed or its sentence changed. Owner: orchestrator. Deadline: before the merge.
- [ ] R-6: `git diff --exit-code aaafdc1e <merge commit> -- scripts/gitlab-isolation` shows no difference. If it shows one, the merge waits for a new look. Owner: orchestrator. Deadline: before the merge.
- [ ] G-4 and K-6: the full suite and the pipeline are green on the exact commit. Owner: orchestrator. Deadline: before the merge.
- [ ] R-7: the throwaway token is revoked and the machine is deleted. No agent uses the machine until then. Owner: the user; the orchestrator records it in plan-243. Deadline: 2027-01-03, and in any case before the real tokens are created.
- [ ] SEC-T1038-03: the check reads `granular_scopes`. Owner: devops-engineer. Deadline: 2027-01-26, and before T1039.

### Summary

The steps ran from start to end with a real token, and the assistant's user could not read it. The guide says plainly that neither the token nor the isolation prevents a merge, and what helps instead. Before the merge, one row, one comparison and the pipeline are left.

## VERDICT: CONDITIONAL_PASS

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 1 | 1 | 0 |
| LOW | 8 | 7 | 1 |

### Justification

No CRITICAL, HIGH or MEDIUM finding of these reviews is open. I found no breach of an Immutable Security Constraint, and no required control is removed or weakened. The one open LOW finding has a row in `docs/tracked-debt.md`. It is not a PASS, because the conditions above are still to be met.

### Conditions

- T-1: owner=@orchestrator, remediation=correct the row, deadline=before the merge
- R-6: owner=@orchestrator, remediation=compare the scripts with the commit of the run, deadline=before the merge
- G-4, K-6: owner=@orchestrator, remediation=suite and pipeline on the exact commit, deadline=before the merge
- R-7: owner=@user, remediation=revoke the token and delete the machine, deadline=2027-01-03
- SEC-T1038-03: owner=@devops-engineer, remediation=read `granular_scopes`, deadline=2027-01-26 and before T1039

### Blockers

None.

### OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 3 (2 resolved) |
| A02: Cryptographic Failures | Yes | 2 (resolved) |
| A03: Injection | No (no code changed since the last look, R-6) | 0 |
| A04: Insecure Design | Yes | 1 (resolved) |
| A05: Security Misconfiguration | Yes | 1 (resolved) |
| A06: Vulnerable Components | No (pins unchanged, R-6) | 0 |
| A07: Auth Failures | Yes | 1 (resolved) |
| A08: Data Integrity Failures | Yes (the files of the run, R-6) | 0 |
| A09: Logging & Monitoring | Yes (the token is not in the log) | 1 (resolved) |
| A10: SSRF | No (earlier look) | 0 |

[VERDICT] gate=security | result=CONDITIONAL_PASS | reviewer=security-engineer | artifact_ref=docs/artifacts/security-review-t1038-v3.md | target=9172abba657b63e46adf3fdb0b6042da85d2f8d8 | date=2027-01-02
