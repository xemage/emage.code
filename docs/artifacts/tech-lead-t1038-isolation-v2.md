# Artifact: tech-lead-t1038-isolation-v2.md

> Immutable once produced. A revision is a new version.

**Task:** T1038, second part (second look at T1036)
**Reviewer:** tech-lead, read-only
**Date:** 2027-01-01
**Reviewed:** branch `agent/devops-engineer/T1036`, commit `fd285a2160377a622c7fba902b8e41070476dfb8`; the difference to `b547d676`
**Based on:** tech-lead-t1038-isolation-v1.md; `gitlab-server-isolation-steps-v1.md`; `docs/plans/plan-243-gitlab-token.md` and `docs/tasks/task-T1036.md`, both on the plan's branch

## Code Review: the fixes, before the first run as root

### Status: PASS

### Summary

**May the run in the throwaway machine start with this commit? Yes, from the code review.** The security engineer's verdict for this commit is also needed.

All findings of v1 are fixed, up to small remains. I found nothing that would stop the setup on a fresh Debian 13 or Ubuntu 24.04. If sudo answers in an unexpected way, the setup stops before its first change.

Two low findings are new. Neither needs to wait for the run, and neither stops it.

### State of the findings of v1

| Finding | State | Why |
|---|---|---|
| TL-T1038-05, lines that pass without a trial | fixed | The signal goes to the server itself. The line fails when no server runs or the port is in use. Only sudo's own refusal counts. The line about the token file fails without a server |
| TL-T1038-06, steps on a plain Debian 13 | fixed | The programs, the user and its SSH key have commands. `setup.sh` looks for `python3`. The commit is on GitLab, on the task's branch |
| TL-T1038-07, tests | fixed, one remains | See the next section |
| TL-T1038-08, undo | fixed | The steps name what is left and a user in use. The trial does the undo while a server runs |
| TL-T1038-09, messages | fixed | HUP, INT and TERM now end with their own code and name the undo. So does a second run. HUP and TERM have a test, INT has none |
| TL-T1038-10, evidence | fixed | 41 or 39 lines, a log with all four starts, and a test that both files have content |
| TL-T1038-11, proxy | fixed | `npm` gets the same proxy variables as `curl` and nothing else |

### Would the 20 missed changes be noticed now?

Judged by reading only. I did not make any broken copy this time.

| Part | Noticed now, by reading | Test |
|---|---|---|
| `setup.sh`, 8 changes | all 8 | the whole `main` from start to end, the order of events, the setup that stops, and both hashes a second time |
| `set-token.in`, 5 changes | all 5 | the modes, and the refusals without root and without memory. The output must not hold the token |
| `check.py`, 7 changes | 6 | `ptrace`, debugger, group, "404", refusal of sudo, and the log have a test that expects a failure |
| `check.py`, the core limit | **no** | see TL-T1038-12 |

I am sure of the 19, because each has an assertion on exactly the changed result. No test is skipped for root any more. So the three changes that only skipped tests noticed in v1 should now be noticed in CI too.

**Not sure:** one test gives up root's rights in a child process. That branch runs only as real root, so the first CI pipeline is its first trial. By reading it is right.

### The fixes of the security review

| Point | State | Remark |
|---|---|---|
| (04) a login of its own for the administrator | done | the steps say it before the first command and again at the token |
| (05) order of the trial | done | the user has a login that the agent does not know, and checks it before the token is entered |
| (06) folders above the sources | done | owner and mode up to `/`, links refused, also for `/opt`. Tried with the real `stat`: `/opt` is accepted; `/tmp` and a folder of a normal user are refused |
| (07) the answer of sudo | done | I read `display.c` of sudo 1.9.15p5 and 1.9.16p2, the versions of Ubuntu 24.04 and Debian 13. For a user without a rule it prints only this one sentence, without the "Defaults" lines. So the strict pattern fits. I did not read the source of `sudo-rs` |
| (08) start of the check | done | fixed paths, empty environment, `python3 -I`, and the full command as the assistant's user |
| (09) core files | done | the line names only the limit. `set-token` warns about an unknown dump program. I did not check again what `systemd-coredump` and `apport` do |

### New findings

**TL-T1038-12, low. Two remains in `check.py` and its tests.**

- No test expects the core limit line of `check_process` to fail. `core_limit_is_0` itself is tested well, but if its result were not used, nothing would notice it. One case with a server that has another limit is enough.
- If the server ends between `server_pid` and the signal (`check.py`, `check_debugger`), the signal finds no process. This is not a refusal, so the line says "the signal arrives" and `PASS`. It is very unlikely. Treat "no such process" as "not tried".

**TL-T1038-13, low. Three small points for the trial.**

- Stage 1 says "steps 1 and 2 again" after the undo. The undo leaves `/root/emage.code`, so `git clone` refuses. Only step 2 is needed.
- The lines about the fixed host expect the answer 404 for a project that does not exist. The trial uses a fine-grained token. It is not known whether GitLab then answers 404 or 403. A 403 is also an answer of the right host. The steps should say that it is no failure of the isolation, and version 2 should record the answer.
- A proxy address can hold a password. It is an argument of `env` for a moment, and other users can see arguments. This matters only behind such a proxy, not in the trial. It is a point for the security engineer, so it has no grade here.

Changes of the steps and the tests do not change what runs as root. A change of `check.py` does change what the trial tries. So either fix TL-T1038-12 before the run, or repeat the check after it.

### Tried, only read, not run

**Tried:**

- the 46 tests with the normal tools and with the BusyBox folder: all pass both times, in about 21 seconds;
- the real download of Node.js, the real `npm ci` without a proxy, and making `start` and `set-token`, with the unchanged functions in a temporary folder: worked, 152 packages;
- `only_root_can_change` with real folders;
- the option `--gecos` of `adduser` in Debian 13: its program still accepts it, although the manual calls it old.

**Only read:** `set-token`, the undo, the checks that need a second user, and the whole trial plan.

**Not run:** `check.py` itself, any broken copy, anything as root, a real sudo, a second user, a real token, arm64, the full test suite, and a CI pipeline.

### Security checklist (OWASP)

- **A01 (access):** one rule, one file, no argument. The setup now also refuses sources that others can change.
- **A05 (configuration):** modes and owners now have tests.
- **A08 (integrity):** the hashes are compared and tested, with a right and a wrong archive.
- **A09 (logging):** the log holds every start of the server.
- The other categories are as in v1. The security engineer grades security points.

## Gate Verdict

**Gate:** implementation
**Verdict:** PASS
**Reason:** All findings of v1 are fixed up to small remains. By reading, the tests now notice 19 of the 20 changes that they missed. Two low findings are open.

## VERDICT: PASS

### Reviewed Artifacts

- Implementation: `fd285a2160377a622c7fba902b8e41070476dfb8`
- Against requirements: `plan-243-gitlab-token.md` (option 1), `task-T1036.md`
- Against architecture: `gitlab-token-handling-design-v1.md`, as named by the steps

### Decision IDs Referenced

- ADR-018 (review depth; this change is security-relevant), ADR-015 (the findings that this plan serves)

### Low findings to record (no condition of this merge)

- [ ] TL-T1038-12 and TL-T1038-13: owner devops-engineer; before the run or with version 2 of the steps, otherwise as rows in `docs/tracked-debt.md`

### Blocking Issues

- None

### Merge Authorization

- Merge permitted: Yes, from the code review. The verdict of the security engineer, the full suite on the exact commit and a green pipeline are also needed.
- Run in the throwaway machine: may start from the code review, after the verdict of the security engineer.
- Reviewed by: Tech Lead
- Review mode: read-only (no modifications made to source)

[VERDICT] gate=code-review | result=PASS | reviewer=tech-lead | artifact_ref=tech-lead-t1038-isolation-v2.md | date=2027-01-01
