# Artifact: tech-lead-t1038-isolation-v3.md

> Immutable once produced. A revision is a new version.

**Task:** T1038, part B (third look at T1036)
**Reviewer:** tech-lead, read-only
**Date:** 2027-01-02
**Reviewed:** branch `agent/devops-engineer/T1036`, commit `1092918303fc1acc4a3598d0d15d3793a0cc1a70`; the changes since `aaafdc1e`
**Based on:** tech-lead-t1038-isolation-v2.md; `gitlab-server-isolation-steps-v2.md`; `docs/plans/plan-243-gitlab-token.md`; `docs/tasks/task-T1036.md`; the raw output of part 1 of the run, which is not published

## Code Review: version 2 of the isolation steps

### Status: PASS

### Summary

Version 2 reports part 1 of the run correctly. I compared each row of its table with the raw output and found no wrong statement. One further run is in the raw output but not in version 2.

The new text about swap and about commands in comments is right and careful. The scripts are unchanged since the run. Four low findings are open. The place for the results with a real token is still empty; that is known and is not a finding.

### Version 2 against the raw output

| Row of version 2 | Raw output | Agrees |
|---|---|---|
| Debian 13, x64, sudo 1.9.16p2, commit `aaafdc1e` | the same system, version and commit | yes |
| Steps 1 to 3 as root | 152 packages, "done"; folder 0750, token file 0440, `set-token` 0700, `start` 0755; the warning about swap | yes |
| The check: 39 lines, 38 `PASS`, one `FAIL` with 401 | the same; sudo refuses `-E` | yes |
| The same check after undo, new setup and restart | 38 passed, 1 failed, the same line | yes |
| The token in the log: 0 times, twice | "both are there" and 0, twice | yes |
| One by one | all twelve rows as in the table, and `[44]` | yes |
| The signal from root | no open port, the server still runs | yes |
| A second setup | refused, exit code 1 | yes |
| Undo while two servers run | two servers before, none after; no user, group, rule or folder; `visudo` accepts the rest | yes |
| After a restart | the folder of the token is gone; the message and 78 | yes |
| Step 4 with Claude Code 2.1.358 | `Scope: Local config`, `Connected`, and the warning about two entries | yes |
| `swapoff` not run | there is no such command in the output | yes |

The clock of the machine shows 2027-01-01 in the late evening, in UTC. Local time was already 2027-01-02. So the date in version 2 is right.

I found no address, host name or account name of the run in the added files. The published security reviews are the same, byte for byte, as the withheld ones.

### Issues Found

#### Critical and important

- None.

#### Suggestion (nice to have)

**TL-T1038-14, low. One run is missing in version 2.** The raw output ends with a rehearsal of part 2 with a made-up token. The permission check stopped with 401. The isolation check ended with 38 `PASS` and 3 `FAIL`, which are 41 lines. That fits a run with a scratch project: both calls in it and the line about the fixed host must fail with a made-up token. But the raw output shows only the last lines, so two of the three failures cannot be seen. Name this run in version 2 with that limit, or say why it is left out.

**TL-T1038-15, low. The scripts still name version 1.** `setup.sh`, `start.in`, `check.py` and `package.json` point to version 1, and so does the installed `start`. Version 1 says "NOT RUN yet" and does not have the step that turns swap off. `setup.sh` also refers to "Undo in the steps". The commit message says this openly. Change the four references before the merge, because they are comments and one description, or with the next change of the scripts. If they change, say in version 2 that the run used the same scripts without this change.

**TL-T1038-16, low. Say clearly what the 43 tools can do with a command.** The table in step 4 starts with "Comment on a merge request: `/merge`". None of the 43 tools writes such a comment: `create_issue_note` is for issues only. What is left through the server is a comment on an issue and the description of an issue or a merge request. The first was tried directly with the token, the second not at all. One sentence makes the difference clear. The conclusion stays right: count on it that a merge is possible.

**TL-T1038-17, low. Plan and ledger.**

- T1037 is `pending` in `active-tasks.md` and in its task file, although it is written and in review.
- The plan names commit `083c7085` for the live check. It is not in the history of `develop`, because the branch was squashed. Both scripts are the same in `ba4a7e6a`, which is in `develop`. Name that one too. The same will happen to `aaafdc1e` in version 2 if this branch is squashed.
- The plan says what "does prevent a merge": the role, with protected branches and tags. This comes from GitLab's documentation and was not tried, as the guide says. Add the same words.

### The changed tests

- **The root check.** The test now runs the whole setup on temporary paths with stand-ins. Only the user id differs between a run that stops and one that goes through. By reading, a setup without the root check would fail it. The commit says that this was not tried with a broken copy.
- **The refused token file.** The new test covers the one broken copy that the earlier run missed. Right by reading.
- **The debugger signal.** The test now compares the whole path of the stand-in for sudo. Right.
- The test of the number of lines reads version 2.

All 50 tests pass with the normal tools and with the BusyBox folder.

### The new text of the steps

- **Swap:** the order is right, first `swapoff`, then the token. The text says that a restart turns swap on again and that other ways exist. It was not run, and version 2 says so.
- **The run with a real token:** the conditions are stricter and complete. They name other accounts with sudo rights and the user's own terminal.
- **The link to the guide** needs the section "What the token does not prevent" of T1037. Merge both branches together or shortly after each other. They merge without a conflict (tried without writing a branch).

### State of my earlier findings

TL-T1038-12 and TL-T1038-13 are fixed in `aaafdc1e`. `check.py` now asks the server again after the signal, and it accepts GitLab's 403 for a fine-grained token.

### Tried, only read, not run

**Tried:** the 50 tests twice; the comparison with the raw output; the comparison of the four published reviews; a merge of both branches in memory.

**Only read:** the texts, the plan and the ledger. I did not check the user's answers in the plan against the conversation.

**Not run:** `check.py` itself, broken copies, anything in the virtual machine, a real token, the full test suite, a CI pipeline.

### Security checklist (OWASP)

- **A01 (access):** part 1 shows that the assistant's user cannot read the token as a file, in the environment, in memory or through `/proc`.
- **A02 (secrets at rest):** swap is now handled in the steps, but not tried.
- **A08 (integrity):** the scripts did not change after the run.
- **A09 (logging):** the token is not in the log of the server.
- The other categories are as before. The security engineer grades security points.

## Gate Verdict

**Gate:** implementation
**Verdict:** PASS
**Reason:** Version 2 agrees with the raw output of part 1, and the changed tests are right. Four low findings are open.

## VERDICT: PASS

### Reviewed Artifacts

- Implementation: `1092918303fc1acc4a3598d0d15d3793a0cc1a70`
- Against requirements: `plan-243-gitlab-token.md` (option 1), `task-T1036.md`
- Against architecture: `gitlab-token-handling-design-v1.md`, as named by the steps

### Decision IDs Referenced

- ADR-018 (review depth; this change is security-relevant), ADR-015 (the findings that this plan serves)

### Low findings to record (no condition of this merge)

- [ ] TL-T1038-14 to TL-T1038-16: owner devops-engineer; with the results of parts 2 to 4, otherwise as rows in `docs/tracked-debt.md`
- [ ] TL-T1038-17: owner orchestrator; with the next edit of the plan and the ledger

### Blocking Issues

- None

### Merge Authorization

- Merge permitted: Yes, from the code review, for the text as it is. This verdict does not cover the results of parts 2 to 4. Whoever fills that place compares it with the raw output. The task's criterion of a real token is met only then.
- The verdict of the security engineer, the full suite on the exact commit and a green pipeline are also needed.
- Reviewed by: Tech Lead
- Review mode: read-only (no modifications made to source)

[VERDICT] gate=code-review | result=PASS | reviewer=tech-lead | artifact_ref=tech-lead-t1038-isolation-v3.md | date=2027-01-02
