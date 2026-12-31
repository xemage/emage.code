# `scripts/tb-delta.sh` — two-arm Terminal-Bench delta runner + budget guard

**Refs:** T419 (primary), T408 (budget guard, implemented alongside per plan-035's own
sequencing note), T992 (repair of what arm B uploads, cost first, money cap; see "T992 repair"
below). Based on `docs/plans/plan-035-roadmap-v7-ground-up.md` §2.2.1, `docs/benchmarks/tb-subset.json`
(T418, frozen), `docs/checkpoints/checkpoint-017-t417-harbor-oracle-smoke-complete.md`.

This document is the load-bearing audit trail for T419's non-negotiable acceptance criterion:
*"the two arms must differ ONLY in whether the emage.code projection is applied — nothing
else."* A future reader who wants to verify that claim without re-deriving the research should
be able to do so from this file alone, plus `scripts/tb-delta.sh` and `scripts/tb_delta_agent.py`.

## What the two arms are

| | Arm A (control) | Arm B (treatment) |
|---|---|---|
| Harbor `--agent` value | `claude-code` (Harbor built-in, unmodified) | `scripts.tb_delta_agent:EmageCodeClaudeCode` (custom import path) |
| Model | same (`-m`, shared flag array) | same |
| Dataset / task selection / timeouts / resources / `-k` | same (shared flag array) | same |
| Workspace | bare task container | what emage.code installs (`.claude/`, `.mcp.json`, `AGENTS.md`, `CLAUDE.md`), taken from one commit, copied into `/app` before the agent runs (T992; before T992 only `.claude/` and `.mcp.json`, from the working tree) |

`score(B) − score(A)` is intended to isolate emage.code's contribution, per plan-035 §2.2.1.

## The mechanism: why a custom agent subclass, not Harbor's `--skill`/`--mcp-config` flags

Harbor 0.21.0 (the version installed and verified working in this repo per T417/T418) does
expose two supported, CLI-level mechanisms for injecting external content into the stock
`claude-code` agent without subclassing anything:

- `--skill`/`--skills <path>` — resolves local directories (or git sources) containing
  `SKILL.md` files, uploads them via `BaseEnvironment.upload_dir` to `/harbor/skills` inside the
  container, and the built-in `ClaudeCode` agent's own `setup()` copies them into
  `$CLAUDE_CONFIG_DIR/skills/` (`harbor/agents/installed/claude_code.py`,
  `_build_register_skills_command`).
- `--mcp-config <path>` — accepts a Claude-style `.mcp.json` and writes it to
  `$CLAUDE_CONFIG_DIR/.claude.json` as user-scoped MCP servers (same file,
  `_build_register_mcp_servers_command`).

Both were considered and would have worked for exactly two of the projection's five parts
(Claude Code Skills, MCP servers). Neither, nor anything else in Harbor's CLI surface
(confirmed by reading the full `harbor run --help` option tree and the installed
`harbor.cli.jobs` module), has a mechanism for injecting **project-scoped** Claude Code
features: subagents (`.claude/agents/*.md`), slash commands (`.claude/commands/*.md`), or
path-scoped rules (`.claude/rules/*.md`). Those are discovered by the `claude` CLI itself from
the task workspace directory (Terminal-Bench's `WORKDIR /app`, confirmed for every task
Dockerfile in the local cache, e.g.
`~/.cache/harbor/tasks/packages/terminal-bench/*/environment/Dockerfile`), not from
`$CLAUDE_CONFIG_DIR` (which Harbor's `ClaudeCode.run()` redirects to a logs-capturing path
anyway, unrelated to project-scoped discovery).

Harbor's own documented mechanism for this case — cited by plan-035 §2.2.1 itself — is agent
subclassing: *"Custom agents subclass `BaseInstalledAgent` or `BaseAgent`, or are passed via
`--agent-import-path` / `--agent module.path:ClassName`."* This was verified directly against
the installed Harbor 0.21.0 source (not assumed from training data, mirroring T417's own
research practice), specifically:

- `harbor/agents/base.py::BaseAgent` — the abstract base every agent (built-in or custom)
  implements (`setup()`, `run()`).
- `harbor/agents/installed/base.py::BaseInstalledAgent` — the base `ClaudeCode` itself extends;
  its `setup()` runs `install()` then returns, and is a normal Python method any subclass can
  extend with `super().setup(environment)` plus its own logic.
- `harbor/agents/installed/claude_code.py::ClaudeCode` — the actual stock `claude-code` agent;
  its `run()` (the real `claude --print --output-format=stream-json ...` invocation, CLI flags,
  model resolution, env-var handling) is untouched by our subclass.
- `harbor/environments/base.py::BaseEnvironment.upload_dir` / `upload_file` — the primitive
  Harbor's own skill-injection path uses internally
  (`harbor/trial/trial.py::_upload_injected_skills`); available to any agent's `setup()`, not
  gated behind the skill-injection CLI flow.

`scripts/tb_delta_agent.py::EmageCodeClaudeCode` is a **single-method override**:
`setup()` calls `super().setup(environment)` (unchanged install/version-detection behavior),
then `environment.upload_dir(<projection>/.claude, "/app/.claude")` and
`environment.upload_file(...)` for `.mcp.json`, `AGENTS.md` and `CLAUDE.md` into `/app/`.
`<projection>` is the folder named by `TB_DELTA_PROJECTION_ROOT` (T992, see below), not the
repository checkout. `run()` is not overridden at all
— it is inherited byte-for-byte from `ClaudeCode`. The task's own `environment/Dockerfile` is
never read or modified by this module; only files are added to the workspace *after* the
container is already built from the task's own unmodified image.

This design has a useful property for the config-diff proof (below): the *only* CLI-visible
difference between the two arms' `harbor run` invocations is the `--agent` value itself.

## The config-diff proof (criterion 2)

`scripts/tb-delta.sh` runs `harbor run ... --print-config` for both arms with **the same shared
flag array** (`COMMON_FLAGS`, built once, used verbatim for both arms except `-a`), then
flattens both resulting JSON documents and diffs every field. The only field allowed to differ
is `agents[0].name` (`claude-code` vs. the custom import path) — anything else is treated as a
runner defect and the script aborts loudly (exit 1) before touching Docker.

This runs on **every invocation**, including a `--config-only` mode that performs step 2 and
exits without running Docker at all (no cost, useful for CI/dry-run verification):

```
$ scripts/tb-delta.sh --config-only -l 1
...
{
  "clean": true,
  "all_diffs": [
    {
      "field": "agents[0].name",
      "arm_a": "claude-code",
      "arm_b": "scripts.tb_delta_agent:EmageCodeClaudeCode"
    }
  ],
  "unexpected_diffs": [],
  ...
}
```

The diff artifact is also written to `docs/benchmarks/scorecards/.runs/<run-id>/config-diff.json`
on every real run, alongside the raw `--print-config` dumps for both arms
(`config-arm-a.json`, `config-arm-b.json`) — an independent reviewer can re-run
`--config-only` at any time and get the identical result without needing to trust this
document's prose claim.

**Open finding, noted rather than hidden:** `harbor run --print-config` only prints
explicitly-set, non-default fields (confirmed empirically — a minimal invocation prints only
`agents` and `datasets`, not the full resolved `JobConfig` including every timeout/resource
default). Because `scripts/tb-delta.sh` builds `COMMON_FLAGS` once and passes it verbatim to
both arms, every field either arm sets explicitly is guaranteed identical by construction, not
merely by the diff catching a mismatch after the fact — the diff is a second, independent check
on top of that construction, not the sole guarantee.

## Open finding: no `--seed` flag

Harbor 0.21.0's `harbor run` CLI has no `--seed`/`-s` option — confirmed by reading the full
`harbor run --help` option tree (all six panels: Config, Job Settings, Agent, Environment,
Verifier, Dataset/Integrations/Harbor Hub). Plan-035 §2.2.1's arm table lists "Seed, `-k`,
concurrency" as a same-across-arms dimension; `-k` and concurrency (`-n`) are real, controllable
flags and are set identically for both arms via `COMMON_FLAGS`. Seed is not independently
controllable in this Harbor version, so it cannot differ *or* be forced identical by this
script's design — it is whatever Harbor/the underlying model API do by default, applied equally
to both arms since neither arm's invocation sets one. Classified `type: unclear_requirements`,
`severity: minor` per task-T419.md's Blocker Protocol — reported here, not treated as a runner
defect, since there is no flag to omit or misuse.

## Model selection (T408)

`claude-code`'s model is set via `-m <name>`, which `ClaudeCode.run()` resolves into
`ANTHROPIC_MODEL` (confirmed in `harbor/agents/installed/claude_code.py::run()` — the agent
strips a `provider/` prefix if present and passes the bare model id to the `claude` CLI's
environment). `scripts/tb-delta.sh` defaults to an **economy** model for iteration and requires
an explicit `--model-tier frontier` (or `--model <name>`) to opt into a frontier model, per
T408's acceptance criteria:

| Tier | Default model | Override |
|---|---|---|
| `economy` (default) | `claude-haiku-5-5` (env override: `TB_DELTA_ECONOMY_MODEL`) | `--model <name>` |
| `frontier` (explicit opt-in via `--model-tier frontier`) | `claude-opus-5-5` (env override: `TB_DELTA_FRONTIER_MODEL`) | `--model <name>` |

**T992 (2026-12-20):** the defaults above replace `claude-haiku-4-5-20251001` and
`claude-sonnet-4-5-20250929`, which were outdated. The next paragraph is the history of the
earlier default and is kept as it was written. Check the live model catalog before a paid run;
the two ids were not checked against it by T992 (no API call).

**Correction (2026-08-13, re-verification pass):** the economy default originally shipped in this
task as `claude-3-5-haiku-20241022`. A real end-to-end smoke test against that default failed
*both* arms' single trial with `NonZeroAgentExitCodeError` (`api_error_status: 404`, *"There's an
issue with the selected model (claude-3-5-haiku-20241022). It may not exist or you may not have
access to it."*) — an infrastructure defect, not a task-level failure. Independently confirmed via
`GET https://api.anthropic.com/v1/models` (`anthropic-version: 2023-06-01`, the host's own working
`ANTHROPIC_API_KEY` — ruling out a key problem) that `claude-3-5-haiku-20241022` is absent from
the live model catalog entirely; no `claude-3-5-haiku-*` id is listed at all. The catalog at
re-verification time was: `claude-opus-5`, `claude-sonnet-5`, `claude-fable-5`, `claude-opus-4-8`,
`claude-opus-4-7`, `claude-sonnet-4-6`, `claude-opus-4-6`, `claude-opus-4-5-20251101`,
`claude-haiku-4-5-20251001`, `claude-sonnet-4-5-20250929`. `claude-haiku-4-5-20251001` ("Claude
Haiku 4.5") is the cheapest/economy-tier model actually present and is now the default.
`claude-sonnet-4-5-20250929` (the frontier default) was already present in the catalog and
required no change. Re-check `GET /v1/models` before assuming this stays correct indefinitely —
model catalogs change over time.

Frontier-tier, full-subset (`k>=3`, all 25 tasks) release-baseline runs are **T407's job, not
this script's** — see task-T419.md's scope boundary. `tb-delta.sh` can be pointed at the
frontier tier for a small run, but nothing about this script schedules or authorizes a T407-scale
measurement.

## Budget guard (T408)

`scripts/tb-delta.sh` runs a **real** pre-flight probe before committing to the full plan:

1. Arm A's first task (or the task named by `--probe-task`, see below), `-k 1`, `-n 1` (i.e. exactly one real trial) — this is "a small number of
   completed task-runs" per task-T408.md, not a simulation.
2. Measures its actual wall-clock elapsed time.
3. Extrapolates: `projected_total = probe_elapsed + probe_elapsed * (total_trials_planned - 1)`,
   where `total_trials_planned = 2 (arms) * k * n_tasks`.
4. If `projected_total > --max-budget-seconds` (default 1800s / 30 min, env override
   `TB_DELTA_MAX_BUDGET_SECONDS`), the script **aborts immediately** (exit code 2) — Arm A's
   remaining trials and all of Arm B never run. If not, the script runs Arm A and, if the money
   check after it passes, Arm B.

**Money cap (T992, `--max-budget-usd N`, default 60, env `TB_DELTA_MAX_BUDGET_USD`).** The time
cap above says nothing about cost, so a second cap was added, in two places:

1. After the probe: probe cost (summed `agent_result.cost_usd`) x planned trials
   (`2 * k * n_tasks`). Over the cap: exit code 2, as for the time cap. The result is in the
   `probe_cost_usd`, `projected_total_usd`, `aborted_by_time` and `aborted_by_usd` fields of
   `budget-guard.json`.
2. After arm A (also with `--reuse-arm-a`): cost of arm A divided by the number of its trials
   that have a cost, times the planned trials of both arms (`2 * k * n_tasks`); with every trial
   priced this is cost of A x 2. A sum with missing numbers would be too low, so when at least
   one trial of arm A has no cost the script logs how many and projects from the others. Over
   the cap: exit code 2, and arm B does not run.

If the probe, or arm A, reports no cost at all (`cost_usd` null, 0 or not valid in every trial), the script
stops with exit code 1 and says so, because the cap cannot be checked. `--skip-guard` skips the
probe only; the check after arm A still runs.

**What the cap does not cover.** It is a check between runs, not a limit inside a run:

- The probe is paid before the first check, arm A before the second. With `--skip-guard` all of
  arm A is paid before any check.
- Arm B is planned at the cost of arm A, and its real cost is not checked. In the smoke test
  below B cost 3.8 times A.
- The cost of the probe itself is not part of either projection.
- A trial without a cost, for example after a timeout, is planned at the mean of the others. Such
  trials can be the expensive ones.
- The cost is the figure that Claude Code reports in a log the container can write to. It is not
  the bill.
- `--max-budget-seconds` is checked only after the probe, so not with `--reuse-arm-a` or
  `--skip-guard`.

A real limit is a spending limit at the provider, on a key used only for this run.

**The probe task (T1011, `--probe-task NAME`).** The probe always costs the first task times the
planned trials. In the pilot of plan-239 an expensive first task made the first money
check stop a run that would have been affordable. `--probe-task NAME` runs another task of the run as the probe.

- `NAME` must be one of the tasks of the run (`-t` or the first `-l` of the subset); otherwise the
  script exits 1 before harbor is called and before anything is spent. It must be a plain name
  (letters, digits, `.`, `_`, `-`). With `--config-only` it is checked too.
- The set and the order of the tasks do not change; arm A, arm B and the scorecard run the same
  tasks as without the option. Only the probe trial differs; `budget-guard.json` records it as
  `probe_task`. Default: the first task, as before.
- It is refused (exit 1) with `--reuse-arm-a` and with `--skip-guard`: no probe runs there.
- **A cheap probe makes the first money check weak.** The projection is the probe cost times the
  planned trials; with a probe cheaper than the typical task it passes a run that costs far more
  (a trial that ends after a refusal, like `crack-7z-hash` in the pilot, costs a few cents).
  Choose a probe of about the typical cost. What remains is the check after arm A (it uses the real cost
  of A) and the spending limit at the provider; the second check does not stop arm A, which is already
  paid.
- Test runs: the environment variable `TB_DELTA_SCORECARD_DIR` moves the scorecard and `.runs/`
  folder (default `docs/benchmarks/scorecards`).

The numbers are checked first: `--max-budget-usd` must be a number greater than 0 (`60`, `12.5`),
`--max-budget-seconds`, `-k`, `-l` and `--n-concurrent` whole numbers of at least 1; the
environment variables `TB_DELTA_MAX_BUDGET_USD` and `TB_DELTA_MAX_BUDGET_SECONDS` too. Anything
else (`60USD`, `abc`) exits with code 1 before harbor is looked for; an unchecked value would
make `awk` compare strings and the cap would not stop anything.

The extrapolation is intentionally crude (linear scaling from a single real data point) — this
is a stop between runs for a shared host, not a statistical estimator. The full projection
(probe task, elapsed seconds, trials planned/remaining, cap, and the abort decision) is written
to `docs/benchmarks/scorecards/.runs/<run-id>/budget-guard.json` when the probe has run and reported a cost, whether or
not the guard aborts.

### Demonstrated abort (criterion 3)

Run with an artificially low cap (fresh reproduction, 2026-08-13, RUN_ID `20260813T193832Z`, using
the corrected economy model above):

```
$ scripts/tb-delta.sh -k 1 -t overfull-hbox --max-budget-seconds 5
...
[tb-delta 19:38:33] Budget guard: running Arm A's first task as a real probe (1 task, k=1)...
[tb-delta 19:51:00] Probe elapsed: 747s. Projected total (extrapolated): 1494s. Cap: 5s.

BUDGET GUARD ABORT (T408): projected total 1494s exceeds
the 5s cap after extrapolating from a real
747s probe run. Aborting before running the rest of the
plan (Arm A's remaining trials and all of Arm B never ran). See
.../docs/benchmarks/scorecards/.runs/20260813T193832Z/budget-guard.json for the full projection.
$ echo $?
2
```

`docs/benchmarks/scorecards/.runs/20260813T193832Z/budget-guard.json` (written by this
invocation) confirms the same numbers on disk:

```json
{
  "probe_elapsed_seconds": 747,
  "probe_task": "overfull-hbox",
  "total_trials_planned": 2,
  "remaining_trials_after_probe": 1,
  "projected_total_seconds": 1494,
  "max_budget_seconds": 5,
  "aborted": true
}
```

The probe executed for real — a genuine `overfull-hbox` trial that ran the agent to completion
(747s wall-clock, `verifier_result.rewards.reward: 0.0`, `exception_info: null` — the task simply
didn't pass on its own merits, not an infra error); the guard then correctly computed a 1494s
projection against the artificial 5s cap and aborted (exit code 2) — Arm A's "full" run and all of
Arm B's run never started. This is real, not simulated: no `result.json` / scorecard was produced
for this RUN_ID (only `docs/benchmarks/scorecards/tb-delta-scorecard-20260813T190348Z.json`
exists, from the separate successful smoke-test run below — none for `20260813T193832Z`), and
`jobs/tb-delta-20260813T193832Z-probe/` on disk contains exactly one trial directory
(`overfull-hbox__KdSYvxJ`), not the full two-trial plan.

(An earlier, no-longer-current version of this section described a prior abort attempt at
`15:20–15:26 UTC` with a 385s probe. That run predated the economy-model fix above and its
on-disk artifacts did not survive an interrupted session — it is not used as evidence here. The
transcript above is a fresh, independently-verified reproduction against the corrected default.)

## Real smoke test (criterion 5)

A cheap, real, non-simulated smoke test (`-k 1 -t overfull-hbox`, default `--max-budget-seconds
1800`, `--skip-guard` to avoid a redundant third probe trial of the same task — the guard itself
is demonstrated separately above) completed successfully end-to-end on 2026-08-13, RUN_ID
`20260813T190348Z`:

| Arm | Agent | Trial | Reward | Elapsed | Cost (USD) | Infra error? |
|---|---|---|---|---|---|---|
| A (control) | `claude-code` | `overfull-hbox__SkpSnkR` | 1.0 | 753.6s | 0.257 | none |
| B (treatment) | `scripts.tb_delta_agent:EmageCodeClaudeCode` | `overfull-hbox__4e84c4R` | 0.0 | 1181.9s | 0.981 | none |

Both trials' `result.json` show `exception_info: null`; both agent transcripts end with a
`"subtype":"success"` system event and `"permission_denials":[]`. Arm B's reward of 0.0 is a
legitimate Terminal-Bench task-level outcome (the agent did not solve `overfull-hbox`
correctly under the emage.code projection on this single k=1 trial) — not an infrastructure
failure, and not itself evidence of anything at k=1 (see the scorecard's own `delta.note` and
`spread.note` on why a single-trial delta/spread is not a result to interpret; that is T407's
job at k>=3). The full scorecard is at
`docs/benchmarks/scorecards/tb-delta-scorecard-20260813T190348Z.json`.

**Arm B's `.claude/settings.json` trust warning, checked directly (historical; since T992 the user's `settings.json` is no longer uploaded, so this warning is not expected any more):** Arm B's agent transcript
(`jobs/tb-delta-20260813T190348Z-arm-B/overfull-hbox__4e84c4R/agent/claude-code.txt`) does emit
*"Ignoring 36 permissions.allow entries from .claude/settings.json: this workspace has not been
trusted..."* once, at session init. Checked whether this actually blocked anything: the same
transcript's terminal event is `"subtype":"success"` and `"permission_denials":[]` throughout —
`--permission-mode=bypassPermissions` (set on every `harbor run` invocation via `COMMON_FLAGS`,
confirmed in the exception traceback's own command line) grants tool use unconditionally at the
CLI level regardless of the untrusted-workspace state, so the ignored allow-list entries are
redundant with, not blocking relative to, the bypass flag. This warning is confirmed **benign**:
informational only, does not block Arm B's agent from doing real work (1181.9s of real tool use
producing a real, non-zero-cost trial).

## Operational finding: agent-setup timeouts under host contention (historical)

An earlier, interrupted validation session recorded an `AgentSetupTimeoutError` on this host —
Harbor's default 360s agent-setup timeout was reportedly insufficient for the `claude` CLI's
fresh `npm`/`curl` install (`ClaudeCode.install()`) to complete inside the container under host
contention (see `docs/benchmarks/environment.md` for this host's documented resource-contention
history — the same host T417 hit a Docker-daemon-unreachable blocker on). This did **not**
reproduce during the fresh re-verification runs above: all three real trials (the smoke test's
two arms and the abort demo's probe) completed their agent setup and ran to real completion
without hitting this timeout. This is **unrelated to the projection or to which arm is running**
either way — both arms install the `claude` CLI identically (Arm B's `install()` is inherited,
untouched) — so it remains a host/timeout tuning finding, not a threat to the config-diff proof.

`scripts/tb-delta.sh` still sets `--agent-setup-timeout-multiplier 3.0` by default (env override:
`TB_DELTA_AGENT_SETUP_TIMEOUT_MULTIPLIER`), applied identically to both arms via
`COMMON_FLAGS`/`PROBE_COMMON_FLAGS`, as a conservative safety margin for a shared/contended host —
kept even though it was not strictly needed to pass the fresh re-verification runs above.

## Invocation

Preconditions:
- A Harbor 0.21.0+ install on `PATH` (see `docs/benchmarks/environment.md` for the venv-based
  install method verified working in this repo; the system Python on this host rejects
  `pip install`, PEP 668).
- `ANTHROPIC_API_KEY` (or `CLAUDE_CODE_OAUTH_TOKEN`) set in the environment `harbor run` is
  invoked from — `ClaudeCode` reads it from the host process's environment and passes it into
  the container (`harbor/agents/installed/claude_code.py::run()`).
- `git` on `PATH` and a clean commit to take arm B's files from (`--projection-ref`, default
  `HEAD`; uncommitted changes are not uploaded).
- Run from the repo root (or anywhere; the script resolves paths relative to its own location)
  with `docs/benchmarks/tb-subset.json` present (T418, frozen).

```
# Cheapest possible smoke test (this task's own validation used
# -t overfull-hbox --skip-guard to avoid a redundant third probe trial of the
# same task; the guard is validated separately, see above):
scripts/tb-delta.sh -k 1 -l 1 --max-budget-seconds 1800

# Prove the budget guard aborts (artificially low cap, no scorecard produced):
scripts/tb-delta.sh -k 1 -l 1 --max-budget-seconds 5

# Config-diff proof only, no Docker, no cost:
scripts/tb-delta.sh --config-only -l 2

# A named task instead of the subset's first N:
scripts/tb-delta.sh -k 1 -t overfull-hbox --max-budget-seconds 1800

# The budget probe runs another task of the run than the first one (T1011):
scripts/tb-delta.sh -k 1 -t make-mips-interpreter -t overfull-hbox --probe-task overfull-hbox

# Frontier-tier override (NOT authorized at scale by this task — see scope boundary):
scripts/tb-delta.sh --model-tier frontier -k 1 -l 1 --max-budget-seconds 1800

# Three variants in two calls (T992): A with v13.0.0, then develop against the same A:
scripts/tb-delta.sh -l 10 --model-tier frontier --projection-ref v13.0.0 --max-budget-usd 60
scripts/tb-delta.sh -l 10 --model-tier frontier --projection-ref develop \
    --reuse-arm-a jobs/tb-delta-<first-run-id>-arm-A --max-budget-usd 60
```

The cap is checked per call, on a projection. The second call counts the reused arm A again (the guard compares
about 2 x cost of A, that is A already spent plus a planned C of the same size) and does not
count the real cost of B. For a total limit L, set the cap of the second call by hand to
cost of A + (L - cost of A - cost of B), which is L - cost of B, with the real costs of the
first call. Checked against the guard: it lets the call run when 2 x cost of A is not above the cap, and
that product stands for A (already spent) plus C (planned at the size of A). With the cap at
L - cost of B this means A + C is not above L - cost of B, that is A + B + C is not above L.
The arithmetic fits as long as C costs about what A cost; the guard does not know C.
The probe of the first call is not in this arithmetic: subtract its cost from L first.

The reused folder must be comparable. Before anything runs, `scripts/tb_delta_scorecard.py
--check-arm` (function `check_arm`) checks that every trial has the model of this call (a
missing model field counts as a problem), that the set of task names equals the selected tasks
(without the `terminal-bench/` prefix) and that each task has `k` trials, and that the agent of every trial (`agent_info.name`) is `claude-code`, so an arm B folder is refused; otherwise exit code 1.

Full flag reference: `scripts/tb-delta.sh --help`. The first paid pilot (plan-239) is run from `docs/benchmarks/tb-delta-pilot-runbook-v1.md`.

## Scorecard JSON schema (v2, T992)

`scripts/tb-delta.sh` writes `docs/benchmarks/scorecards/tb-delta-scorecard-<run-id>.json` on
every successfully-completed run (not on a budget-guard abort or a config-diff failure). The
file is built by `scripts/tb_delta_scorecard.py` (functions `read_trial`, `summarize_arm`,
`compare`, `main`); the Python block that used to be in the shell script is gone. This is still
a **self-documented interim schema**, defined ahead of `scripts/scorecard.py` (T413, Layer 1);
a reconciliation pass is tracked in the follow-up section. Scorecards written before T992 carry
`"schema_version": "tb-delta-scorecard-v1"` and are not changed.

Top-level fields:

| Field | Meaning |
|---|---|
| `schema_version` | `"tb-delta-scorecard-v2"` |
| `generated_at` | ISO-8601 UTC timestamp |
| `runner` | `"scripts/tb-delta.sh"` |
| `dataset` | `"terminal-bench/terminal-bench-2"` |
| `subset_ref` | `"docs/benchmarks/tb-subset.json"` |
| `subset_frozen_at` | The subset's own `frozen_at` date (T418) |
| `projection_commit` | Full hash of the commit that arm B's `.claude/`, `.mcp.json`, `AGENTS.md` and `CLAUDE.md` came from (`--projection-ref`) |
| `k` | Attempts per task per arm (Harbor's `-k`) |
| `model` | `{name, tier}` |
| `primary` | Cost first: `cost_ratio_b_to_a`, `input_tokens_ratio_b_to_a`, `turns_ratio_b_to_a`, plus `n_tasks_compared` (`{cost, input_tokens, turns}`) and a note. Each ratio is the sum over B divided by the sum over A, taken only over the tasks for which every trial of BOTH arms has that number; `null` when there is no such task or the divisor is 0. A trial without a number would otherwise make one arm look cheaper (A = 1.0, 1.0 and B = 1.5, null gives 1.5 over one task, not 0.75) |
| `guard` | `mean_reward_b_minus_a` (mean over the same kind of common tasks; `null` if there is none), `n_tasks_compared` (a number) and a note. A check, not a result: a few tasks cannot show a score difference |
| `spread.arm_a_stdev` / `spread.arm_b_stdev` | Population stdev of per-trial rewards within each arm; 0.0 at k=1 by definition |
| `arms.A` / `arms.B` | Per-arm result block (see below) |
| `max_budget_seconds` / `max_budget_usd` | The caps this run was executed under |
| `run_artifacts_dir` | Path to this run's `config-diff.json`, `budget-guard.json` and raw logs (the projection copy is temporary and not kept; `projection_commit` is the record) |

Per-arm block (`arms.A` / `arms.B`):

| Field | Meaning |
|---|---|
| `agent` | The `--agent` value used |
| `job_dir` | Harbor's own job output directory |
| `job_summary_stats` | Harbor's own job-level `stats` block verbatim (`null` if the job has no `result.json`) |
| `n_trials` / `n_trials_with_reward` | Trial `result.json` files found / of those with a reward |
| `errored_trials` | `[{trial_name, exception, ended_by_refusal}]` for any trial with `exception_info` set. The exception text is copied verbatim and can hold container output: read it before you commit a scorecard. `ended_by_refusal` (T1011) is `true` when the trial ended because the model's safeguards declined (Harbor reports that as `UnknownApiError`, which looks like an infrastructure error), `false` for any other error and `null` when the trial has no log. Scorecards written before T1011 have no such key |
| `n_trials_with_refusal` / `n_trials_ended_by_refusal` | Trials with `model_refused` true / with `ended_by_refusal` true (T1011) |
| `rewards`, `mean_reward`, `stdev_reward` | Per-trial rewards, their mean (`null` if none) and population stdev |
| `elapsed_seconds_per_trial` | Per-trial wall-clock durations |
| `cost_usd_total` / `n_trials_with_cost` | Summed `agent_result.cost_usd` (`null` if no trial reported one) and how many trials had one. A sum with gaps is too low; the money guard counts only trials with a cost above 0 |
| `trials` | One row per trial: `task`, `reward`, `seconds`, the four token and cost fields, `turns`, `model` (`config.agent.model_name`, `null` if absent), `errored` and the refusal fields below (T1011). `compare` and `check_arm` work from these rows |
| `trials[].model_refused` | `true` when the log has a `system` line with the subtype `model_refusal_fallback` or `model_refusal_no_fallback`, or a `result` line whose `stop_reason` is `refusal` or whose `terminal_reason` contains `refusal`; `false` otherwise; `null` without a log (never `false` for a missing log) |
| `trials[].ended_by_refusal` | `true` when the last `result` line is such a refusal, or a refusal without fallback was seen and the trial has no `result` line or the last one has `is_error` true; `false` when the trial went on (for example with an older model) or ended another way; `null` without a log |
| `trials[].models_answered` | Sorted model names from `message.model` of the `assistant` lines (`<synthetic>` is not a model; at most 20). Helper models that appear only in the `modelUsage` of the `result` line are left out: they did not answer the task. A name that does not match `[a-z0-9][a-z0-9._:-]{0,63}` (optionally with a `[1m]` suffix) is listed as `(invalid)`. `null` without a log |
| `n_input_tokens`, `n_cache_tokens`, `n_output_tokens` | Sums of the `agent_result` fields of the same name (`n_input_tokens` includes cache); `null` if never reported |
| `turns` | Sum over the trials of the turns of each trial's `agent/claude-code.txt`; `null` if no trial has the log. Per trial the `num_turns` of **all** `result` lines are added (T1011). Before, only the last `result` line counted: after a refusal and a fallback model the log holds more than one, and the pilot recorded 1 turn for a trial with 26. A `result` line whose `num_turns` is not a plain number makes the trial's turns `null`, not a smaller number. Each `result` line counts its own turns: the pilot's log of `crack-7z-hash` held 26 and then 1 |
| `mcp_servers` | MCP server name to the list of statuses seen at session start across trials (for example `["connected"]` or `["connected", "failed"]`); empty without logs |

**The log is untrusted text from a container (T1011).** It is read with limits: lines of at most
10,000,000 characters (a longer one is read in pieces) and at most 1,000,000 lines; a malformed line is
skipped; a log with more lines than that is read only up to the limit, so its later `result` line is not
seen. Model names are checked against a strict pattern, server names and statuses against a label
pattern, numbers against a range; free text from the log is never copied into the scorecard. The new
fields are additive: a reader of an older scorecard sees no `model_refused`, `ended_by_refusal` or
`models_answered` key and must treat that as unknown, not as `false`.

`mcp_servers` exists because the harness package says a project `.mcp.json` needs explicit
approval; the field is the only record of whether arm B's servers started at all.

## T992 repair

Why: the arm B of the earlier runs was not a valid comparison. It uploaded only `.claude/` and
`.mcp.json` (not `AGENTS.md` and `CLAUDE.md`, the largest part of the instructions), it
uploaded the working tree as it was on disk including the user's uncommitted
`.claude/settings.json`, nothing recorded whether the MCP servers started, and the result
reported cost only as a side note. Based on `docs/plans/plan-237-lean-harness.md` (merge
request C) and `docs/artifacts/harness-review-freehand-v1.md` § 5 and § 6. Old reports are
history and are not changed.

What changed:

- `scripts/tb-delta.sh` runs `git archive <commit> .claude .mcp.json AGENTS.md CLAUDE.md` into
  a temporary folder (`mktemp -d`, removed by an `EXIT` trap that keeps the exit code; not into
  `docs/benchmarks/scorecards/.runs/`, which is tracked in git), deletes `.claude/settings.json`
  there (it belongs to the user, not to the installer), exports `TB_DELTA_PROJECTION_ROOT` and
  writes the full commit hash into the scorecard. `--projection-ref REF` picks the commit (default `HEAD`). This happens on every
  invocation, `--config-only` included.
- `scripts/tb_delta_agent.py` reads the folder from `TB_DELTA_PROJECTION_ROOT` (unset, relative
  or not a folder: `ValueError` naming the variable; a missing file: `FileNotFoundError`; both
  before anything is installed or uploaded) and uploads `.claude/` to `/app/.claude` and
  `.mcp.json`, `AGENTS.md`, `CLAUDE.md` to `/app/`.
- `--reuse-arm-a JOBDIR` skips the probe and the run of arm A and uses a finished job folder,
  after checking that it is comparable (see "Three variants in two calls").
- `--max-budget-usd` (see the budget guard section), with fail-closed checks of all numbers.
- `compare` uses only tasks that have the number in both arms (see the schema table).
- Model defaults moved to `claude-haiku-5-5` and `claude-opus-5-5`.
- The scorecard moved to `scripts/tb_delta_scorecard.py`, schema v2.

Tests (no Harbor, container or network): `tests/functional/test_tb_delta_scorecard.py` and
`tests/functional/test_tb_delta_agent.py`. The prediction for the first paid comparison is
written down before any run in `docs/benchmarks/tb-delta-prereg-v1.md`. No benchmark run was
started by T992.

Not checked by T992: that Claude Code finds and approves `/app/.mcp.json` (that is what the
`mcp_servers` field will show on the first run), and the live model catalog.

## Follow-up (tracked, not blocking)

- **T413 reconciliation** (`type: dependency`, `severity: minor`): once `scripts/scorecard.py`
  (Layer 1) lands with its own scorecard shape, reconcile this schema against it. Expected to be
  a field-renaming/wrapping pass, not a redesign, per this task's brief.
- **Seed control**: if a future Harbor version adds a `--seed` flag, `scripts/tb-delta.sh` should
  set it identically for both arms via `COMMON_FLAGS` (trivial addition to the existing
  mechanism) and this doc's "Open finding: no `--seed` flag" section should be updated or
  removed.
