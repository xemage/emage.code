# Runbook v1: the first paid benchmark pilot

**Ref:** T1002 (plan-239). Written by the DevOps Engineer. No run, container or paid call was
started to write it.

**Based on:** `docs/plans/plan-239-benchmark-pilot.md` (§ Fixed choices, § Steps, § Limits);
`docs/benchmarks/tb-delta-prereg-v2.md` (the prediction; v1, `tb-delta-prereg-v1.md`, is the earlier
version and is kept unchanged); `scripts/tb-delta.sh` and
`scripts/tb_delta_scorecard.py` as of the commit this file is in; `docs/benchmarks/tb-delta-runner.md`;
`docs/benchmarks/environment.md`; `docs/benchmarks/tb-delta-v6.12.0.md` § 6.0 to § 7.2;
`docs/tasks/task-T407.md` (host resize). Version 1, no earlier version.

**Your answers of 2026-12-21:** "New disposable VM (Recommended)", "You, from a runbook
(Recommended)", "Smoke first, then Opus, $60 (Recommended)", "A but first remove supabase" (MCP
server statuses are recorded and reported, not a reason to stop) and "Yes, pause after smoke
(Recommended)" (after the smoke you send the files and wait for the orchestrator's caps).

**What this runbook does.** It takes you from an empty VM to the scorecards. It makes three calls
of `scripts/tb-delta.sh`:

| Step | Call | Model | Variants | Trials (plus probe) |
|---|---|---|---|---|
| 6 | smoke check | Haiku 5.5 | A and C, 2 tasks | 4 (plus 1) |
| 8 | Opus call 1 | Opus 5.5 | A and B, 10 tasks | 20 (plus 1) |
| 9 | Opus call 2 | Opus 5.5 | C, 10 tasks, A reused | 10 |

There is a **pause** between step 7 and step 8. After the smoke you send the files of step 10 and
wait. The orchestrator sets the caps of steps 8 and 9 from the measured tokens and sends them to you.

Variant A is Claude Code alone. B is emage.code `v13.0.0`. C is `develop` at `MERGE_SHA`, the
merge of merge request E (plan-237, plan-238 and the removal of the `supabase` MCP server). The
prediction is in `docs/benchmarks/tb-delta-prereg-v2.md`. Do not change it. `tb-delta-prereg-v1.md`
is the earlier version; it named `develop` right after plan-237 as variant C. It is kept and not used.

**`MERGE_SHA`** is the full 40-character hash of that merge commit. The orchestrator gives it to
you with this runbook. You set it once in the shell of step 4 and every command below reads it.

**Rules that hold in every step.**

- Do the steps in order. Do not skip a check.
- Never rerun a call to get a different result (the prediction; ADR-004, point 4).
- Never print the key, and never paste it into a file, a chat or a ticket.
- When a stop rule in step 12 fires, stop and do step 10. Do not fix it on your own.

---

## 0. Before you start

**You need.**

- A Claude Console account that can create a workspace, set its spend limit and create a key.
- A new Linux VM (step 1) and an SSH key pair for it. The private key stays on your machine.
- Your dev machine with the `emage.code` checkout. You build a bundle there (step 3).
- About 8 hours of wall clock for the three calls, plus about 1 hour to set up, plus the time you
  wait for the orchestrator after the smoke (step 7). See the table below.

**The VM size.** Take what worked before, not what failed.

| Item | Value | Where the number comes from |
|---|---|---|
| OS | Ubuntu 24.04 LTS, 64-bit, `x86_64` | Docker's install page lists it as supported. The task images are Linux `amd64` images. |
| CPU | 8 vCPU | The host that ran the Design A passes had 8 CPUs (`task-T407.md`, host resize). |
| RAM | 24 GB, plus 8 GB swap | Same host: 24 GB RAM, 8 GB swap. The 7.5 GB host wedged its Docker daemon (`environment.md`, 2026-08-12). |
| Disk | 100 GB | A margin. `environment.md` shows 63 GB used of 1 TB after many images; it never measured what the pilot needs. |

**Network access the VM needs (outbound HTTPS).** Leave outbound to the Internet open, and block
everything to your own network (step 1). If you must filter the Internet side too, these are the
hosts I could name.

| Host | Used for | How I know |
|---|---|---|
| `api.anthropic.com` | The model API, and the free model-list check in step 4 | `environment.md` (the `GET /v1/models` check) |
| `download.docker.com` | Docker's apt repository | Docker's install page |
| `archive.ubuntu.com`, `security.ubuntu.com` | apt packages | Ubuntu default |
| `registry-1.docker.io`, `auth.docker.io` | Task images (`docker.io/alexgshaw/<task>`) | The 2026-08-13 pull errors in `environment.md` name `docker.io` and `auth.docker.io`. `registry-1.docker.io` is Docker Hub's normal registry host; image layers can come from further Docker CDN hosts that I did not list. |
| `pypi.org`, `files.pythonhosted.org` | `uv`, Harbor and its dependencies | PyPI |
| `github.com` (and its release download hosts) | Python 3.12 builds that `uv` downloads | uv's documentation: it uses the Astral `python-build-standalone` project on GitHub |
| Harbor's task registry | The dataset `terminal-bench/terminal-bench-2` | Not named anywhere in this repository, and I did not confirm the host. |
| Inside each task container | The Claude Code install and the MCP servers: `registry.npmjs.org`, `mcp.context7.com`, `huggingface.co`, the distro's package mirrors | From `docs/benchmarks/tb-delta-runner.md` (the CLI is installed fresh in each container) and from the `.mcp.json` files. Not confirmed one by one. |

**Time.** This is an estimate from the earlier runs, not a promise. The Design A passes
(`tb-delta-v6.12.0.md` § 6) used Haiku 4.5 at `--n-concurrent 2` and ran 50 trials in about 4 hours.
The probe task `make-mips-interpreter` took 747 to 1027 seconds. The trial mean was 480 to 630
seconds.

| Step | Estimate | Longest I would wait |
|---|---|---|
| 1 to 5, set up | 1 hour | |
| 6, smoke | 45 minutes | 2 hours |
| 8, Opus call 1 | 2 to 4 hours | 5 hours |
| 9, Opus call 2 | 1 to 2 hours | 3 hours |

**The key.** You create it in step 4. It is not on any machine yet.

---

## 1. The VM

Create a new Linux VM with the sizes above. Use it only for this pilot.

- It holds no other credential. No GitLab token. No SSH key to another host. No cloud
  credential, and no service account, instance role or managed identity attached to the VM. On a
  cloud VM attach none; on AWS also set the instance metadata hop limit to 1. Do not log in with
  agent forwarding (`ssh -A`).
- It is not a production host. Docker on it points at its own daemon.
- The only inbound port is SSH from your address.
- It cannot reach your own network. Put it on a network of its own (its own VLAN or bridge, or a
  cloud network) whose only way out is the Internet. The task images are third-party code and the
  agent runs with all permissions on, so whatever the VM can reach, task code can reach: your
  router, your Docker hosts, the CWSO server. The accepted risk TD-T697-07 (CWSO over plain HTTP on
  your network) holds only while no untrusted device is on that network.
- The agent in each task container runs with all permissions on, and it gets the API key in its
  environment. Treat the key as readable by task code. That is why step 4 limits it and step 11
  revokes it.

**Check the separation before step 2.** On the VM, list the addresses and ports of your own network
that you know (your router's admin page, each Docker host, the CWSO server, your dev machine's SSH)
and run:

```bash
for target in 192.0.2.1:443 192.0.2.10:2375 192.0.2.20:22; do   # replace with your own address:port pairs
  if timeout 5 bash -c "exec 3<>/dev/tcp/${target%:*}/${target##*:}" 2>/dev/null; then
    echo "REACHABLE: $target - stop"
  else
    echo "no answer: $target"
  fi
done
```

Every line must say `no answer`. If one says `REACHABLE`, stop: do not install anything, and tell
the orchestrator. Do not run the pilot on that network.

Log in with your own SSH key. All later commands run on the VM unless a step says "dev machine".

---

## 2. Install

**2.1 Docker Engine.** Follow Docker's page, section "Install using the apt repository":
<https://docs.docker.com/engine/install/ubuntu/>. Do not use a `curl | sh` script. Then let your
user run Docker, and open a new login:

```bash
sudo usermod -aG docker "$USER"
exit            # log in again over SSH
```

**2.2 Tools and a persistent shell.**

```bash
sudo apt update
sudo apt install -y git python3-venv tmux
```

**2.3 `uv`, Python 3.12 and Harbor 0.21.0.** `uv` comes from PyPI, in its own venv.
Harbor 0.21.0 needs Python 3.12 or newer, so `uv` installs 3.12.

```bash
python3 -m venv ~/uv-tool
~/uv-tool/bin/pip install --only-binary=:all: 'uv==0.14.0'
~/uv-tool/bin/uv python install 3.12
~/uv-tool/bin/uv venv --python 3.12 ~/venvs/harbor
~/uv-tool/bin/uv pip install --python ~/venvs/harbor/bin/python \
    --exclude-newer "$(date -u -d '7 days ago' +%Y-%m-%dT%H:%M:%SZ)" 'harbor==0.21.0'
source ~/venvs/harbor/bin/activate
harbor --version
```

`--exclude-newer` leaves out every package published in the last 7 days, the cooldown this
repository uses for its own locks (SEC-T676-14), so a dependency released in that week cannot reach
the VM. If the install fails because `harbor` 0.21.0 or a dependency it needs is younger than that,
stop and tell the orchestrator; do not drop the option.

`harbor --version` must print `0.21.0`. If it prints anything else, stop.

Save what was installed, for the report:

```bash
mkdir -p ~/pilot-send ~/pilot-logs
~/uv-tool/bin/uv pip freeze --python ~/venvs/harbor/bin/python > ~/pilot-send/pip-freeze.txt
```

**2.4 Check Docker on the VM itself.**

```bash
echo "DOCKER_HOST is: ${DOCKER_HOST-unset}"     # must say: unset
docker ps                                       # must print an empty table, no error
docker context ls                               # must show only the local default socket
```

If `DOCKER_HOST` is set, run `unset DOCKER_HOST` and check why it was set. A remote Docker host
strands every output on the other machine (`tb-delta-v6.12.0.md` § 6.0).

---

## 3. The repository

You need two things on the VM: `develop` at `MERGE_SHA` (variant C, and the checkout the script
runs from) and the tag `v13.0.0` (variant B). You take them from a `git bundle`. The VM gets no Git
remote and no credential.

The orchestrator gives you `MERGE_SHA`, the full hash of the merge commit of merge request E. Set it
on the dev machine and on the VM when a command below uses it. Nothing else in this runbook
depends on any other commit.

**On the dev machine,** in your `emage.code` checkout:

```bash
MERGE_SHA='PASTE-THE-40-CHARACTER-HASH'
git fetch origin
git rev-parse develop          # update develop the way you usually do until this prints MERGE_SHA
git bundle create /tmp/pilot.bundle develop v13.0.0
git bundle verify /tmp/pilot.bundle
scp /tmp/pilot.bundle USER@VM:pilot.bundle
```

`MERGE_SHA` is the tip of `develop`, so the bundle holds it. The bundle is about 12 MB.

**On the VM:**

```bash
cd ~
MERGE_SHA='PASTE-THE-40-CHARACTER-HASH'
git clone -b develop pilot.bundle emage.code
cd emage.code
git remote remove origin
git remote -v                                            # prints nothing
git rev-parse HEAD                                       # must equal MERGE_SHA
git rev-parse "$MERGE_SHA^{commit}"                      # must equal MERGE_SHA
git rev-parse 'v13.0.0^{commit}'                         # must be bcea392795ffd51bd327eb5727f1801f4b766c2c
git status --short                                       # prints nothing
```

If one of these does not match, stop. Do not continue with a different commit.

---

## 4. The key

**Make a workspace, set its limit, then make the key.** A spend limit belongs to a workspace or
to the organization. The documentation I read describes no limit on a single key, so the limit
goes on a new workspace that holds only this key.

1. In the Claude Console, create a workspace named `emage-pilot`
   (<https://platform.claude.com/settings/workspaces>).
2. Open Spend limits (<https://platform.claude.com/spending/spend-limits>). Under **Workspace
   limits**, select `emage-pilot`. Click **Set limit** next to **Monthly spend limit**. Enter
   **75** (US dollars).
3. Create a Developer API key scoped to `emage-pilot`. Name it `emage-pilot`. Copy it once.

Sources: "Setting your own spend limit" at
<https://platform.claude.com/docs/en/api/rate-limits> and "Setting workspace limits" at
<https://platform.claude.com/docs/en/manage-claude/workspaces>. Both describe the limit as
**monthly**. The documentation says a request over a workspace limit returns HTTP 400, "You have
reached your specified workspace API usage limits".

**What I could not confirm in the documentation.** It does not say how fast the limit is
enforced, so a call in flight can go a little over $75. It does not describe a per-key limit. Open
the **Spend limits** page now and check that `emage-pilot` shows 75. Do not start step 6 before
you have seen it.

**The limit is per month.** It starts again with each new month (the documentation I read does not
say in which time zone). Your $75 holds only while the whole pilot, from step 6 to step 11, stays
in one month. So do not start step 6, 8 or 9 on the last day of a month. If the month changes after
step 6, then before step 8 open **Usage** for `emage-pilot`, add up its spend in the earlier month,
and set the **Monthly spend limit** to 75 minus that sum, rounded down to whole dollars. Tell the
orchestrator the new value.

**Put the key on the VM without history and without a file.** Use a `tmux` session so a dropped
SSH link does not end the run. Everything from here on runs in this one shell.

```bash
tmux new -s pilot
unset HISTFILE
touch ~/pilot-start
read -rs ANTHROPIC_API_KEY      # paste the key, press Enter. Nothing is shown.
export ANTHROPIC_API_KEY
MERGE_SHA='PASTE-THE-40-CHARACTER-HASH'   # the value of step 3; not a secret
cd ~/emage.code
source ~/venvs/harbor/bin/activate
[ "$(git rev-parse HEAD)" = "$MERGE_SHA" ] && echo "MERGE_SHA matches HEAD" || echo "MERGE_SHA DOES NOT MATCH: stop"
```

It must print `MERGE_SHA matches HEAD`. Every later command reads `$MERGE_SHA`. Detach with Ctrl-b
then d. Come back with `tmux attach -t pilot`. If you open a new shell, you must do the `read`, the
`MERGE_SHA=` line and the `source` again. Never `echo` the key, and never run `env`
or `printenv` in a shared screen.

**Free check that the key works and sees both models.** The key goes in through standard input,
not on the command line.

```bash
curl -sS -K - 'https://api.anthropic.com/v1/models?limit=1000' <<EOF | python3 -I -c '
import json, sys
ids = [m["id"] for m in json.load(sys.stdin)["data"]]
print([i for i in ids if i in ("claude-haiku-5-5", "claude-opus-5-5")])'
header = "x-api-key: ${ANTHROPIC_API_KEY}"
header = "anthropic-version: 2023-06-01"
EOF
```

It must print `['claude-haiku-5-5', 'claude-opus-5-5']` (order may differ). The two IDs are the
ones in the provider's model overview, <https://platform.claude.com/docs/en/models/overview>.
If an ID is missing, or you get an error, stop. Listing models costs nothing.

---

## 5. Dry check, no cost

```bash
scripts/tb-delta.sh --config-only -l 2 --projection-ref "$MERGE_SHA"
echo "exit code: $?"
```

This uses no Docker and spends nothing. You must see all of these:

- A line `Projection: <MERGE_SHA in full> (--projection-ref <MERGE_SHA>) -> ...`. The hash must be
  your `MERGE_SHA`.
- A JSON block with `"clean": true`.
- In it, `all_diffs` holds exactly one entry: `"field": "agents[0].name"`, `"arm_a": "claude-code"`,
  `"arm_b": "scripts.tb_delta_agent:EmageCodeClaudeCode"`.
- `"unexpected_diffs": []`.
- The last lines: `Config diff clean: only agents[0].name differs between arms (as expected).` and
  `--config-only: stopping here (no Docker run performed).`
- `exit code: 0`.

That shows the projection is the only difference between the two arms. Anything else: stop.

---

## 6. Smoke check on Haiku 5.5

One call. It runs arm A (Claude Code alone) and arm B with `$MERGE_SHA` (that is variant C) on the
first 2 tasks of the subset (`make-mips-interpreter`, `git-leak-recovery`), one round each. The
script first runs one paid probe trial.

```bash
scripts/tb-delta.sh -l 2 -k 1 --model-tier economy --projection-ref "$MERGE_SHA" \
    --n-concurrent 2 --max-budget-usd 2 --max-budget-seconds 7200 \
    2>&1 | tee ~/pilot-logs/step6-smoke.log
echo "exit code: ${PIPESTATUS[0]}"
```

**The caps, with the arithmetic.**

- Money: after the probe the guard computes probe cost x 4 planned trials. The cap is $2, so it
  stops if the probe costs more than $0.50. Haiku 5.5 costs $0.10 per million input tokens and
  $0.50 per million output tokens ([pricing](https://platform.claude.com/docs/en/about-claude/pricing)).
  That is one tenth of Haiku 4.5. The earlier 4-trial smoke test on Haiku 4.5 cost $0.32
  (`tb-delta-v6.12.0.md` § 7.2). I expect well under $0.50 for all 5 trials.
- Time: after the probe the guard computes probe seconds x 4. The cap is 7200 seconds, so it stops
  if the probe takes more than 30 minutes. The earlier probe of this task took 798 and 1027
  seconds.

Time: about 45 minutes. Exit code 0 means a scorecard was written. The script prints its path:
`Scorecard written: .../tb-delta-scorecard-<id>.json`. Exit code 2 or 1: go to step 12.

---

## 7. Read the smoke result

Take the newest scorecard and run this check. It reads the real v2 field names
(`arms.A|B.mcp_servers`, `.trials[].reward`, `.trials[].cost_usd`, `.errored_trials[].exception`,
and the token and turn sums of each arm). For every exception it prints the type and the first
line of the message, cut to 200 characters, with `NAME=value` pairs, key-like strings and your
`ANTHROPIC_API_KEY` removed. That is a filter, not a guarantee: a message can hold container
output, so do not paste it anywhere except to the orchestrator.

```bash
SC6=$(ls -t docs/benchmarks/scorecards/tb-delta-scorecard-*.json | head -1)
echo "$SC6"
python3 -I - "$SC6" <<'PYEOF'
import json, os, re, sys

d = json.load(open(sys.argv[1], encoding="utf-8"))
reasons = []
if d.get("schema_version") != "tb-delta-scorecard-v2":
    reasons.append("schema_version is not tb-delta-scorecard-v2")
print("model:", d.get("model"), " k:", d.get("k"), " projection_commit:", d.get("projection_commit"))
KEY = os.environ.get("ANTHROPIC_API_KEY") or ""


def kind(info):
    name = info.get("exception_type") if isinstance(info, dict) else str(info).split(":")[0]
    return name if isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9_.]{1,80}", name) else "(unreadable)"


def message(info):
    """First line of the message, one line, 200 characters, no environment values."""
    text = info.get("exception_message") if isinstance(info, dict) else None
    if not isinstance(text, str) or not text.strip():
        return ""
    text = text.strip().splitlines()[0]
    if KEY:
        text = text.replace(KEY, "<removed>")
    text = re.sub(r"\b[A-Z][A-Z0-9_]{2,}=\S*", "<NAME=removed>", text)
    text = re.sub(r"sk-ant-\S+|[A-Za-z0-9_-]{32,}", "<removed>", text)
    return re.sub(r"\s+", " ", text)[:200]


for label in ("A", "B"):
    arm = d["arms"][label]
    print(f"\nArm {label}: trials {arm['n_trials']}, with reward {arm['n_trials_with_reward']}, "
          f"with cost {arm['n_trials_with_cost']}, cost total {arm['cost_usd_total']}, "
          f"mean reward {arm['mean_reward']}")
    print(f"  input tokens {arm['n_input_tokens']}, cache tokens {arm['n_cache_tokens']}, "
          f"output tokens {arm['n_output_tokens']}, turns {arm['turns']}")
    for t in arm["trials"]:
        print(f"  {t['task']:28} reward={t['reward']}  cost={t['cost_usd']}  "
              f"input={t['n_input_tokens']}  turns={t['turns']}  seconds={t['seconds']}  errored={t['errored']}")
    kinds = []
    for e in arm["errored_trials"]:
        kinds.append(kind(e["exception"]))
        print(f"  exception: {kinds[-1]}: {message(e['exception'])}")
    print("  exception types:", kinds or "none")
    other = [k for k in kinds if k != "AgentTimeoutError"]
    if other:
        reasons.append(f"arm {label}: infrastructure exception(s) {sorted(set(other))}")
    if arm["n_trials"] and len(kinds) == arm["n_trials"] and set(kinds) == {"AgentTimeoutError"}:
        reasons.append(f"arm {label}: every trial hit AgentTimeoutError")
    priced = [t for t in arm["trials"]
              if t["reward"] is not None and isinstance(t["cost_usd"], (int, float)) and t["cost_usd"] > 0]
    if not priced:
        reasons.append(f"arm {label}: no trial has both a reward and a cost")

servers = d["arms"]["B"]["mcp_servers"]
print("\nArm B MCP servers (recorded and reported, not a reason to stop):")
print(f"  {'server':24} status")
for name, statuses in sorted(servers.items()):
    print(f"  {name:24} {', '.join(sorted(statuses))}")
n_ok = sum(1 for s in servers.values() if set(s) == {"connected"})
print(f"  connected: {n_ok} of {len(servers)}")
if not servers:
    reasons.append("arm B: mcp_servers is empty or missing (the projection was not loaded at all)")

print()
if reasons:
    print("SMOKE CHECK: FAIL")
    for r in reasons:
        print("  -", r)
    sys.exit(1)
print("SMOKE CHECK: PASS")
PYEOF
echo "check exit code: $?"
```

**Pass only if all of these hold.** The check prints `SMOKE CHECK: PASS` and exits 0.

1. **MCP servers: recorded, not a stop.** The check prints a table of server and status for arm
   B. Whatever the statuses are, they go into the report, server by server. They are not a reason to
   stop (your answer of 2026-12-21, "A but first remove supabase"). The one exception: if arm B's
   list is empty or missing, the projection was not loaded at all. That is a stop.
2. Each arm has at least one trial with both a reward and a cost.
3. No trial has an infrastructure exception. The ones seen in earlier runs are
   `RewardFileNotFoundError`, `NonZeroAgentExitCodeError`, `AgentSetupTimeoutError`,
   `NetworkConnectionError`, `RuntimeError` (a registry pull) and `ApiUsageLimitError`. The check
   treats every exception type except `AgentTimeoutError` as an infrastructure exception.
   `AgentTimeoutError` counts as one only if every trial of an arm has it.

**The statuses to expect.** On this VM some servers cannot start, on purpose: it holds no
credential. The root `.mcp.json` at `MERGE_SHA` is the source of the list. List its servers with:

```bash
git show "$MERGE_SHA":.mcp.json | python3 -I -c '
import json, sys
for name, s in json.load(sys.stdin)["mcpServers"].items():
    print(name, "-", s.get("command") or s.get("url"), "env:", sorted((s.get("env") or {}).keys()))'
```

I expect these not to start:

- `gitlab`, `brave`, `toolradar`: they need a token.
- `hindsight`, `cwso`: they need a URL variable (`HINDSIGHT_MCP_URL`, `CWSO_MCP_URL`) that is not set
  on the VM.
- `context-retriever`, `security-audit`, `poc-security-audit`: they need code from `implementation/`,
  and that folder is not uploaded to the container.

`supabase` is no longer in the list: it is removed from emage.code in merge request E. If the
command above still lists it, tell the orchestrator before you go on. Do not add tokens, URLs or
code to make a server start. A status that differs from this list is data too: report it.

**On fail:** stop. Do not run step 8. Do step 10 and send the files. Then delete the `emage-pilot`
key in the Console; a later attempt gets a new key. The orchestrator decides what happens next.

**On pass: stop here too, and wait.** This is the pause after the smoke (your answer: "Yes, pause
after smoke"). Do **not** start step 8. Do step 10 now: copy and send the files, tell the
orchestrator the smoke passed, and leave the tmux session and the VM as they are. The orchestrator
reads the tokens and turns of the smoke and sends you the values `CAP_USD_8`, `CAP_SECONDS_8`,
and for step 9 the rule for `CAP_SECONDS_9`. Go to step 8 only after you have received them.

**After step 10, retire the smoke key.** The task containers of the smoke had it in their
environment, and the wait can be long. In the Console, delete the `emage-pilot` key (keep the
workspace and its limit), then run `unset ANTHROPIC_API_KEY` in the tmux shell. When the
orchestrator's answer arrives, create a new Developer API key scoped to `emage-pilot`, enter it with
the `read -rs ANTHROPIC_API_KEY` and `export ANTHROPIC_API_KEY` lines of step 4, and run the free
model-list check of step 4 again before step 8.

---

## 8. Opus call 1: A against B

Variant A (Claude Code alone) against variant B (`v13.0.0`), the first 10 tasks, one round, Opus 5.5.
One probe trial first, then 10 trials of arm A, then 10 of arm B.

**Start this step only after the orchestrator has answered your step 10 after the smoke.** The
answer holds two numbers: `CAP_USD_8` (US dollars) and `CAP_SECONDS_8` (seconds). The orchestrator
sets them from the tokens measured in the smoke. Your limits do not change: **$60** for steps 8 and 9
together, and **$75** at the provider. If `CAP_USD_8` is more than 40 (the share of step 8, see
below) and the answer does not show the arithmetic, ask before you start.

Before you start, write down the spend that **Usage** shows for `emage-pilot` (the smoke). While
steps 8 and 9 run, open **Usage** about every 30 minutes; the page can lag behind the real spend.
If the Console offers email notifications for your organization, set one at the smoke's spend
plus $40 and one at plus $60.

```bash
CAP_USD_8='REPLACE-WITH-NUMBER'   # from the orchestrator
CAP_SECONDS_8='REPLACE-WITH-NUMBER'   # from the orchestrator
scripts/tb-delta.sh -l 10 -k 1 --model-tier frontier --projection-ref v13.0.0 \
    --n-concurrent 2 --max-budget-usd "$CAP_USD_8" --max-budget-seconds "$CAP_SECONDS_8" \
    2>&1 | tee ~/pilot-logs/step8-opus-A-vs-B.log
echo "exit code: ${PIPESTATUS[0]}"
```

**`--n-concurrent 2`.** The Design A passes ran at 2 on an 8 CPU host and finished
(`task-T407.md`). Serial runs take about twice as long and keep the key in use longer. I did not
find a run at 3 or more, and the first 10 tasks include heavy ones (`make-mips-interpreter`,
`install-windows-3-11`). Use the same value in step 9.

**What the guard does here** (read from `scripts/tb-delta.sh`). Planned trials are
2 x k x tasks = 20.

- After the probe: probe cost x 20 must be at most the cap. Probe seconds x 20 must be at most the
  seconds cap. Otherwise exit code 2, and only the probe was paid.
- After arm A: (cost of A / trials with a cost) x 20 must be at most the cap. Otherwise exit code 2,
  and arm B does not run.
- It does not look at arm B's real cost, and the probe's own cost is in neither projection. It does
  not stop a run that has started.

**How the money cap is derived (my first estimate, before any Opus token was measured).** The
orchestrator replaces my numbers with ones based on the smoke. The method stays. With a cap of $29
it goes like this:

- Your limit is $60 for steps 8 and 9 together. Step 8 has 20 of the 30 Opus trials, so its share is
  60 x 20 / 30 = **$40**. The probe is paid inside that share.
- At a cap of $29 the guard lets the call run only if probe <= 29 / 20 = $1.45 and arm A <= 29 / 2 =
  $14.50.
- The prediction says B costs more than A, but not by how much. I assume B is at most 1.5 times A.
  This is my assumption, not a measurement. Then B <= $21.75.
  The orchestrator replaces 1.5 with the ratio of cost per trial of variant C to arm A measured in
  the smoke (a proxy: another model, another variant) when that ratio is larger, and sets
  `CAP_USD_8` so that the worst case stays inside $40.
- Worst case that the guard allows: 1.45 + 14.50 + 21.75 = **$37.70**, inside the $40 share.
- Step 9 can then cost about as much as B, at most $21.75. 37.70 + 21.75 = $59.45, inside $60.
- What I expect, so you know what a normal run looks like: Haiku 4.5 cost $0.25 to $0.40 per trial
  in the Design A passes. Opus 5.5 is $4 / $20 per million tokens, against $1 / $5 for Haiku 4.5, and
  cache reads are $0.20 against $0.10. With the same number of turns, a trial would cost about 2.6
  to 5.2 times as much, so $0.65 to $2.10. It is a rough range from the price list, not a measurement.
- Because the first task is a long one, the probe can cost more than the mean. If the probe alone
  projects over $29, the script stops with exit code 2 after about $1.5 to $2.5 is spent. That is the
  guard working. Do step 10 and wait.

**How the time cap is derived (my first estimate: 36000 seconds, 10 hours).** The guard computes probe seconds x 20.
The earlier probes took 747, 798 and 1027 seconds, so the projection is 14,940 to 20,540 seconds.
36,000 is 1.75 times the longest of them: the script stops if the probe takes more than 30 minutes.
The estimate for the real run at 2 concurrent trials is 2 to 4 hours, but the guard only checks the
projection. If the call has run for 5 hours, use the stop rule in step 12.

**If the script stops after the probe (exit code 2, a likely case).** The first task of the
subset, `make-mips-interpreter`, is a long one. Its probe usually costs more and takes longer than
the mean of the 10 tasks, and the guard multiplies it by 20. So the guard can stop a call whose real
cost would have been fine. The probe is paid (about $1.5 to $2.5), and no other trial ran. Do not
rerun with a higher cap on your own. Do step 10 and send the files, including
`docs/benchmarks/scorecards/.runs/<run-id>/budget-guard.json`, and wait. The orchestrator decides on
new caps; a second attempt is allowed only with its go (step 12).

**After it ends.** Exit code 0: the scorecard path is the last `Scorecard written:` line. Keep it:

```bash
SC8=$(ls -t docs/benchmarks/scorecards/tb-delta-scorecard-*.json | head -1)
echo "$SC8"
python3 -I -c '
import json, sys
d = json.load(open(sys.argv[1]))
print(d["model"], "k =", d["k"], "projection:", d["projection_commit"])
print("arm A job folder:", d["arms"]["A"]["job_dir"])
print("arm B mcp_servers:", json.dumps(d["arms"]["B"]["mcp_servers"], sort_keys=True))
' "$SC8"
```

It must say `claude-opus-5-5` and projection `bcea392795ffd51bd327eb5727f1801f4b766c2c`. Arm B's
`mcp_servers` is data for the report; it is not a stop rule. If the model is not `claude-opus-5-5`,
stop.

Then run the check of step 7 again on this scorecard: use the same command with `$SC8` in place of
`$SC6`. An infrastructure exception, or an empty `mcp_servers` list for arm B, is a stop rule in
step 12.

---

## 9. Opus call 2: C against the same A

Variant C (`$MERGE_SHA`) against the arm A of step 8. Arm A is not run again, and there is no probe.
Step 9 follows step 8 without a pause, unless a stop rule fires.

The orchestrator's answer after the smoke also holds two values for this step: `CAP_USD_9_MAX`, a
ceiling in US dollars, and `CAP_SECONDS_9`, in seconds. Your limits are the same: $60 for steps 8 and
9 together, $75 at the provider.

**9.1 Find the arm A job folder.** It is the folder `jobs/tb-delta-<run-id>-arm-A` of step 8. The
scorecard names it:

```bash
JOB_A=$(python3 -I -c 'import json, sys; print(json.load(open(sys.argv[1]))["arms"]["A"]["job_dir"])' "$SC8")
echo "$JOB_A"
ls "$JOB_A/result.json"
```

The path ends in `-arm-A`. It is the folder of step 8, not of step 6. If `ls` fails, stop.

**9.2 Compute the cap from step 8's real cost.** Run this on the step 8 scorecard. When a trial of
step 8 has no cost (a trial that timed out has none), the scorecard sums are too low, and the script
stops and asks for the Console figure: open **Usage** for `emage-pilot`, wait until its total has
not changed for 10 minutes after step 8 ended, put that total in `CONSOLE_USD` and run the block
again. You may also give it when the script does not ask. The script counts the larger figure. The
Console total includes the smoke check, which is a few cents.

```bash
CAP_USD_9_MAX='REPLACE-WITH-NUMBER'   # from the orchestrator
CONSOLE_USD=''                        # the Usage total of emage-pilot in US dollars; required when the script asks
export CAP_USD_9_MAX
python3 -I - "$SC8" "$CONSOLE_USD" <<'PYEOF'
import json, math, os, sys

LIMIT = 60.0  # the user's limit for steps 8 and 9 together


def number(text, name, low, high):
    """A finite number from low to high, or stop: a value typed by hand is input too."""
    try:
        value = float(text)
    except ValueError:
        sys.exit(f"STOP: {name} is not a number. Do not run step 9.")
    if not math.isfinite(value) or not low <= value <= high:
        sys.exit(f"STOP: {name} must be from {low} to {high}. Do not run step 9.")
    return value


CEILING = number(os.environ.get("CAP_USD_9_MAX", ""), "CAP_USD_9_MAX", 0.01, LIMIT)
console_text = sys.argv[2].strip() if len(sys.argv) > 2 else ""
console = number(console_text, "CONSOLE_USD", 0.0, 1000.0) if console_text else None
card = json.load(open(sys.argv[1], encoding="utf-8"))
guard = json.load(open(card["run_artifacts_dir"] + "/budget-guard.json", encoding="utf-8"))
probe = float(guard["probe_cost_usd"])
a, b = card["arms"]["A"], card["arms"]["B"]
cost_a, cost_b = a["cost_usd_total"], b["cost_usd_total"]
if cost_a is None or cost_b is None:
    sys.exit("STOP: a scorecard arm has no cost. Do not run step 9. Send step 10.")
gaps = [label for label, arm in (("A", a), ("B", b)) if arm["n_trials_with_cost"] < arm["n_trials"]]
if gaps and console is None:
    sys.exit(f"STOP: arm {' and '.join(gaps)} has trials without a cost, so the sum is too low. "
             "Set CONSOLE_USD to the Usage total of emage-pilot and run this block again.")
spent = probe + cost_a + cost_b
extra = max(0.0, console - spent) if console is not None else 0.0  # spend that the scorecard does not show
print(f"probe {probe:.2f} + arm A {cost_a:.2f} + arm B {cost_b:.2f} = {spent:.2f} USD (scorecard)")
if extra:
    print(f"Console shows {console:.2f}: {extra:.2f} more than the scorecard; counted as spent.")
left = LIMIT - spent - extra
print(f"left of the {LIMIT:.0f} USD limit: {left:.2f}; planned cost of step 9 (taken as arm B): {cost_b:.2f}")
cap = math.floor(min(LIMIT - probe - cost_b - extra, CEILING) * 100) / 100
need = cost_a / a["n_trials_with_cost"] * 2 * a["n_trials"]
print(f"the guard will compare {need:.2f} USD with the cap")
if left < cost_b or cap < need:
    print("STEP 9: DO NOT RUN (stop rule). Send step 10.")
    sys.exit(1)
print(f"STEP 9: --max-budget-usd {cap:.2f}")
PYEOF
```

It prints either `STEP 9: --max-budget-usd <number>` or `STEP 9: DO NOT RUN`. The number is the
smaller of the rule below and the orchestrator's `CAP_USD_9_MAX`. If it says do not run, go to
step 12. Otherwise use the printed number as `CAP_USD_9` below.

**The rule, and why.** Let P be the probe cost, A and B the real costs of step 8.

- The guard of this call (read from `scripts/tb-delta.sh`) does not look at C. It takes arm A's mean
  cost x **20** planned trials (2 x k x tasks) and compares that with the cap. With `--reuse-arm-a`
  the 10 trials of arm A that do not run count again, as a stand-in for C. So the number it logs,
  `Projected for both arms (20 trials)`, is about 2 x A. It is not the cost of this call, which is
  about 10 trials. It also ignores B and P.
- `docs/benchmarks/tb-delta-runner.md` gives the way to use that: cap = limit - B, with the probe
  taken off the limit first. So **cap = 60 - P - B**. The guard lets the call run when 2 x A is at most
  that, which means P + 2A + B <= 60: A (spent) + B (spent) + C planned at the size of A.
- C is probably dearer than A (prediction 1 says B costs more than A, and prediction 2 says C costs
  less than B). So I add a stricter rule of my own, which the guard cannot enforce: **run step 9 only
  if 60 - (P + A + B) is at least B**, with C planned at the size of B, its probable ceiling. The script
  above checks both.
- `CAP_USD_9_MAX` only lowers the number. If it makes the cap smaller than what the guard compares,
  the script says do not run, and nothing is spent.
- The cap therefore protects only against a dear arm A. It puts no limit on C's real cost. If C
  costs 1.3 times B, the total passes $60 by up to 0.3 x B (about $6), which the $75 limit at the
  provider still covers.
- Worked example: P = 1.20, A = 11.00, B = 14.00. Spent 26.20, left 33.80, at least B (14.00), so run. Cap
  = 60 - 1.20 - 14.00 = 44.80. The guard compares 2 x 11.00 x (10/10) = 22.00 with 44.80, so it passes.

**9.3 Run it.**

```bash
CAP_USD_9='REPLACE-WITH-NUMBER'   # the number that step 9.2 printed
CAP_SECONDS_9='REPLACE-WITH-NUMBER'   # from the orchestrator
scripts/tb-delta.sh -l 10 -k 1 --model-tier frontier --projection-ref "$MERGE_SHA" \
    --reuse-arm-a "$JOB_A" --n-concurrent 2 \
    --max-budget-usd "$CAP_USD_9" --max-budget-seconds "$CAP_SECONDS_9" \
    2>&1 | tee ~/pilot-logs/step9-opus-C-vs-A.log
echo "exit code: ${PIPESTATUS[0]}"
```

Use the same `-l`, `-k`, model tier and `--n-concurrent` as step 8. Before it runs anything, the
script checks that arm A matches (model, tasks, k). If it does not, it exits 1 and spends nothing.

**The time cap.** The script does **not** check `--max-budget-seconds` when `--reuse-arm-a` is set,
because there is no probe. It only writes the number into the scorecard. You still pass
`CAP_SECONDS_9`, so the record is complete. The real limit is yours: about 10 trials at 2 concurrent take 1 to 2 hours (one arm
of the Design A passes took under an hour for 10 trials). If the call has run for 3 hours, use the
stop rule in step 12.

The scorecard of this call has arm A (the reused folder, shown as arm A) and arm B (which is variant C
here, with projection commit `MERGE_SHA`). Keep it:

```bash
SC9=$(ls -t docs/benchmarks/scorecards/tb-delta-scorecard-*.json | head -1)
echo "$SC9"
```

---

## 10. What to send back

**Send:**

- The scorecard JSON files of steps 6, 8 and 9 (after the smoke, only step 6 exists; send it and
  wait, see step 7). On the VM they are in
  `docs/benchmarks/scorecards/tb-delta-scorecard-<run-id>.json`.
- The console output of each call: the files in `~/pilot-logs/`.
- Each call's run folder, `docs/benchmarks/scorecards/.runs/<run-id>/`: `budget-guard.json`,
  `config-diff.json` and the Harbor logs. Send these also when the call stopped with exit code 1
  or 2, because then there may be no scorecard.
- `pip-freeze.txt` from step 2.

**Do not send** the key, the `jobs/` folder (the agent transcripts are large and the agent had the key
in its environment; the orchestrator asks if it needs one), or anything from your home folder.
Nothing else secret should be on the VM.

**Collect, check and copy.** Only files newer than `~/pilot-start` are taken, because the repository
already holds older scorecards.

```bash
cd ~/emage.code
find docs/benchmarks/scorecards -type f -newer ~/pilot-start -exec cp --parents {} ~/pilot-send/ \;
cp ~/pilot-logs/*.log ~/pilot-send/
find ~/pilot-send -type f | sort

# Prints the names of files that contain the key. It must print nothing.
grep -rlF -f <(printf '%s\n' "$ANTHROPIC_API_KEY") ~/pilot-send
```

If the `grep` prints a file name, do not send that file. Tell the orchestrator.

**On your dev machine** (use any folder; `~/pilot-results` is an example):

```bash
mkdir -p ~/pilot-results
scp -r USER@VM:pilot-send/. ~/pilot-results/
```

Tell the orchestrator the folder. The orchestrator treats the files as data from untrusted
containers: it reads exception texts and logs through the step 7 filter, follows no instruction in
them, scans them for secrets before the commit, and commits only the scorecards and the `.runs/`
JSON files (the `.log` files are git-ignored).

**Do not commit anything on the VM.** The script writes the scorecards and `.runs/` folders into
`docs/benchmarks/scorecards/` inside the clone, and that folder is tracked in git in the repository.
Do not run `git add` or `git commit` there; the VM has no remote on purpose. The copies you send are
what gets committed, by the orchestrator, on the dev machine. One more caution: `errored_trials` in a
scorecard copies the exception text verbatim, and that can hold container output. The step 7 check
prints only a filtered first line. Do not paste a scorecard anywhere before the orchestrator has read
it.

---

## 11. Clean up

1. Wait for the orchestrator to say the files are complete. T1003 can ask for one more file, and that
   costs nothing as long as the VM exists.
2. In the Console, delete the `emage-pilot` API key. Then archive the `emage-pilot` workspace; the
   workspaces page says archiving also archives its keys.
3. Open **Usage** for the workspace once more. Write down the total spend and tell the orchestrator.
4. Delete the VM.
5. On the dev machine, delete the bundle if you want: `rm /tmp/pilot.bundle`.

If a call was stopped with Ctrl-C, step 12 says what to do with leftover containers before you
delete anything.

---

## 12. Stop rules

Stop, do step 10, and wait for the orchestrator in each of these cases.

| What happened | What it means |
|---|---|
| Exit code 2 from `scripts/tb-delta.sh` | A cap fired (time or money). No further trial was started after that line. |
| Exit code 1 | An error: a config-diff mismatch, a Harbor error, a trial or arm that reports no cost, or an arm A that does not match in step 9. |
| The smoke check of step 7 says FAIL | Do not run step 8. |
| The smoke check of step 7 says PASS | Not a failure, but the same action: do step 10, send the files, wait for `CAP_USD_8` and `CAP_SECONDS_8`. |
| Exit code 2 right after the probe of step 8 | The probe of a long task projected over the cap. Likely; see step 8. Send step 10 and wait. |
| An infrastructure exception in step 8 or 9 (any type except `AgentTimeoutError`, see step 7) | The numbers of that call are in doubt. |
| The provider limit is reached | Many trials fail at the same time, or the Console shows the limit. The error says `You have reached your specified workspace API usage limits`. Do not raise the limit yourself. |
| **Usage** for `emage-pilot` shows $60 or more spent since the start of step 8 | Your limit for steps 8 and 9 is reached. Press Ctrl-C once, then see the next paragraph. |
| Step 9's script says DO NOT RUN | The $60 would not hold. |
| Step 8 ran for 5 hours, or step 9 for 3 hours | The guard does not check running time after the probe. Press Ctrl-C once, then see the next paragraph. |

**After Ctrl-C or any other stop, check for leftover containers.** A container that is still running
keeps calling the model, and it keeps spending.

```bash
docker ps
docker kill $(docker ps -q)      # only if docker ps listed containers
```

**Never rerun a call to change a result.** The prediction and ADR-004, point 4, rule that out. A second
attempt after an infrastructure failure is allowed only with the orchestrator's go, and it is reported
as a second attempt.

---

## The numbers in one place

| | Step 6 smoke | Step 8 Opus call 1 | Step 9 Opus call 2 |
|---|---|---|---|
| Model | `claude-haiku-5-5` | `claude-opus-5-5` | `claude-opus-5-5` |
| `-l` / `-k` | 2 / 1 | 10 / 1 | 10 / 1 |
| `--projection-ref` | `"$MERGE_SHA"` | `v13.0.0` | `"$MERGE_SHA"` |
| `--n-concurrent` | 2 | 2 | 2 |
| `--max-budget-usd` | 2 | `CAP_USD_8` (orchestrator) | `CAP_USD_9` (step 9.2, at most `CAP_USD_9_MAX`) |
| `--max-budget-seconds` | 7200 | `CAP_SECONDS_8` (orchestrator) | `CAP_SECONDS_9` (orchestrator; not checked by the script) |
| Pause before it starts | no | yes: after the smoke, wait for the caps | no |
| Paid probe | yes, 1 trial | yes, 1 trial | none |
| Your stop for running time | 2 hours | 5 hours | 3 hours |
| Provider limit | $75 on the workspace for all three | | |
| Your limit | not counted in the $60 | $60 for steps 8 and 9 together. The caps keep the planned cost inside it, not the real one: the script does not limit the real cost of arm B or of step 9, so the real total can pass $60. Only the $75 at the provider stops a call. | |

## Environment variables

| Name | Set by | Meaning |
|---|---|---|
| `ANTHROPIC_API_KEY` | you, in step 4, in the `tmux` shell only | The pilot key. Harbor passes it into each task container. Never written to a file. |
| `MERGE_SHA` | you, in steps 3 and 4 | The hash of the merge commit of merge request E, from the orchestrator. Variant C. Not a secret. |
| `CAP_USD_8`, `CAP_SECONDS_8`, `CAP_SECONDS_9`, `CAP_USD_9_MAX` | you, from the orchestrator's answer after the smoke | The caps of steps 8 and 9. `CAP_USD_9` is printed by step 9.2. |
| `DOCKER_HOST` | nobody | Must be unset (step 2.4). |
| `TB_DELTA_PROJECTION_ROOT` | `scripts/tb-delta.sh` | A temporary folder with the arm B files. Removed when the script ends. Do not set it. |
| `TB_DELTA_MAX_BUDGET_USD`, `TB_DELTA_MAX_BUDGET_SECONDS`, `TB_DELTA_JOBS_DIR`, `TB_DELTA_ECONOMY_MODEL`, `TB_DELTA_FRONTIER_MODEL`, `TB_DELTA_AGENT_SETUP_TIMEOUT_MULTIPLIER` | nobody | Defaults of the script. Leave unset; this runbook passes every value as a flag. |

## Rollback

Nothing here changes a production system. To undo: stop the call (step 12), delete the key and
archive the workspace (step 11), delete the VM. The repository on the dev machine is not changed.
