# Artifact: security-review-t1038-isolation-v2

> Immutable once produced; a revision is `security-review-t1038-isolation-v3.md`.

# Security review of T1036: the GitLab server as its own user, second look before the first run

- **Date:** 2027-01-01
- **Reviewer:** security-engineer (read-only)
- **Reviewed:** commit `fd285a2160377a622c7fba902b8e41070476dfb8`: `docs/artifacts/gitlab-server-isolation-steps-v1.md`; in `scripts/gitlab-isolation/`: `setup.sh`, `start.in`, `set-token.in`, `check.py`, `tools.txt`; `tests/functional/test_gitlab_isolation.py`
- **Based on:** `security-review-t1038-isolation-v1.md` (commit `b547d676`); `docs/plans/plan-243-gitlab-token.md` (T1036, T1038)

## Answer

**CONDITIONAL_PASS** for commit `fd285a2160377a622c7fba902b8e41070476dfb8`.

**The run in the throwaway virtual machine may start with this commit**, in the order that the steps now give.

| Finding | Grade | State |
|---|---|---|
| SEC-T1038-04: the token is typed in a terminal that the assistant's user may control | SECURITY:MEDIUM | Resolved |
| SEC-T1038-05: in the trial, an earlier root session can outlive the removal of access | SECURITY:LOW | Resolved |
| SEC-T1038-06: the check of the sources does not look at the folders above | SECURITY:LOW | Resolved |
| SEC-T1038-07: the search for another sudo rule can miss one | SECURITY:LOW | Resolved |
| SEC-T1038-08: `check.py` trusts the environment of the user that it tests | SECURITY:LOW | Resolved |
| SEC-T1038-09: `ulimit -c 0` does not stop every core dump | SECURITY:LOW | Resolved |
| SEC-T1038-10: a proxy login is visible in the process list for a moment | SECURITY:LOW | New, open; does not hold up the run |

"Resolved" means: the text and the code are right, as far as reading shows. The run must still show that the isolation holds.

## The findings of version 1

**SEC-T1038-04.** The steps now ask for a login of its own for the administrator. They forbid `su` and `sudo` in a terminal, editor or tmux session of the assistant's user, and they say why. The point also stands under "What this does not solve".

**SEC-T1038-05.** The new order is right:

1. The agent does all work that needs root, with a made-up token.
2. The user removes the agent's root access, restarts the machine, logs in with a key that the agent does not know, and looks for sessions and keys that are left.
3. Only then the user enters the real throwaway token and starts the check.

The steps also say what this does not prove: whoever was root before could have left something behind.

**SEC-T1038-06.** `only_root_can_change` checks owner and mode of each file and of every folder above it, and of `/opt`. It follows no link in the path of the sources, refuses a source that is a link, and stops if a path cannot be checked. A folder such as `/tmp`, in which everybody can write, is refused too. No process of the assistant's user is started any more. The tests try each folder above.

One limit stays and cannot be removed: a script can check its own folder only after it has started. So the advice to use `/root` stays necessary.

**SEC-T1038-07.** The script reads the whole answer of sudo first. It goes on only if the answer is exactly one sentence: this user is not allowed to run sudo on this host. Anything else stops it: an empty answer, an error, another user's name, or a second sentence. If a later version of sudo changes the sentence, the setup stops, which is the safe side.

The orchestrator repeated the fault with a list of more than 64 KB. The old code accepted the user 5 times out of 5. According to devops-engineer, the new code found the rule 5 times out of 5. A test keeps this.

**SEC-T1038-08.** The administrator starts the check, with a clean environment, `/usr/bin/python3 -I` and `/usr/bin/sudo`. The steps say that a result reported by the assistant is a hint, not a proof. The check also got stricter:

- "Refused" counts only when sudo itself refuses.
- A line passes only when the thing was really tried.
- The signal goes to the server and not to sudo.
- The steps name the number of lines to expect, so a missing check is noticed.

**SEC-T1038-09.** The steps now say that the limit does not bind a program to which the kernel passes dumps. `set-token` gives a note when such a program is not one of the two whose code was read.

**Remarks of version 1.** The security updates, `log_input` and the group `staff` are all in the steps or the code.

## What was open in version 1

| Point | Result |
|---|---|
| Known faults in the packages | `npm audit --omit=dev` on the lockfile found 0 on 2027-01-01 (run by the orchestrator) |
| Redirect to a second address on the same computer | Refused by the real server 3.1.2; nothing arrived there (run by devops-engineer with a made-up token) |
| Redirect to an address declared in `GITLAB_ALLOWED_HOSTS` | The server follows with the token. Our `start` does not set this variable, and the caller cannot |
| Redirect to a foreign public host | Followed without the token. Tried only in the server's own redirect function, with stand-ins |
| Open files with `sudo-rs` | Read in its source by devops-engineer; not tried |

The redirects need no finding. GitLab itself would have to send one, and the token does not go along.

## The other new parts

- **Traps in `setup.sh`.** When the setup is stopped by a signal, it removes its temporary folder and names the undo. The sudo rule comes last, after the files belong to root. So a setup that stops earlier leaves no rule. If it is stopped after the rule is written, the rule points to a complete installation.
- **Note about core dumps in `set-token`.** It is only a note and does not stop. That is right, because the administrator decides.
- **The signal from root in the trial.** It tries the second wall against the debugger of Node.js. The steps allow it only before a real token is there. That is right.

## New finding

### SEC-T1038-10: a proxy login is visible in the process list for a moment

- **Severity:** SECURITY:LOW
- **Category:** OWASP A02
- **Location:** `scripts/gitlab-isolation/setup.sh:128-134`

**What is wrong.** `install_server` gives the proxy variables to npm as arguments of `env -i`. Until `env` starts npm, they are part of its command line. Every local user can read command lines, unless the system hides them.

**Concrete case.** Root has `https_proxy=http://name:password@proxy.example`. A program of the assistant's user reads the process list again and again while the setup runs, and sees the login.

**What can happen.** Somebody gets the login of the proxy. The GitLab token is not concerned: it is not there yet, and it is never an argument.

**Why this grade.** It needs a proxy address that contains a login, and the right moment. The throwaway machine as described has no proxy.

**Fix.** Pass the values through a file in the temporary folder, which only root can open and which is removed at the end:

```bash
# Before
env -i PATH="..." HOME="$1" "${proxy[@]}" "$BASE/node/bin/npm" ci ...

# After
for name in https_proxy HTTPS_PROXY http_proxy HTTP_PROXY no_proxy NO_PROXY; do
  [ -z "${!name:-}" ] || printf 'export %s=%q\n' "$name" "${!name}"
done > "$1/proxy"
(cd "$BASE/server" && env -i PATH="$BASE/node/bin:/usr/bin:/bin" HOME="$1" \
  /bin/bash -c '. "$HOME/proxy"; exec "$@"' npm "$BASE/node/bin/npm" ci ...)
```

Keep the test that the proxy arrives and other variables do not. Add one that the value is not in the arguments of `env`. This code is a proposal and has not been run.

**If it is not fixed before the merge,** it gets this row in `docs/tracked-debt.md`:

| Id | What | Owner | Due |
|---|---|---|---|
| SEC-T1038-10 | SECURITY:LOW. `scripts/gitlab-isolation/setup.sh` passes the proxy variables to npm as arguments of `env`; a login in the proxy address is visible in the process list for a moment. Pass them through a file in the temporary folder | devops-engineer | 2027-01-26 |

## What I did not check

- I ran nothing. The results of trials above are those of the orchestrator and of devops-engineer.
- Only the run can show the refusals with two real users, the real sudo and a restart.
- Not read: the code of the 151 dependencies, and the source of `sudo-rs`.
- The commit message.

## Gate Verdict: Security

- **Gate:** security
- **Executor:** security-engineer
- **Date:** 2027-01-01
- **Target:** `fd285a2160377a622c7fba902b8e41070476dfb8`

### Verdict: CONDITIONAL_PASS

### Findings

| Id | Severity | State |
|---|---|---|
| SEC-T1038-04 | SECURITY:MEDIUM | resolved |
| SEC-T1038-05 | SECURITY:LOW | resolved |
| SEC-T1038-06 | SECURITY:LOW | resolved |
| SEC-T1038-07 | SECURITY:LOW | resolved |
| SEC-T1038-08 | SECURITY:LOW | resolved |
| SEC-T1038-09 | SECURITY:LOW | resolved |
| SEC-T1038-10 | SECURITY:LOW | open |

### Conditions

- [ ] K-1: part 1 of the trial, with the made-up token, shows `PASS` in every line except those about the fixed host. If another line fails, no real token is entered. Owner: orchestrator. Deadline: before the user enters the token.
- [ ] K-2: the user follows the order of the steps: remove the access, restart, look, then enter the token. Owner: the user. Deadline: during the run.
- [ ] K-3: SEC-T1038-10 is fixed, or has its row in `docs/tracked-debt.md`. Owner: devops-engineer (fix) or orchestrator (row). Deadline: before these files are merged.
- [ ] K-4: the files that are merged are the files that were run. After a later change, the affected part is run again. Owner: orchestrator. Deadline: before the merge.
- [ ] K-5: the result of the run is in version 2 of the steps, and security-engineer reads it. Owner: devops-engineer. Deadline: before merge request B.
- [ ] K-6: the full suite and the pipeline are green on the exact commit. Owner: orchestrator. Deadline: before the merge.

### Summary

The steps and the scripts are ready to be tried. The one open finding is LOW and does not touch the GitLab token. This verdict allows the run. It does not say that the isolation is proven, and it closes neither SEC-T660-01 nor SEC-T665-01.

## VERDICT: CONDITIONAL_PASS

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 1 | 1 | 0 |
| LOW | 6 | 5 | 1 |

### Justification

No CRITICAL, HIGH or MEDIUM finding is open. There is no breach of an Immutable Security Constraint, and no required control is removed or weakened. It is not a PASS, because SEC-T1038-10 is neither fixed nor tracked yet, and because the run has still to show that the isolation holds.

### Conditions

- SEC-T1038-10: owner=@devops-engineer, remediation=pass the proxy variables through a file, or a debt row, deadline=before the merge; with a debt row, the fix by 2027-01-26

### Blockers

None.

### OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 2 (resolved) |
| A02: Cryptographic Failures | Yes | 2 (1 resolved) |
| A03: Injection | Yes | 0 |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 0 |
| A06: Vulnerable Components | Yes (pins, hashes, advisory scan by the orchestrator) | 0 |
| A07: Auth Failures | Yes | 1 (resolved) |
| A08: Data Integrity Failures | Yes | 2 (resolved) |
| A09: Logging & Monitoring | Yes | 0 |
| A10: SSRF | Yes (fixed host; redirects tried by devops-engineer) | 0 |

[VERDICT] gate=security | result=CONDITIONAL_PASS | reviewer=security-engineer | artifact_ref=docs/artifacts/security-review-t1038-isolation-v2.md | target=fd285a2160377a622c7fba902b8e41070476dfb8 | date=2027-01-01
