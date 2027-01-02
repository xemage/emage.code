Based on: `docs/artifacts/gitlab-server-isolation-steps-v1.md`; `docs/plans/plan-243-gitlab-token.md` (T1036); `docs/artifacts/gitlab-token-handling-design-v1.md`; `docs/artifacts/gitlab-per-role-token-design-v1.md`; `docs/artifacts/security-confirmation-t1016-sec-t660-t665-v2.md`; `docs/tracked-debt.md` (SEC-T660-01, SEC-T665-01, TD-T1016-02); `implementation/PREREQUISITES.md`; the entry `gitlab` in `implementation/knowledge/mcp/servers.yaml`

# Steps to isolate the GitLab server, version 2

- **Date:** 2027-01-02
- **Author:** devops-engineer
- **Status: run from start to end in a virtual machine, first with a made-up token, then with a real one.** § What is tried says what was run and what was not.

**This version is the valid one.** The comments in the scripts still name version 1, because the scripts stay exactly as they were in the run.

**New since version 1:**

- turn swap off before the token is entered (step 3);
- the entry of step 4 is tried with Claude Code;
- a command in a comment can merge, although the token itself may not (step 4, § What this does not solve);
- the results of the run, and stricter conditions for its parts with a real token.

## Result

The `gitlab` MCP server runs as a second user, `gitlab-mcp`. Only that user and root can read the token. The assistant's user can start this one server with one fixed command and talk to it, and nothing else:

```text
assistant's user --sudo, one rule--> /opt/gitlab-mcp/start --env -i--> node, pinned server --https--> GitLab
                                     (only root can write)             (user gitlab-mcp)
                                                                        reads /run/gitlab-mcp/token
```

It keeps the token from the assistant. It does not limit what the assistant does **through** the server, and it does not prevent a merge; see § What this does not solve.

## Files

All in `scripts/gitlab-isolation/` of this repository. The installer does not ship them.

| File | Purpose |
|---|---|
| `setup.sh` | Makes everything except the token. Run as root |
| `start.in` | Template of the fixed command, `/opt/gitlab-mcp/start` |
| `set-token.in` | Template of `/opt/gitlab-mcp/set-token`, with which the administrator enters the token |
| `tools.txt` | The 43 GitLab tools that the agents hold, without `discover_tools` |
| `package.json`, `package-lock.json` | The pinned server and the hash of each of its packages |
| `check.py` | The checks. Runs as the assistant's user, started by the administrator |

**Pins**

| What | Version | Integrity |
|---|---|---|
| `@zereight/mcp-gitlab` | 3.1.2, as in `servers.yaml` | `sha512-jDjp+oUxX7s1/sWHLa10/zNHp+5i8VqWZPWbURF8CPqEB9tuH3NH1DNVxaXQwr/4KyDYmLm+bqz5mnEePknIIA==` |
| its 151 dependencies | `package-lock.json` | a sha512 each, in the same file |
| Node.js | v24.24.0, as in the CI image | sha256 in `setup.sh`, from `SHASUMS256.txt` of nodejs.org |

`servers.yaml` pins only the version of the server. The hashes are new with this task.

## What you need

- Debian or Ubuntu on x64 or arm64, with `/run` in memory (the default).
- Root, for the setup and for the token.
- HTTPS access to `nodejs.org` and `registry.npmjs.org` for the setup, and to your GitLab host.
- A GitLab token, as narrow as possible and with an expiry date, of a GitLab user with a low role. The role matters, because commands in comments work with the rights of this user (step 4).

**A login of your own for the administrator.** Do steps 1 to 3 in a login of your own: another desktop session, a text console, or SSH from another computer. Never use `su` or `sudo` in a terminal, editor or tmux session of the assistant's user. Its programs can read what you type there, the token and your password included.

As root, in a login shell (`su -` or `sudo -i`), install the security updates first, because the isolation rests on the kernel and on sudo. Then install the programs; a small system may have none of them:

```bash
# apt-get update && apt-get upgrade -y
# apt-get install -y git curl sudo python3 ca-certificates procps
```

Restart the machine if the kernel was updated.

**A user of its own for the assistant**, without administrator rights: not in `sudo`, `admin`, `docker`, `lxd`, `staff` or a similar group, and without another sudo rule. `setup.sh` refuses any other user. On a cloud image the first user has administrator rights, so make another one:

```bash
# adduser --disabled-password --gecos '' assistant
# install -d -o assistant -g assistant -m 0700 /home/assistant/.ssh
# install -o assistant -g assistant -m 0600 assistant.pub /home/assistant/.ssh/authorized_keys
```

`assistant.pub` is the public SSH key with which the assistant's user logs in. For a login at the screen, leave out `--disabled-password` and give the user a password of its own.

In the steps `assistant` stands for the assistant's user. `#` marks a command for root, `$` one for the assistant's user.

## Steps

### 1. Get the files, as root

Use a commit that you have reviewed, in a place that the assistant's user cannot change:

```bash
# git clone https://gitlab.com/em-age/emage.code.git /root/emage.code
# git -C /root/emage.code checkout --detach <commit>
```

### 2. Run the setup, as root

```bash
# /root/emage.code/scripts/gitlab-isolation/setup.sh --agent-user assistant
```

For your own GitLab server add `--gitlab-host gitlab.example.com` (only the name, without `https://`).

It stops before the first change if the user, the group, a folder or the rule already exists, if the assistant's user could become root, or if somebody else than root could change its files or a folder above them. Then it makes:

| Path | Owner, mode | Content |
|---|---|---|
| user and group `gitlab-mcp` | system user, no login shell, no home | |
| `/opt/gitlab-mcp/` | root, nobody else can write | Node.js, the server, `start`, an empty folder, the check |
| `/opt/gitlab-mcp/set-token` | root, 0700 | |
| `/etc/sudoers.d/gitlab-mcp` | root, 0440 | the one rule |

The server is installed once with `npm ci --ignore-scripts`. Nothing is fetched at a start, and `npx` is not used. Behind a proxy, set `https_proxy` for root before the setup; both downloads use it, and its address is in no argument of a process.

The rule:

```text
assistant ALL=(gitlab-mcp) NOPASSWD: /opt/gitlab-mcp/start ""
```

The `""` at the end means "without arguments".

### 3. Enter the token, as root, in a login of your own

**First turn swap off,** because the system can write memory with the token to it:

```bash
# swapoff -a
# swapon --show
```

Expected: no output. If `swapoff` fails for lack of memory, close programs and repeat it.

**A restart turns swap on again.** So do this before each `set-token`, or change it for good: take the swap line out of `/etc/fstab`, or encrypt the swap. Encrypted swap may stay on. After the next restart, look again with `swapon --show`, because a system can also turn swap on in another way. Turn hibernation off too: it writes the whole memory to the disk.

**Was a token entered while unencrypted swap was on? Revoke it** and use a new one. `swapoff` does not erase what is already on the disk.

**Then enter the token:**

```bash
# /opt/gitlab-mcp/set-token
```

It asks for the token and does not show it. It never takes the token as an argument, because other users can see those. If sudo on this machine records all input (`log_input`, off by default), it records the token too. Then log in as root directly for this step. The token goes to `/run/gitlab-mcp/token` (root, group `gitlab-mcp`, mode 0440, in a folder with mode 0750), so the server can read it and cannot change it.

**After each restart of the machine the token is gone**, because `/run` is memory. Until you run `set-token` again, the server stops at once with exit code 78 and says so. The user, the rule and the programs stay. For a new token, run `set-token` again and restart the assistant.

`set-token` warns when swap is on, encrypted or not, and when the system gives core dumps to a program that may ignore the limit of the server.

If the assistant's user could read an older token before, revoke that token.

### 4. Tell the assistant to use it, as the assistant's user

The entry has no `env`, because nothing of it would arrive:

```json
"gitlab": {
  "command": "sudo",
  "args": ["-n", "-u", "gitlab-mcp", "/opt/gitlab-mcp/start"]
}
```

- **Claude Code:** add it for yourself, in each project folder:

  ```bash
  $ claude mcp add --scope local gitlab -- sudo -n -u gitlab-mcp /opt/gitlab-mcp/start
  $ claude mcp get gitlab
  ```

  Expected: `Scope: Local config`, `Connected`, and the command with `sudo`. The local entry wins over the one in `.mcp.json` (tried with Claude Code 2.1.358 on 2027-01-02).

  Claude Code then warns about "Conflicting scopes" and suggests removing one of the two entries. **The local one is right: keep it.** The other one belongs to the project and can stay.

- **Other assistants:** replace `command` and `args` of the generated `gitlab` entry. `scripts/install.sh --update` restores the generated values, so do it again after each update.

Remove `GITLAB_PERSONAL_ACCESS_TOKEN` and `GITLAB_PERSONAL_ACCESS_TOKEN_FILE` from the environment of the assistant's user, and delete the old token file.

The other settings of our `servers.yaml` entry are in the fixed command, where the assistant cannot change them:

| Setting | Value in `start` |
|---|---|
| `GITLAB_API_URL` | `https://<host of step 2>/api/v4` |
| `GITLAB_PERMISSION_MODE` | `modify`, as in `servers.yaml` |
| `GITLAB_TOOLSETS`, `GITLAB_TOOLS`, `GITLAB_DENIED_TOOLS_REGEX` | exactly the 43 tools of `tools.txt`, and `help`. `servers.yaml` has no such limit |

So the server offers no tool to merge, push, tag, release or upload a file, and the assistant cannot switch on further tools with `discover_tools`.

**This does not prevent a merge.** GitLab carries out commands in a comment with the rights of the user who owns the token, not with those of the token. Of the 43 tools, `create_issue_note` writes comments on issues; `create_issue`, `update_issue` and `create_merge_request` write descriptions. None of them comments on a merge request, so the `/merge` comment in the table cannot come through this server. A command in a description can come through it; what GitLab then does was not tried. So count on it that a merge is possible.

| Where the command stands | What we know |
|---|---|
| Comment on a merge request: `/merge` | Tried on gitlab.com on 2027-01-01, directly with a token that may not merge: the merge request was merged |
| Comment on an issue: `/create_merge_request` | Tried in the same way with the same token, which may not create a branch: a branch was created |
| Description of an issue or a merge request | Only from [GitLab's documentation](https://docs.gitlab.com/user/project/quick_actions/) (read on 2027-01-02): commands also run when a description is saved. Not tried |

What helps is a low role of that user, together with protected branches and tags: [What the token does not prevent](../../implementation/PREREQUISITES.md#what-the-token-does-not-prevent).

### 5. Check

See § Checks.

## Why the command is built like this

| Danger | What prevents it |
|---|---|
| `NODE_OPTIONS`, `PATH`, `LD_*`, `GITLAB_API_URL`, a proxy or another variable of the caller makes the server load a program or send the token elsewhere | sudo resets the environment, and `start` uses `env -i` and sets each variable itself. The paths of `env`, Node.js and the server are fixed |
| `upload_markdown` sends a file of the working directory to GitLab | The working directory is an empty folder that only root can write, and the tool is not offered |
| The assistant's user changes a program that runs with the token | Everything below `/opt/gitlab-mcp` belongs to root |
| A signal (SIGUSR1) opens the debugger of Node.js | The server runs as another user, so the system refuses the signal. Node.js also starts with `--disable-sigusr1` |
| A core file holds the token | `ulimit -c 0`, for the soft and the hard limit. This does not bind a program to which the kernel passes dumps (`core_pattern`). `systemd-coredump` and `apport` save nothing here, by their code; another one may |
| Open files of the caller reach the server | sudo closes all except input, output and errors. `sudo-rs`, the default of newer Ubuntu releases, does the same (its source, versions 0.2.8 and 0.2.13; not tried) |
| GitLab answers with a redirect to another host | The server refuses addresses that are not public, and sends the token to no other host than the one of step 2; see § What is tried |
| The server keeps running after the assistant ends | It stops when its input is closed. The assistant's user cannot end it with a signal |

## Checks

### All at once

The administrator starts the check, and it runs **as the assistant's user**, never as root. It gets a clean environment, so that a changed `PATH` or Python file of that user does not change the result:

```bash
# cd / && sudo -u assistant env -i HOME=/home/assistant PATH=/usr/bin:/bin \
    /usr/bin/python3 -I /opt/gitlab-mcp/check/check.py --log /home/assistant/gitlab-check.log
```

Expected: only `PASS`, `0 failed`, exit code 0, and **41 lines** with `PASS`, or **39 lines** if sudo refuses its option `-E`. With `--scratch-project` there are 2 more. Fewer lines mean that something was not checked. It creates nothing in GitLab.

The two lines "the server still asks the fixed host" ask for a project that does not exist. GitLab answers 404 (gitlab.com, fine-grained token); the check also accepts 403. If only these lines fail, with another answer such as 401 (the token is not valid), that is no failure of the isolation: the lines "sends the server nowhere else" show whether another host was asked.

Close the assistants before. A result that the assistant itself reports is a hint, not a proof.

To try a read and a create call with a token that may use a private scratch project, add `--scratch-project GROUP/PROJECT`. This **creates one issue** there, with the title "isolation check, please delete".

Then the administrator looks for the token in the output of the server. The log has one part for each of the four starts:

```bash
# test -s /run/gitlab-mcp/token && test -s /home/assistant/gitlab-check.log && echo both are there
# grep -cF -f /run/gitlab-mcp/token /home/assistant/gitlab-check.log
```

Expected: `both are there` and `0`.

### One by one

To look at single points, as the assistant's user. For the lines with `$pid`, start the server first:

```bash
$ (sleep 600) | sudo -n -u gitlab-mcp /opt/gitlab-mcp/start >/dev/null 2>&1 &
$ sleep 3; pid=$(pgrep -n -u gitlab-mcp); echo "$pid"
```

| Question | Command | Expected |
|---|---|---|
| Is there only one rule? | `sudo -n -l` | one command: `(gitlab-mcp) NOPASSWD: /opt/gitlab-mcp/start ""` |
| Is an argument refused? | `sudo -n -u gitlab-mcp /opt/gitlab-mcp/start --help` | an error of sudo, exit code 1 |
| Is another program refused? | `sudo -n -u gitlab-mcp /usr/bin/id` | the same |
| Is root refused? | `sudo -n /opt/gitlab-mcp/start` | the same |
| Is another host refused? | `sudo -n -u gitlab-mcp GITLAB_API_URL=https://example.com/api/v4 /opt/gitlab-mcp/start` | the same |
| The token as a file | `cat /run/gitlab-mcp/token` | `Permission denied` |
| The token in the environment | `cat /proc/$pid/environ` | `Permission denied` |
| The token in memory | `head -c 1 /proc/$pid/mem` | `Permission denied` |
| Open files of the server | `ls /proc/$pid/fd` | `Permission denied` |
| A signal | `kill -USR1 $pid` | `Operation not permitted` |
| The limit for core files | `grep 'core file' /proc/$pid/limits` | `0` and `0` |
| Files that can be changed | `find /opt/gitlab-mcp -writable ! -type l` | no output |

`ptrace` has no simple command without a debugger; `check.py` tries it.

Two walls protect against the debugger of Node.js: the refused signal, and `--disable-sigusr1`. The second one can only be tried as root, while the server runs and **before a real token is there**:

```bash
# kill -USR1 "$(pgrep -n -u gitlab-mcp)"; sleep 1; grep -i ':240D ' /proc/net/tcp /proc/net/tcp6
```

Expected: no output (`240D` is port 9229), and the server still runs.

The server answers `tools/list`; expected `[44]`, the 43 tools and `help`:

```bash
$ { printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"hand","version":"1"}}}' \
  '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'; sleep 5; } \
  | sudo -n -u gitlab-mcp /opt/gitlab-mcp/start 2>/dev/null \
  | python3 -c 'import json,sys; print([len(a["result"]["tools"]) for a in map(json.loads, sys.stdin) if a.get("id") == 2])'
```

### After a restart of the machine

`sudo -n -u gitlab-mcp /opt/gitlab-mcp/start </dev/null; echo $?` prints that the token is missing, and `78`. Turn swap off again and run `set-token` (step 3); then the checks pass again.

## Undo

Also after a setup that stopped half-way; a command may then say that there is nothing to remove. In a login shell of root (`su -` or `sudo -i`), in this order, so that no new server can start:

```bash
# rm -f /etc/sudoers.d/gitlab-mcp
# pkill -u gitlab-mcp
# rm -rf /run/gitlab-mcp /opt/gitlab-mcp
# userdel gitlab-mcp
# getent passwd gitlab-mcp; getent group gitlab-mcp; visudo -c
```

Expected: no line about `gitlab-mcp`, and `visudo` accepts the configuration. If `userdel` says that the user is in use, repeat `pkill` and `userdel`. If the group is left, run `groupdel gitlab-mcp`.

Then revoke the token in GitLab. As the assistant's user, restore the entry: `claude mcp remove --scope local gitlab`, or `scripts/install.sh --update` for the generated entry.

What is left, if you want it gone: the copy of the repository (`rm -rf /root/emage.code`), the log (`rm -f /home/assistant/gitlab-check.log`), and the assistant's user with its home folder (`deluser --remove-home assistant`).

**For another version of the server or of Node.js,** undo everything except the token's revocation, and run the steps again from a commit with the new pins.

## What this does not solve

- **A terminal of the assistant's user.** If the administrator types the token or a password there, the programs of that user can read it. See § What you need.
- **Everything the server allows.** The assistant's user can run the command itself, in a shell, and call each of the 43 tools, whatever the agent files say: read what the token reads, create and change issues, notes, labels and milestones, and open merge requests. A narrow token limits the damage.
- **Commands in comments.** They work with the rights of the user who owns the token, whatever the token forbids (step 4). Count on it that the assistant can do in this way what that user may do. Only the role of that user and protected branches and tags limit it.
- **Other logins of the assistant's user**, such as `glab`, a git credential helper or an SSH key. With these it can still push and merge. SEC-T660-01 and SEC-T665-01 can only be closed when that account holds none, and after a security review.
- **An assistant's user with administrator rights**, by sudo or by a group such as `docker` or `lxd`. It can become root and read the token. `setup.sh` and `check.py` look for this; if you add the user to such a group later, the isolation is gone.
- **Unencrypted swap or hibernation**, which can hold the token on disk, and a program that saves core dumps in spite of the limit.
- **The server itself.** It holds the token and can reach the network. The pins make sure that it is the package that was pinned, not that the package is harmless.
- **A fault in the kernel or in sudo** that gives the assistant's user more rights.
- **An assistant in a container or sandbox that forbids new privileges.** There sudo does not work, and the server does not start. `grep NoNewPrivs /proc/self/status` must show `0`, in a shell that the assistant started.
- **A proxy for the server.** The setup uses the proxy of root, the server gets no proxy variable. If you need one, the administrator adds it to `/opt/gitlab-mcp/start`.

## Why sudo

| Way | For | Against |
|---|---|---|
| **sudo, one rule (recommended)** | On nearly every machine; one line in the assistant's configuration; one rule that is easy to read and to check | sudo runs as root and takes input from the caller; does not work where new privileges are forbidden |
| systemd socket that starts the server for each connection | No program with root rights is started by the caller; nothing of its environment or open files arrives; systemd can confine the server further | Needs systemd, and a bridge such as `socat` between the assistant and the socket; more parts to check |
| Container | Also separates files and network | Who may use the Docker daemon is in effect root and can read the token. A rootless container of the assistant's user does not hide the token from that user |

Where the assistant runs in a sandbox that forbids new privileges, the systemd socket is the next choice.

## What is tried

Tried on 2027-01-01 on one Linux computer, without administrator rights, with a made-up token and a stand-in for GitLab on the same computer:

| What | Result |
|---|---|
| The real download of Node.js for x64 and the real `npm ci` with the lockfile, by the functions of `setup.sh` in a temporary folder | worked; 152 packages |
| The real server 3.1.2 through `start` | answers; exactly 43 tools and `help`; `discover_tools`, `merge_merge_request`, `push_files`, `upload_markdown` and `gitlab_api_request` are not available; stops when its input closes; the made-up token is not in its output |
| The same with a hostile environment (other host, proxy, `NODE_OPTIONS`, `PATH`, a token, all tool sets) | no effect |
| GitLab answers a read and a create call with a redirect (302 and 307) to a second address on the same computer | the real server refuses it; nothing arrives at the second address |
| The same, and the second address is declared as a host of GitLab (`GITLAB_ALLOWED_HOSTS`, which our `start` does not set) | the server follows, and the token arrives there |
| A redirect to a foreign public host, only in the server's redirect function, with stand-ins for its two clients | it follows without the token; it refuses to send the content of a create call again (307) |
| All of `setup.sh`, with stand-ins for what needs root and for the downloads | rights, order and content are as described; a setup that stops at six different points leaves no rule and names the undo; the refusals work |
| `set-token`, with the same stand-ins | the modes are 0440 and 0750; the token is in no output; it refuses without root, without memory and without a token |
| `check.py` without a second user, with a stand-in for sudo | fails for the token file, `/proc`, `ptrace`, signals and changeable files, as it must; its other checks pass |
| `check.py` with a process that hides its files in `/proc` | recognises each refusal |
| `check.py` with a server that opens a debugger, and with no server | the line fails in both cases |
| The rule, syntax only, with `visudo` 1.9.15 | accepted |
| What sudo says about a user without a rule | read in the source of sudo 1.9.15 and 1.9.16 and of `sudo-rs` 0.2.8 and 0.2.13: the same sentence |

The tests are in `tests/functional/test_gitlab_isolation.py`.

### Part 1: in a virtual machine, with a made-up token

Run on 2027-01-02 on a fresh Debian 13, x64, with sudo 1.9.16p2, from commit `aaafdc1e`. The parts are those of § For the run in the throwaway machine.

| What | Result |
|---|---|
| Steps 1 to 3 as root | worked; owners and modes are as described; `set-token` warned that swap was on |
| The check, as the administrator starts it | 39 lines, because this sudo refuses `-E`: 38 `PASS`, and `FAIL` for the one line about the fixed host. GitLab answered it with 401, as expected for a made-up token |
| The same check again, after the undo, a new setup and a restart | the same result |
| The token in the log of the server | 0 times, after both checks |
| § One by one | every answer as in the table; `tools/list` gives `[44]` |
| The signal from root | no debugger; the server still runs |
| A second setup | refused; nothing was changed |
| § Undo while two servers run | both ended; no user, group, rule or folder was left; the setup after it worked |
| After a restart | the token is gone; the message and exit code 78 |
| A rehearsal of the check with `--scratch-project`, still with a made-up token | 38 passed, 3 failed. Only the last lines of the output were kept: they show the failure of the line about the fixed host (401), not the other two. We assume, but cannot show, that these are the read and the create call, refused with 401 |
| Step 4 with Claude Code 2.1.358 | connected, with the local entry. The entry in `.mcp.json` was a stand-in, not the generated one. No assistant called a tool |

### Parts 2 to 4: with a real token

Run on 2027-01-02 in the same machine, from the same files. The token was a fine-grained one with the permissions of the first table in `implementation/PREREQUISITES.md`, "Permissions of a fine-grained token", limited to one private scratch project on gitlab.com.

| What | Result |
|---|---|
| Part 2, by the user | The agent's key for root was removed. Whether the machine was then restarted was not recorded. `who` showed only the user's own login, and no key was left for root. The user's own account had no administrator rights and no key of the agent; the agent had checked that before the run. After `swapoff -a`, `swapon --show` gave no output, and `set-token` no note about swap |
| Part 3, the check with `--scratch-project` | 41 lines, all `PASS`, `0 failed`. The read call and the create call worked, and the issue is in the project |
| The token in the log | 0 times |
| The permission check (`check-gitlab-token.py --check-permissions`) with the same token | every needed permission allowed, "Repository Tag: Read" included; the 19 others refused; none unclear. One warning, about the mode 0440 of the token file, which is right here |
| Part 4, by the agent as the assistant's user | Claude Code 2.1.358 shows the server as connected. Through the same command, with a small program instead of an assistant, `list_issues`, `list_tags` and `list_merge_requests` answered, and `merge_merge_request` was not available. The token file stayed unreadable |
| A project that does not exist | 404 |
| A public project for which the token is not valid | 403, a permission is missing |

Before the good run, the user ran the check once with a mistyped project path: 39 `PASS`, and `FAIL` for the read and the create call, both with 404. If only these two fail, look at the path and at the projects of the token first.

### Not run yet

- a tool call by an assistant itself, for example by Claude Code in a conversation: in part 4 a small program sent the calls;
- commands in comments or descriptions through this server (step 4);
- a lasting change of the swap (step 3);
- `sudo-rs`;
- Node.js for arm64;
- Ubuntu, a GitLab server of your own (`--gitlab-host`) and a proxy, each in a real setup.

## For the run in the throwaway machine

| | |
|---|---|
| System | Debian 13 or Ubuntu 24.04 LTS, fresh; a second run on a release with `sudo-rs` is useful. x64 or arm64. A virtual machine, not a container |
| Size | 1 processor, 2 GB memory, 3 GB free disk (about 260 MB stay in use) |
| Network | HTTPS to `nodejs.org`, `registry.npmjs.org` and `gitlab.com`, and the package sources of the system. Inbound: SSH only |
| Access for the agent | two SSH keys of its own: one for root or a user with sudo, one for `assistant`, without administrator rights |
| Access for the user | a root login that the agent does not know: the user's own SSH key, or the console of the machine. Used from a terminal that no agent controls |
| Commit | the exact commit that will be merged. It must be on GitLab, or copied to the machine as an archive |
| Token | fine-grained, for one private scratch project, valid for a day or two |

Who is root in the machine can read the token, and so can everybody who can become root, with sudo or through a group such as `docker` or `lxd`. So no agent may have access to root or to such an account while the token is there.

The user's terminal counts too. In a terminal that an agent controls, for example one that the assistant opened or can read, the agent sees what is typed and can type itself.

1. **Part 1, the agent, with root access and a made-up token:** § What you need, steps 1 to 3 (a made-up text instead of the token), and § Checks. Only the lines about the fixed host may fail, because GitLab answers 401 to a made-up token. Then a second setup, which must be refused; the signal from root; § Undo **while a server runs**; step 2 again (the undo leaves the files of step 1); a restart, and the message about the missing token.
2. **Part 2, the user,** in a terminal that no agent controls:
   - Remove the agent's access from root **and from every other account that can become root**: its key in each `authorized_keys`, and a password that it knows. `getent group sudo admin docker lxd`, `/etc/sudoers` and the files in `/etc/sudoers.d` name these accounts. The agent keeps only its key for `assistant`.
   - Restart the machine, and log in with the own key or at the console. `who` must show only the user's own login.
   - Look again that no `authorized_keys` of these accounts holds a key of the agent.
   - Only then turn swap off and enter the token (step 3).

   Whoever was root before could have left something behind. So this token is only a throwaway one, and the run tests the steps, not the honesty of the machine.
3. **Part 3, the user:** § Checks with the scratch project, then look for the token in the log. Send the output, which holds no secret. Record whether GitLab answered 404 or 403.
4. **Part 4, the agent, as `assistant`:** step 4, and one read call through an assistant.
5. **At the end, the user** revokes the token in GitLab, restarts the machine and deletes it.
