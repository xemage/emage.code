# Artifact: security-review-t1038-isolation-v1

> Immutable once produced; a revision is `security-review-t1038-isolation-v2.md`.

# Security review of T1036: the GitLab server as its own user, before the first run

- **Date:** 2027-01-01
- **Reviewer:** security-engineer (read-only)
- **Reviewed:** commit `b547d676b716d98df9ed9281b5011d87f64eecc0`: `docs/artifacts/gitlab-server-isolation-steps-v1.md`; in `scripts/gitlab-isolation/`: `setup.sh`, `start.in`, `set-token.in`, `check.py`, `tools.txt`, `package.json`, `package-lock.json`; `tests/functional/test_gitlab_isolation.py`
- **Based on:** `docs/plans/plan-243-gitlab-token.md` (T1036, T1038)

Finding numbers go on from `security-review-t1038-v2.md`.

## Answer

**CONDITIONAL_PASS** for commit `b547d676b716d98df9ed9281b5011d87f64eecc0`. The design is sound. `setup.sh` may run as root in the throwaway virtual machine once SEC-T1038-05 is fixed in the steps.

| Question | Answer, from reading |
|---|---|
| Can the assistant's user read the token? | I found no way by file, environment or `/proc`. One way remains while the token is entered: SEC-T1038-04 |
| Can it make the server run other code? | I found no way |
| Can it send the server to another host? | I found no way. One point about redirects is not checked, see below |
| Does the sudo rule open more than one command? | No |
| Where does the token stay? | In memory only, and it is gone after a restart. Swap and hibernation are named in the steps. Core dumps: SEC-T1038-09 |
| Is the install step safe as root? | Yes, if the sources are safe: SEC-T1038-06 |
| Does the text say what it does not solve? | Yes. SEC-T1038-04 is missing |

| Finding | Grade | Due |
|---|---|---|
| SEC-T1038-04: the token is typed in a terminal that the assistant's user may control | SECURITY:MEDIUM | before the merge |
| SEC-T1038-05: in the trial, an earlier root session can outlive the removal of access | SECURITY:LOW | before the run |
| SEC-T1038-06: the check of the sources does not look at the folders above | SECURITY:LOW | before the merge |
| SEC-T1038-07: the search for another sudo rule can miss one | SECURITY:LOW | before the merge |
| SEC-T1038-08: `check.py` trusts the environment of the user that it tests | SECURITY:LOW | before the merge |
| SEC-T1038-09: `ulimit -c 0` does not stop every core dump | SECURITY:LOW | before the merge |

It is best to fix all six before the run. Otherwise the run tests other files than the ones that are merged.

## What I checked and found good

**The sudo rule**

| Point | Result |
|---|---|
| Arguments | `""` allows none, and `start` refuses them a second time |
| Environment, `-E` | sudo resets it, and the rule has no `SETENV`. `start` then uses `env -i` and sets every variable itself |
| Program paths | `env`, Node.js and the server have fixed paths in folders that only root can change |
| Working directory | `start` goes to an empty folder of root |
| Open files | sudo closes all except input, output and errors. For `sudo-rs` this is not confirmed, and the steps say so |
| Terminal | sudo 1.9.14 and later gives the command a terminal of its own |
| Signals, `ptrace`, `/proc` | The server runs as another user. `--disable-sigusr1` keeps the debugger of Node.js closed |
| Race on the files | I found none. `start` belongs to root, and the token file is replaced in one step |

**The server over stdio** (code of version 3.1.2, read in parts)

- It offers the 43 tools and `help`. Without `discover_tools` the assistant cannot add more.
- It also has three fixed help texts and three prompts. They ask GitLab nothing and read no file.
- The values that the assistant passes as an id are encoded, and values with `.` or `..` as a part of the path are refused. So an id cannot lead to another address of the API.
- The token file is read once, at the start.
- None of the 43 tools is one of those that read or write a local file.

**The install step**

- The hashes of Node.js v24.24.0 for x64 and arm64 in `setup.sh` are those of nodejs.org.
- The integrity of `@zereight/mcp-gitlab` 3.1.2 in the lockfile is that of the npm registry.
- I read the whole lockfile. Each package comes from `registry.npmjs.org` and has a sha512, and none has an install script. A test checks this too.
- `npm ci --ignore-scripts` starts with a clean environment and an empty home.

**The token**

- It is no argument, is not shown, and is written by the shell itself.
- The file belongs to root, mode 0440, in a folder with mode 0750. `set-token` stops if `/run` is not in memory.

## Findings

### SEC-T1038-04: the token is typed in a terminal that the assistant's user may control

- **Severity:** SECURITY:MEDIUM
- **Category:** OWASP A07
- **Location:** `docs/artifacts/gitlab-server-isolation-steps-v1.md:92-98`

**What is wrong.** Step 3 says "as root, in a terminal". It does not say whose terminal.

**Concrete case.** An administrator works in the desktop or editor of the assistant's user, opens a terminal there, types `su -` and runs `set-token`. That terminal belongs to the assistant's user. A program of the same user can read what is typed.

**What can happen.** The assistant gets the token, and with `su` or `sudo` also the administrator's password. Then the isolation holds nothing back.

**Why this grade.** It defeats the purpose, and it is the most natural way to follow the step. It needs a program that already acts against the user, and it does not concern the virtual machine, where the user logs in as root directly.

**Fix.** Add to steps 1 to 3 and to "What this does not solve":

```text
Do steps 1 to 3 in a login of your own: another desktop session, a text console, or SSH from
another computer. Never use `su` or `sudo` in a terminal, editor or tmux session of the
assistant's user. Its programs can read what you type there, the token and your password included.
```

### SEC-T1038-05: in the trial, an earlier root session can outlive the removal of access

- **Severity:** SECURITY:LOW
- **Category:** OWASP A01
- **Location:** `docs/artifacts/gitlab-server-isolation-steps-v1.md:288-294`

**What is wrong.** An agent has root access first. Then the user "takes the root access away and enters the token". Removing a key does not end a session or a background process that already runs.

**What can happen.** A root process that is still running could read the throwaway token.

**Why this grade.** The token is limited to one private scratch project, lives for a day or two and is revoked at the end.

**Fix.** Before the run, change point 2:

```text
2. The user removes the root access (key and sudo rights), restarts the machine, checks with
   `who` and `ps -u root` that no session is left, and only then enters the token (step 3).
   Whoever was root before could have left something behind. So this token is only a throwaway
   one, and the run tests the steps, not the honesty of the machine.
```

### SEC-T1038-06: the check of the sources does not look at the folders above

- **Severity:** SECURITY:LOW
- **Category:** OWASP A08
- **Location:** `scripts/gitlab-isolation/setup.sh:65-76`

**What is wrong.** `check_sources` tests the folder of `setup.sh` and the files in it. It does not test the folders above.

**Concrete case.** Root clones the repository into the home folder of the assistant's user. The files belong to root, so the check passes. But the assistant's user can rename the clone and put another folder in its place while `setup.sh` runs.

**What can happen.** Root installs files of the assistant.

**Why this grade.** The steps say `/root`, which is safe. The check is the second line.

**Also:** `runuser` starts a short process of the assistant's user on the administrator's terminal. The fix makes it unnecessary.

**Fix.** Check owner and mode up to `/`, also for the folder that holds `/opt/gitlab-mcp`:

```bash
# Before
if runuser -u "$AGENT_USER" -- test -w "$HERE/$name"; then die "..."; fi

# After; HERE is made with `pwd -P`
only_root_can_change() {  # $1: a path; it and every folder above it
  local path=$1 owner mode
  while :; do
    read -r owner mode < <(stat -L -c '%u %a' "$path") || die "$path cannot be checked"
    [ "$owner" = 0 ] || die "$path does not belong to root; run setup.sh from a folder below /root"
    (( (8#$mode & 8#22) == 0 )) || die "others can change $path; run setup.sh from a folder below /root"
    [ "$path" != / ] || break
    path=$(dirname "$path")
  done
}
```

Add a test with a folder above that others can change.

### SEC-T1038-07: the search for another sudo rule can miss one

- **Severity:** SECURITY:LOW
- **Category:** OWASP A01
- **Location:** `scripts/gitlab-isolation/setup.sh:60-62`

**What is wrong.** Two things let the check pass by mistake:

1. `grep -q` stops at the first match. If `sudo` still writes, it ends with an error. With `pipefail` the whole pipe then counts as "not found". This can happen with a long list, or where the list is written line by line.
2. An error of `sudo -l -U` is hidden and counts as "no rule".

**What can happen.** An assistant's user with a wide sudo rule is accepted. It can become root and read the token.

**Why this grade.** `check.py` lists the rules again and fails. The group check finds the usual case before.

**Fix.** Read the whole answer first and stop if it is not understood:

```bash
# Before
if sudo -n -l -U "$AGENT_USER" 2>/dev/null | grep -q 'may run the following'; then die "..."; fi

# After
rules=$(sudo -n -l -U "$AGENT_USER" 2>&1) || true
case "$rules" in
  *'may run the following'*) die "the assistant's user already has a sudo rule; use a user without one" ;;
  *'is not allowed to run sudo'*) ;;
  *) die "sudo does not say whether the assistant's user has a rule; nothing was changed" ;;
esac
```

Add a test for a list of more than 64 KB and one for an answer that is not known.

### SEC-T1038-08: `check.py` trusts the environment of the user that it tests

- **Severity:** SECURITY:LOW
- **Category:** OWASP A08
- **Location:** `scripts/gitlab-isolation/check.py:61`; `docs/artifacts/gitlab-server-isolation-steps-v1.md:157-159`

**What is wrong.** The check lies in a folder of root, so that the assistant cannot change it. But it starts with `python3` and `sudo` from the `PATH` of the assistant's user, and Python also loads files from that user's home folder.

**What can happen.** A changed environment prints only `PASS` lines, and the administrator believes them.

**Why this grade.** The check opens nothing by itself. It is the proof that the administrator relies on.

**Fix.** Use `/usr/bin/sudo` in `check.py`, and let the administrator start the check:

```bash
# sudo -u assistant env -i HOME=/home/assistant PATH=/usr/bin:/bin \
    /usr/bin/python3 -I /opt/gitlab-mcp/check/check.py --log /home/assistant/gitlab-check.log
```

Add one sentence: a result that the assistant itself reports is a hint, not a proof.

### SEC-T1038-09: `ulimit -c 0` does not stop every core dump

- **Severity:** SECURITY:LOW
- **Category:** OWASP A02
- **Location:** `docs/artifacts/gitlab-server-isolation-steps-v1.md:149`, `:194`; `scripts/gitlab-isolation/start.in:15`

**What is wrong.** The steps say that the limit prevents a core dump. The manual page core(5) says that the limit is not enforced when the kernel passes the dump to a program. Then that program decides.

**What can happen.** After a crash, a program that ignores the limit writes the memory of the server, with the token, to disk.

**Why this grade.** The two usual programs are harmless here, by their code: `systemd-coredump` saves nothing at limit 0, and Ubuntu's `apport` ignores programs that belong to no package. Another crash collector may behave differently.

**Fix.** Correct the sentence in the steps, and add a note to `set-token.in`:

```bash
case "$(cat /proc/sys/kernel/core_pattern)" in
  '|'*systemd-coredump*|'|'*apport*) ;;
  '|'*) echo "set-token: note: this system gives core dumps to a program that may ignore the limit; they can hold the token." >&2 ;;
esac
```

## Remarks without a grade

- **Updates first.** The whole isolation rests on sudo and the kernel. The steps should say: install the security updates of the system before step 2.
- **sudo with a log of all input.** `log_input` is off by default. Where an administrator has turned it on, sudo may record the token typed into `set-token`. One sentence in step 3 is enough.
- **Groups.** On some Debian systems the group `staff` can write below `/usr/local`. Add it to `ROOT_LIKE_GROUPS` in both files.
- **No log of its own.** sudo logs each start, but not which tools are called. That is fine here; GitLab shows what was changed.

## Does the text say honestly what it does not solve?

Yes. It is marked as a draft that has not been run. It lists what was tried and what was not. It names other logins of the assistant's user, administrator rights, swap, the server itself and faults in the system. It says that the assistant can use all 43 tools, and that the list of tools proves nothing about the token. Only the point of SEC-T1038-04 is missing.

## What I did not check

- I ran nothing. Everything above comes from reading. Only the run can show the refusals with two real users.
- I read the code of the server in parts, and not the code of its 151 dependencies. I did not run an advisory scan on them.
- **Redirects.** A comment in the server's code says that its HTTP client does not remove the token header when a redirect leads to another host. I did not check whether its ordinary requests follow such a redirect. GitLab itself would have to send it; I know of no way for the assistant to cause one.
- I did not confirm how `sudo-rs` treats open files and the terminal. A second run on such a system is useful.

## Gate Verdict: Security

- **Gate:** security
- **Executor:** security-engineer
- **Date:** 2027-01-01
- **Target:** `b547d676b716d98df9ed9281b5011d87f64eecc0`

### Verdict: CONDITIONAL_PASS

### Findings

| Id | Severity | State |
|---|---|---|
| SEC-T1038-04 | SECURITY:MEDIUM | open |
| SEC-T1038-05 | SECURITY:LOW | open |
| SEC-T1038-06 | SECURITY:LOW | open |
| SEC-T1038-07 | SECURITY:LOW | open |
| SEC-T1038-08 | SECURITY:LOW | open |
| SEC-T1038-09 | SECURITY:LOW | open |

### Conditions

- [ ] I-1: SEC-T1038-05 is fixed in the steps, and the user follows that order. Owner: devops-engineer (text), the user (order). Deadline: before the token is entered in the virtual machine.
- [ ] I-2: SEC-T1038-04 is fixed in the steps. Owner: devops-engineer. Deadline: before these files are merged.
- [ ] I-3: SEC-T1038-06 to -09 are fixed, with tests for the code. Owner: devops-engineer. Deadline: before these files are merged. What is not fixed by then gets a row in `docs/tracked-debt.md`.
- [ ] I-4: the files that are merged are the files that were run. After a later change, the affected part is run again. Owner: orchestrator. Deadline: before the merge.
- [ ] I-5: the result of the run is in version 2 of the steps, and security-engineer reads it. Owner: devops-engineer. Deadline: before merge request B.
- [ ] I-6: the full suite and the pipeline are green on the exact commit. Owner: orchestrator. Deadline: before the merge.

### Summary

I found no way for the assistant's user to reach the token of a server that is set up as the steps say. The most important gap is in the text: whose terminal the administrator uses. The run in the throwaway machine may go on after I-1.

## VERDICT: CONDITIONAL_PASS

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 1 | 0 | 1 |
| LOW | 5 | 0 | 5 |

### Justification

No CRITICAL or HIGH finding, no breach of an Immutable Security Constraint, and no required control is removed or weakened. The MEDIUM finding has a fix, an owner and a deadline. This verdict allows the run in a throwaway machine. It does not say that the isolation is proven, and it closes neither SEC-T660-01 nor SEC-T665-01.

### Conditions

- SEC-T1038-04: owner=@devops-engineer, remediation=say whose terminal to use, deadline=before the merge
- SEC-T1038-05: owner=@devops-engineer, remediation=remove access, restart, then enter the token, deadline=before the run
- SEC-T1038-06: owner=@devops-engineer, remediation=check the folders above, deadline=before the merge
- SEC-T1038-07: owner=@devops-engineer, remediation=read the whole answer of sudo and stop if it is not understood, deadline=before the merge
- SEC-T1038-08: owner=@devops-engineer, remediation=fixed paths, clean environment, started by the administrator, deadline=before the merge
- SEC-T1038-09: owner=@devops-engineer, remediation=correct the sentence and add a note, deadline=before the merge

### Blockers

None.

### OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 2 |
| A02: Cryptographic Failures | Yes | 1 |
| A03: Injection | Yes | 0 |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 0 |
| A06: Vulnerable Components | Partly (pins and hashes; no advisory scan) | 0 |
| A07: Auth Failures | Yes | 1 |
| A08: Data Integrity Failures | Yes | 2 |
| A09: Logging & Monitoring | Yes | 0 |
| A10: SSRF | Partly (fixed host; redirects not checked) | 0 |

[VERDICT] gate=security | result=CONDITIONAL_PASS | reviewer=security-engineer | artifact_ref=docs/artifacts/security-review-t1038-isolation-v1.md | target=b547d676b716d98df9ed9281b5011d87f64eecc0 | date=2027-01-01
