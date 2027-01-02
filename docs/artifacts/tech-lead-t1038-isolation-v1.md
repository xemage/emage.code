# Artifact: tech-lead-t1038-isolation-v1.md

> Immutable once produced. A revision is a new version.

**Task:** T1038, second part (code review of T1036)
**Reviewer:** tech-lead, read-only
**Date:** 2027-01-01
**Reviewed:** branch `agent/devops-engineer/T1036`, commit `b547d676b716d98df9ed9281b5011d87f64eecc0`, against `develop` at `9d95535d`
**Based on:** `gitlab-server-isolation-steps-v1.md`; `docs/plans/plan-243-gitlab-token.md` and `docs/tasks/task-T1036.md`, both on the plan's branch

## Code Review: the GitLab server as its own user, before the first run as root

### Status: CONDITIONAL_PASS

### Summary

I found nothing in `setup.sh` that would stop it on a fresh Debian 13 or Ubuntu 24.04 once the needed programs are there. It writes the rule last, so a setup that stops half way gives the assistant nothing. The rule and the start file are what the text says.

Three points should be fixed. The steps stop at their first command on a plain Debian 13. Two lines of `check.py` can say `PASS` although the thing was not tried. The tests cover almost nothing of what runs as root.

The run in the throwaway machine is useful after TL-T1038-05 and TL-T1038-06 and after the points of the security review. That review is not repeated here; § The fixes of the security review has my remarks on it.

### Issues Found

#### Critical (must fix)

- None.

#### Important (should fix)

**TL-T1038-05, medium. `check.py` says `PASS` for two things that it did not try.**

- **The debugger (`check.py:287-298`).** The check sends SIGUSR1 to the `sudo` process. That process belongs to root, so the system normally refuses the signal. The error is swallowed, and the line says `PASS  no debugger listens after SIGUSR1`. Tried with a stand-in server that opens a debugger on SIGUSR1 and a start file without `--disable-sigusr1`:

  | Case | Line |
  |---|---|
  | the signal arrives | `FAIL` (right) |
  | the system refuses the signal, as with a real sudo | `PASS` |
  | there is no token and no server runs | `PASS` |

  So on a real machine this line can hardly fail. Say what was tried, for example "the signal is refused", and fail when the server did not start. Whether `--disable-sigusr1` works must be tried by root with `kill -USR1` on the server, while no real token is there. I tried the real server with the flag as my own process: it keeps running and opens no debugger.

- **An argument (`check.py:252`, `261-262`).** The line says `sudo refuses an argument`. If the rule had no `""`, sudo would pass the argument on. Then `start` itself ends with code 64 and prints nothing on its output, and the line still says `PASS`. Tried with such a stand-in for sudo. Another line, "exactly one command", does find this rule, so the whole result stays right. Count a refusal only when it comes from sudo: exit code 1, and no text that starts with `gitlab-mcp:`.

- **The same pattern, less important:** `sudo -E` counts as refused when the server does not start for any other reason (line 363). "This user can change no file" passes when `/opt/gitlab-mcp` does not exist. Without a token, the two lines about variables pass with exit code 78, whatever sudo does.

The result as a whole cannot be `0 failed` when no server answers: several other lines fail then. But version 2 of the steps will quote single lines as proof.

**TL-T1038-06, medium. The steps do not work as written on a plain Debian 13.**

- Step 1 needs `git`, which § What you need does not name. In Debian 13 `git`, `curl`, `sudo` and `python3` all have the priority "optional", so a small installation may have none of them. Add one line before step 1: `apt-get update && apt-get install -y git curl sudo python3 ca-certificates procps`.
- `setup.sh` does not look for `python3`. Without it the setup ends with "done", and the check cannot run. Add it to the list in `preflight`.
- Step 1 checks out a commit from GitLab. At the time of this review I found this commit on no remote branch. It must be pushed before the trial, and the steps for the trial should name the exact commit.
- The steps do not say how `assistant` logs in. `adduser --disabled-password` makes a user without a password and without an SSH key.

**TL-T1038-07, medium. The tests do not cover what runs as root.**

I made 27 small changes in a copy, one at a time. The tests noticed 7 and missed 20:

| File | Missed changes |
|---|---|
| `setup.sh`, 8 | everybody may write below `/opt/gitlab-mcp`; `lock_down` is not called; `set-token` may be read by everybody; the rule file gets mode 0666; the rule is installed first; a refused rule is not removed; `--ignore-scripts` is gone; a wrong hash for Node.js |
| `set-token.in`, 5 | the token file has mode 0444; the folder has mode 0755; no test for memory; no test for root; the token is printed |
| `check.py`, 7 | the results of debugger, `ptrace`, core dump, group and "404" do not count; `and` becomes `or` in the rule check; the log is empty |

- **In CI it is less.** CI runs as root, and three tests are skipped there. Among them is the only test that runs the whole check and expects it to fail. Three of the seven noticed changes are noticed only by skipped tests.
- **The test for a wrong hash passes in CI for another reason.** BusyBox `sha256sum` does not know `--check` and stops with an error. No test unpacks an archive with the right hash. `setup.sh` itself is not affected: it runs on Debian or Ubuntu.

Most of this can be tested without root, as the tests already do for other functions: replace `chown`, `install`, `useradd` and `visudo` by stand-ins and run `main` and `set-token` on temporary folders. My trial in § A setup that stops half way did this for `main`. The most useful tests are the modes, the order "rule last", and that the token is never printed. `import getpass` in the test file is not used.

#### Suggestion (nice to have)

**TL-T1038-08, low. Undo.**

- Not named: `/root/emage.code`, the log file in the home of `assistant`, and the user `assistant` itself.
- `userdel` refuses while a process of the user still runs. The real server ended 0.03 seconds after the signal, so this is unlikely. Still, one sentence helps: "If `userdel` says that the user is in use, repeat `pkill` and `userdel`."
- In the plan for the trial, the undo comes after a restart. Then no server runs, and the difficult case is not tried. Try the undo once with a running server.
- `userdel` and `visudo` are in `/usr/sbin`. After `su` without `-` Debian may not find them. Say "in a login shell of root (`su -`)".

**TL-T1038-09, low. Messages when the setup stops.** After a TERM signal there is no hint to the undo: the exit status that `finish` reads is 0 then. A second run says "exists; nothing was changed" and does not name the undo.

**TL-T1038-10, low. Evidence of the check.**

- The steps do not say how many lines to expect. From the code: 39 when sudo refuses `-E`, 41 when it accepts it, and 2 more with a scratch project. With the number, a missing line is noticed.
- The check starts four servers, but `--log` holds only the output of the first one. The two runs with a hostile environment are the more interesting ones. Log all of them.
- `grep -c` also prints `0` for an empty log. Add `test -s` for the log and for the token file.

**TL-T1038-11, low. A proxy.** `curl` uses the proxy variables of root, `npm` gets an empty environment and does not. Behind a proxy the setup loads Node.js and then stops. The steps name the proxy only for the server.

### From start to end

| Step | Judgement |
|---|---|
| Programs | `setup.sh` needs only common ones and names a missing one, except `python3`. Node.js needs `libstdc++`, which the package manager of both systems needs too; it does not need `libatomic` |
| Paths | `setup.sh` and `set-token` set their own `PATH`. `/run` is in memory on both systems |
| Pins | both hashes of Node.js are those of `SHASUMS256.txt`; the x64 archive has its hash |
| Order | right: programs, rights, user, rule. Root enters the token after that |
| Python 3.12 and 3.13 | the refusals are recognised by both, although `Path.is_symlink` handles a refusal differently. Only 3.12 was run |
| A terminal with `use_pty` | sudo then adds one more process between the check and the server. The check looks at all ancestors, so it should find the server. Only the trial can show it |
| `sudo-rs` | not judged; the steps say that it is not tried |

### A setup that stops half way

Tried with the real `main` in a temporary folder, with stand-ins for the programs that need root:

| It stops at | What is left | Rule installed | Hint to the undo |
|---|---|---|---|
| download | the folder | no | yes |
| TERM or HUP signal during the download | the folder | no | no |
| `npm ci` | the folder, Node.js | no | yes |
| `useradd` | the folder with all files | no | yes |
| last `visudo -c` | the folder, the user | removed again | yes |

The download folder was removed each time. I tried a second run after the first case: it was refused and changed nothing. The undo covers each of these states, by reading.

### The rule and the start file

- The rule is the one of the steps, and `visudo` accepts it.
- The start file gives the server exactly the ten variables of the text. The tests check this well.
- With the pinned archive, `npm ci` and the made start file, the real server answers in about one second and offers 44 tools. It stops 0.06 seconds after its input closes. I used a made-up token and a host name that does not exist, so nothing went to GitLab.

### The fixes of the security review

I agree with all six. Remarks:

- **(05)** In the trial, root access is gone when the token is entered. The user then needs the console of the machine, or a root login that no agent knows. The steps should say which.
- **(07)** Do not rely on the exit code of `sudo -l` alone. Accept only the sentence "is not allowed to run sudo", read from a variable. Everything else, also an empty answer, should stop the setup. I could not try this without root.
- **(08)** The check must still run as the assistant's user, not as root. Say so, with the full command, because "started by the administrator" can be misread.
- **(09)** Then the line "the server writes no core dump" says too much. Name what is tested: the limit is 0.

### Tried, only read, not run

**Tried,** on a copy:

- the 26 tests: all pass with the normal tools;
- the same with the BusyBox folder: 2 fail, because that folder has no `getent` and no `install`. The base image of CI, Alpine 3.24.4, has both. With both added, all 26 pass;
- the same with a user id that says "root": 23 pass, 3 are skipped. This is not a run as real root;
- the 27 changes, the real server, and the setup that stops half way.

**Only read:** the undo, `set-token`, `check_process`, and the entry for the assistants.

**Not run:** anything as root, a real sudo, `check.py` against a real setup, a second user, a real token, arm64, the full test suite, and a CI pipeline.

### Positive Notes

- Nothing of the caller reaches the server, and no value is written into a file before it is checked.
- The check touches only the server that it started, and a test proves it.
- The steps say openly what is not run and what the isolation does not solve.

### Security checklist (OWASP)

- **A01 (access):** one rule, one file, no argument. Right by reading; the trial must show it.
- **A03 (injection):** both values of the command line are checked before they are written.
- **A05 (configuration):** modes and owners are right in the code, but no test protects them (TL-T1038-07).
- **A08 (integrity):** Node.js and each package have a pinned hash, and no install script runs.
- **A09 (logging):** the log of the check is incomplete (TL-T1038-10).
- The other categories do not apply. The security engineer grades security points.

## Gate Verdict

**Gate:** implementation
**Verdict:** CONDITIONAL_PASS
**Reason:** The setup, the rule and the start file are right by reading and in partial trials. Three medium findings are open: lines of the check that pass without a trial, steps that miss programs, and tests that do not cover the part that runs as root.

## VERDICT: CONDITIONAL_PASS

### Reviewed Artifacts

- Implementation: `b547d676b716d98df9ed9281b5011d87f64eecc0`
- Against requirements: `plan-243-gitlab-token.md` (option 1), `task-T1036.md`
- Against architecture: `gitlab-token-handling-design-v1.md`, as named by the steps

### Decision IDs Referenced

- ADR-018 (review depth; this change is security-relevant), ADR-015 (the findings that this plan serves)

### Conditions

- [ ] TL-T1038-05: owner devops-engineer; before the run in the throwaway machine
- [ ] TL-T1038-06: owner devops-engineer; before the run in the throwaway machine
- [ ] TL-T1038-07: owner devops-engineer; before the merge

### Low findings to record (no condition of this merge)

- [ ] TL-T1038-08 to TL-T1038-11: owner devops-engineer; best with the same change, otherwise as rows in `docs/tracked-debt.md`

### Blocking Issues

- None from the code review. The findings of the security review have their own verdict.

### Merge Authorization

- Merge permitted: Yes, with conditions tracked. The verdict of the security engineer, the full suite on the exact commit and a green pipeline are also needed.
- Reviewed by: Tech Lead
- Review mode: read-only (no modifications made to source)

[VERDICT] gate=code-review | result=CONDITIONAL_PASS | reviewer=tech-lead | artifact_ref=tech-lead-t1038-isolation-v1.md | date=2027-01-01
