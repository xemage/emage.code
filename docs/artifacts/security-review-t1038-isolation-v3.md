# Artifact: security-review-t1038-isolation-v3

> Immutable once produced; a revision is `security-review-t1038-isolation-v4.md`.

# Security review of T1036: the isolation of the GitLab server, third look

- **Date:** 2027-01-02
- **Reviewer:** security-engineer (read-only)
- **Reviewed:**
  - commit `1092918303fc1acc4a3598d0d15d3793a0cc1a70`: `docs/artifacts/gitlab-server-isolation-steps-v2.md`
  - commit `7072e51e91ce2982d21fdc84dd49794bda11a785` and part 1 of the run in a virtual machine (the short second look of the same day)
- **Based on:** `docs/plans/plan-243-gitlab-token.md` (T1036, T1038); `docs/artifacts/security-review-t1038-isolation-v2.md` (conditions K-1 to K-6)

## Answer

**CONDITIONAL_PASS** for commit `1092918303fc1acc4a3598d0d15d3793a0cc1a70`.

| Question | Answer |
|---|---|
| Is SEC-T1038-11 met in the text? | Yes |
| Are the other requests for version 2 in it? | Yes, all of them |
| Did part 1 show what it should show? | Yes. K-1 is met |
| May the part with a real token start? | Yes, with a throwaway token and in the order of the steps |

There is no new finding. The verdict has conditions because the part with a real token is not done.

## Version 2 of the steps

| Request | Where it stands | Met |
|---|---|---|
| Swap off before the token is entered, with a check; a lasting way; hibernation (SEC-T1038-11) | Step 3, and "After a restart of the machine" | Yes |
| Remove the agent's access from every account with sudo rights, not only from root | "For the run in the throwaway machine", part 2 | Yes |
| The warning "Conflicting scopes" of Claude Code: the local entry is right and stays | Step 4, with the version and the date | Yes |
| Say openly that commands in comments can merge; keep tried and read apart | Step 4 with a table; "What this does not solve"; "What you need" names the low role | Yes |
| Move the results of part 1 to "What is tried"; say what is still open | "Part 1", "Not run yet" | Yes |
| No private addresses, host or account names | I found none | Yes |

The table of part 1 agrees with the outputs that I read. It also says what was weaker than it looks: the entry in `.mcp.json` was a stand-in, and no assistant called a tool.

**The commands in comments.** The text calls two of them tried. I have not seen the record of these tries: SEC-T1037-05 in `docs/artifacts/security-review-t1037-v1.md`. The record belongs in the plan before merge request B.

### SEC-T1038-11: swap is on, and the steps gave no command

- **Severity:** SECURITY:LOW
- **Category:** OWASP A02
- **Location:** `docs/artifacts/gitlab-server-isolation-steps-v2.md:121-130`, `:284`
- **State: resolved in the text.** Step 3 now has `swapoff -a` and `swapon --show` before `set-token`, and says what to do if the first one fails. It warns that a restart turns swap on again. It names the two lasting ways, and hibernation. The commands themselves were not run yet, and the steps say so. R-1 covers that.

## The short second look at `7072e51e`

### The changes

- **SEC-T1038-10 is resolved.** The login of a proxy is no longer in an argument of a process. `setup.sh` writes it to a file that only root can read, in a temporary folder that only root can open. A test uses a login with special characters.
- **The check of the token's form** now asks for printable characters and, separately, for at most 4096 of them. That means the same as before. The old form would have refused every token on a system with another C library, which is the safe side. There is no test for exactly 4096 and 4097 characters.
- **`7072e51e` changes only tests.** By the orchestrator's statement, `scripts/gitlab-isolation` is the same as at `aaafdc1e`, the commit of the run.
- **Broken copies.** By the orchestrator's report, 46 copies of the scripts with one fault each were tried. The tests noticed 45, and a new test covers the last one. Two more copies were not run: one without the guard for foreign processes, and `setup.sh` without the check for root. From reading, an existing test would notice each.

### Part 1 of the run, with a made-up token

Debian 13, x64, sudo 1.9.16p2, commit `aaafdc1e`. I read the outputs.

| What | Result |
|---|---|
| The check | 39 lines: 38 `PASS`, 1 `FAIL`. The one failure is the line about the fixed host. GitLab answered 401, as expected for a made-up token |
| The token for the assistant's user | Refused as a file, in the environment, in memory, in open files and through `ptrace`, with two real users |
| The sudo rule | Exactly one. An argument, another program, root, a variable and `-E` are refused |
| The signal from root | No debugger opened; the server kept running |
| The server | Runs as its own user, without special rights |
| The token in the log | 0 times |
| A second setup, the undo with two running servers, a new setup | As described |
| After a restart | The token is gone, exit code 78; the check gives the same result after the token is entered again |
| Claude Code 2.1.358 | Connected; the local entry won |

**So K-1 is met.** The wall between the two users held on a real system. What is missing is a real token.

## Conditions of version 2 of this review

| Condition | State |
|---|---|
| K-1: part 1 with a made-up token | met |
| K-2: the user follows the order: remove access, restart, look, then the token | open, now R-1 |
| K-3: the points before the run | met |
| K-4: the merged files are the files of the run | open, now R-6 |
| K-5: the result is in version 2 of the steps, and security-engineer reads it | the text is read; the result is open, now R-5 and R-7 |
| K-6: the full suite and the pipeline are green on the exact commit | open |

## What the result with the real token must show

- **R-1, the order.** The agent had no access to root or to an account with sudo rights. Then came a restart, and `who` showed only the user. Then swap was off and `swapon --show` gave no output. Only then the token was entered. The user says so in one line.
- **R-2, the check with the scratch project.** Exit code 0, `0 failed`, only `PASS`: 41 lines if sudo refuses `-E`, as on this machine, else 43. Record whether GitLab answered the line about the fixed host with 404 or with 403. Another answer does not count as passed.
- **R-3, the token in the log.** "both are there", then `0`.
- **R-4, real calls.** One read call and one create call work, and the issue is in the scratch project. In part 4, the assistant makes one read call as the user without rights.
- **R-5, the text.** The marked place holds exactly what was run. "Status", "Not run yet" and the box in the guide agree with it. No token, private address, host, account or project name is in it.
- **R-6, the files.** The merged `scripts/gitlab-isolation` is the same as at the commit of the run. If a file must change because of the result, the part it touches is run and reviewed again.
- **R-7, the end.** The user has revoked the token and deleted the machine, and security-engineer has read the filled places.

If one of R-2 to R-4 fails, merge request B does not present the isolation as tested, and the result comes back to this review first.

## Recommendations

1. Part 2 names the group `sudo`, the group `admin` and `/etc/sudoers.d`. Add `/etc/sudoers` itself and the groups `docker` and `lxd`, which step "What you need" already names.
2. Add to step 3: if a token was entered while unencrypted swap was on, revoke it. `swapoff` does not erase what is already on the disk.
3. Merge the steps and the guide together. The link in step 4 goes to a section that only exists in the new guide.
4. Use one throwaway token with exactly the guide's first table for this run and for the permission check. It answers both open points.
5. Add a test for a token of 4096 and of 4097 characters.

## What I did not check

- I ran nothing. Results of tests, of the broken copies and of the run come from the orchestrator; I read the outputs of part 1.
- I did not compare `scripts/gitlab-isolation` of the two commits myself.
- I read the steps in the worktree that was named to me. I did not verify the commit id.
- `sudo-rs`, arm64, Ubuntu, a GitLab server of your own and a proxy are not tried. The steps say so.

## Gate Verdict: Security

- **Gate:** security
- **Executor:** security-engineer
- **Date:** 2027-01-02
- **Target:** `1092918303fc1acc4a3598d0d15d3793a0cc1a70`

### Verdict: CONDITIONAL_PASS

### Findings

| Id | Severity | State |
|---|---|---|
| SEC-T1038-10 | SECURITY:LOW | resolved |
| SEC-T1038-11 | SECURITY:LOW | resolved in the text |

### Conditions

- [ ] R-1 to R-4: the run with a throwaway token gives these results. Owner: the user; the orchestrator records them. Deadline: before merge request B.
- [ ] R-5: the marked places are filled with exactly what was run. Owner: devops-engineer. Deadline: before merge request B.
- [ ] R-6: the merged files are the files of the run. Owner: orchestrator. Deadline: before merge request B.
- [ ] R-7: the token is revoked and the machine deleted (owner: the user); the filled places are read (owner: security-engineer). Deadline: before merge request B.
- [ ] K-6: the full suite and the pipeline are green on the exact commit. Owner: orchestrator. Deadline: before merge request B.

### Summary

The text is ready for the run with a real token. Part 1 showed that the assistant's user cannot read the token and can start only this one server. The steps say openly that this does not prevent a merge.

## VERDICT: CONDITIONAL_PASS

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 2 | 2 | 0 |

### Justification

There is no open finding, no breach of an Immutable Security Constraint, and no required control is removed or weakened. It is not a PASS, because the part with a real token is still to come and the steps will change there.

### Conditions

- R-1 to R-4: owner=@user, remediation=the run with a throwaway token, deadline=before merge request B
- R-5: owner=@devops-engineer, remediation=fill the marked places, deadline=before merge request B
- R-6, K-6: owner=@orchestrator, remediation=compare the files, suite and pipeline, deadline=before merge request B
- R-7: owner=@user and @security-engineer, remediation=revoke and delete; read the result, deadline=before merge request B

### Blockers

None.

### OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 0 |
| A02: Cryptographic Failures | Yes | 1 (resolved) |
| A03: Injection | Yes | 0 |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 0 |
| A06: Vulnerable Components | Yes (pins unchanged) | 0 |
| A07: Auth Failures | Yes | 1 (resolved) |
| A08: Data Integrity Failures | Yes | 0 |
| A09: Logging & Monitoring | Yes | 0 |
| A10: SSRF | Yes (redirects, earlier look) | 0 |

[VERDICT] gate=security | result=CONDITIONAL_PASS | reviewer=security-engineer | artifact_ref=docs/artifacts/security-review-t1038-isolation-v3.md | target=1092918303fc1acc4a3598d0d15d3793a0cc1a70 | date=2027-01-02
