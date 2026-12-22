#!/usr/bin/env bash
# scripts/tb-delta.sh -- two-arm Terminal-Bench delta runner + budget guard.
# Refs: T419 (primary), T408 (budget guard). Based on:
#   docs/plans/plan-035-roadmap-v7-ground-up.md §2.2.1
#   docs/benchmarks/tb-subset.json (T418, frozen 25-task subset)
#   docs/checkpoints/checkpoint-017-t417-harbor-oracle-smoke-complete.md
#
# See docs/benchmarks/tb-delta-runner.md for full documentation: invocation,
# budget-guard configuration, and -- load-bearing -- how the "projection
# applied vs. not" mechanism actually works and how to audit it.
#
# Summary of what this script does:
#   1. Resolves a task list from docs/benchmarks/tb-subset.json (frozen, T418).
#   2. Dumps BOTH arms' resolved `harbor run --print-config` JSON and diffs
#      them programmatically. Fails loudly if anything besides the expected
#      `agents[].name` field (Arm A: `claude-code`, Arm B: the custom
#      scripts/tb_delta_agent.py import path) differs. This is the proof for
#      T419 acceptance criterion 2 -- it runs on every invocation, not just
#      once by hand.
#   3. Budget guard (T408): runs Arm A's first task (or --probe-task NAME,
#      T1011) as a real probe, measures
#      wall-clock elapsed time, extrapolates the full remaining plan (Arm A's
#      remaining k*n_tasks-1 trials + all of Arm B's k*n_tasks trials), and
#      aborts BEFORE running anything further if the projection exceeds
#      --max-budget-seconds. Economy model is the default; --model-tier
#      frontier requires an explicit flag (T408 acceptance).
#   4. If the guard passes, completes Arm A, then runs Arm B (same model,
#      dataset slice, timeouts, resources, -k -- only the projection differs).
#   5. Parses both arms' trial results with scripts/tb_delta_scorecard.py and
#      writes a scorecard JSON (schema tb-delta-scorecard-v2: cost, input
#      tokens and turns first, the reward difference as a guard; see
#      docs/benchmarks/tb-delta-runner.md).
#
# T992 repairs: arm B uploads what emage.code installs (.claude/, .mcp.json,
# AGENTS.md, CLAUDE.md) taken from one commit with `git archive`
# (--projection-ref), not from the working tree; --reuse-arm-a reuses a
# finished arm A; --max-budget-usd checks the projected money, not only the time.
#
# Exit codes: 0 = full run completed, scorecard written.
#             2 = budget guard aborted (time or money; by design -- criterion 3).
#             1 = any other failure (config-diff mismatch, harbor error, a
#                 probe or arm A that reports no cost, etc).

set -euo pipefail

# ---------------------------------------------------------------------------
# Paths and defaults
# ---------------------------------------------------------------------------
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
SUBSET_JSON="$REPO_ROOT/docs/benchmarks/tb-subset.json"
DATASET="terminal-bench/terminal-bench-2"

ARM_A_AGENT="claude-code"
ARM_B_AGENT="scripts.tb_delta_agent:EmageCodeClaudeCode"

# T408: economy model is the default; frontier requires --model-tier frontier
# (an explicit override), reserved for release-baseline runs (T407, not this
# script's job to run at scale -- see task-T419.md's scope boundary).
# Model ids go out of date (claude-3-5-haiku-20241022 404ed on 2026-08-13).
# T992 (2026-12-20) moved the defaults to claude-haiku-5-5 and claude-opus-5-5;
# re-check the live catalog before a run and see docs/benchmarks/
# tb-delta-runner.md's model table.
ECONOMY_MODEL="${TB_DELTA_ECONOMY_MODEL:-claude-haiku-5-5}"
FRONTIER_MODEL="${TB_DELTA_FRONTIER_MODEL:-claude-opus-5-5}"
MODEL_TIER="economy"
MODEL_OVERRIDE=""

K=1
N_TASKS=1
EXPLICIT_TASKS=()
MAX_BUDGET_SECONDS="${TB_DELTA_MAX_BUDGET_SECONDS:-1800}"
N_CONCURRENT=1
# Empirically needed on this shared host: claude-code's agent-*install* step
# (npm/curl-installing the `claude` CLI fresh inside every container) can
# exceed Harbor's 360s default agent-setup timeout under host contention --
# observed directly during this task's own validation (see
# docs/benchmarks/tb-delta-runner.md's "Operational finding" section). This
# is unrelated to the projection (both arms install the same way) and is
# applied identically to both arms via COMMON_FLAGS below.
AGENT_SETUP_TIMEOUT_MULTIPLIER="${TB_DELTA_AGENT_SETUP_TIMEOUT_MULTIPLIER:-3.0}"
JOBS_DIR="${TB_DELTA_JOBS_DIR:-$REPO_ROOT/jobs}"
SCORECARD_DIR="${TB_DELTA_SCORECARD_DIR:-$REPO_ROOT/docs/benchmarks/scorecards}"
SKIP_GUARD=false
CONFIG_ONLY=false
PROJECTION_REF="HEAD"
REUSE_ARM_A=""
PROBE_TASK=""
PROBE_TASK_GIVEN=false
MAX_BUDGET_USD="${TB_DELTA_MAX_BUDGET_USD:-60}"

usage() {
  cat <<'EOF'
Usage: scripts/tb-delta.sh [options]

Two-arm Terminal-Bench delta runner (T419) with a built-in budget guard
(T408). Arm A = stock claude-code (Harbor built-in). Arm B = claude-code +
what emage.code installs (.claude/, .mcp.json, AGENTS.md, CLAUDE.md, taken
from one commit) applied to the task workspace. Both arms run the same
model, dataset slice, timeouts, resources, and -k.

Options:
  -k, --n-attempts N        Attempts per task per arm (Harbor's -k). Default: 1.
  -l, --n-tasks N            Number of tasks to sample from the frozen subset
                              (docs/benchmarks/tb-subset.json), in file order.
                              Ignored if --task is given. Default: 1.
  -t, --task NAME             Explicit task name from the subset (repeatable).
                              Overrides --n-tasks task selection.
  --model-tier economy|frontier
                              Model tier (T408). Default: economy. Frontier is
                              an explicit opt-in for release-baseline runs.
  --model NAME                 Override the resolved model name outright
                              (bypasses --model-tier's default lookup).
  --max-budget-seconds N       Hard cap (T408) for total projected wall-clock
                              time across both arms. Default: 1800 (30 min),
                              override via TB_DELTA_MAX_BUDGET_SECONDS.
  --max-budget-usd N            Money cap (T992), checked twice on a projection;
                              it does not stop a run that has started. After
                              the probe: probe cost x planned trials. After
                              arm A: cost of A / trials with a cost x planned
                              trials of both arms (2 x k x tasks). Over the
                              cap: exit 2. No usable cost: exit 1. The real
                              cost can be higher than the cap.
                              A number greater than 0 (a typing error exits 1).
                              Default: 60 (env TB_DELTA_MAX_BUDGET_USD).
  --projection-ref REF          Commit whose .claude/, .mcp.json, AGENTS.md and
                              CLAUDE.md arm B uploads (git archive; the user's
                              .claude/settings.json is removed). Default: HEAD.
                              The full hash is written to the scorecard as
                              projection_commit.
  --probe-task NAME             Run this task as the budget probe instead of the
                              first one (T1011). NAME must be one of the tasks
                              of the run, else exit 1 before anything is spent.
                              The set and the order of the tasks do not change.
                              Refused (exit 1) together with --reuse-arm-a or
                              --skip-guard: there is no probe then. Default:
                              the first task. The probe cost x planned trials
                              is the first money check, so a cheap probe makes
                              that check weak (it can pass a run that costs
                              far more); only the check after arm A and a limit
                              at the provider remain. An expensive first task
                              is the reason to name another one.
  --reuse-arm-a JOBDIR          Skip the probe and the run of arm A; use this
                              finished job folder as arm A. Three variants
                              need two calls: A with v13.0.0, then develop
                              against the same A. The folder must match the
                              model, the selected tasks and k, or the script
                              exits 1 before anything runs.
  --n-concurrent N              Harbor's -n (concurrent trials). Default: 1
                              (deliberately serial on a shared host -- see
                              docs/benchmarks/environment.md's resource
                              history before raising this).
  --jobs-dir PATH               Where Harbor writes its own job directories.
                              Default: <repo-root>/jobs (override via
                              TB_DELTA_JOBS_DIR; not committed).
  --config-only                  Only perform step 2 (config-diff proof); do
                              not run Docker at all. Useful for CI/dry-run
                              verification of the projection-only-difference
                              claim without spending any budget.
  --skip-guard                   Skip the budget-guard pre-flight probe (NOT
                              recommended; documented for the case where the
                              caller has already budgeted externally).
  -h, --help                     Show this help.

Examples:
  # Cheapest possible smoke test (this task's own validation):
  scripts/tb-delta.sh -k 1 -l 1 --max-budget-seconds 1800

  # Prove the budget guard aborts (artificially low cap):
  scripts/tb-delta.sh -k 1 -l 1 --max-budget-seconds 5

  # Config-diff proof only, no Docker, no cost:
  scripts/tb-delta.sh --config-only -l 2

  # Three variants in two calls (A with v13.0.0, then develop on the same A):
  scripts/tb-delta.sh -l 10 --model-tier frontier --projection-ref v13.0.0
  scripts/tb-delta.sh -l 10 --model-tier frontier --projection-ref develop \
      --reuse-arm-a jobs/tb-delta-<first-run-id>-arm-A

See docs/benchmarks/tb-delta-runner.md for full documentation.
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -k|--n-attempts) K="$2"; shift 2 ;;
    -l|--n-tasks) N_TASKS="$2"; shift 2 ;;
    -t|--task) EXPLICIT_TASKS+=("$2"); shift 2 ;;
    --model-tier) MODEL_TIER="$2"; shift 2 ;;
    --model) MODEL_OVERRIDE="$2"; shift 2 ;;
    --max-budget-seconds) MAX_BUDGET_SECONDS="$2"; shift 2 ;;
    --max-budget-usd) MAX_BUDGET_USD="$2"; shift 2 ;;
    --projection-ref) PROJECTION_REF="$2"; shift 2 ;;
    --reuse-arm-a) REUSE_ARM_A="$2"; shift 2 ;;
    --probe-task) PROBE_TASK="$2"; PROBE_TASK_GIVEN=true; shift 2 ;;
    --n-concurrent) N_CONCURRENT="$2"; shift 2 ;;
    --jobs-dir) JOBS_DIR="$2"; shift 2 ;;
    --config-only) CONFIG_ONLY=true; shift ;;
    --skip-guard) SKIP_GUARD=true; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 1 ;;
  esac
done

# T992: fail closed on a typing error. An unchecked "60USD" or "abc" would make
# awk compare strings, and a projected 200 USD would not stop the run. This
# covers TB_DELTA_MAX_BUDGET_USD and TB_DELTA_MAX_BUDGET_SECONDS too, and runs before any
# command that needs harbor.
require_pattern() {  # $1 = option name, $2 = value, $3 = what is allowed
  local name="$1" value="$2" what="$3" re
  if [[ "$what" == "usd" ]]; then
    re='^[0-9]+([.][0-9]+)?$'
    if [[ "$value" =~ $re && "$value" =~ [1-9] ]]; then return 0; fi
    echo "ERROR: $name must be a number greater than 0 (like 60 or 12.5), got '$value'." >&2
    exit 1
  fi
  if [[ "$what" == "name" ]]; then
    re='^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$'
    if [[ "$value" =~ $re ]]; then return 0; fi
    echo "ERROR: $name must be a task name (letters, digits, . _ -), got '$value'." >&2
    exit 1
  fi
  re='^[1-9][0-9]*$'
  if [[ "$value" =~ $re ]]; then return 0; fi
  echo "ERROR: $name must be a whole number of at least 1, got '$value'." >&2
  exit 1
}

require_pattern "--max-budget-usd (TB_DELTA_MAX_BUDGET_USD)" "$MAX_BUDGET_USD" usd
require_pattern "--max-budget-seconds (TB_DELTA_MAX_BUDGET_SECONDS)" "$MAX_BUDGET_SECONDS" int
require_pattern "-k/--n-attempts" "$K" int
require_pattern "-l/--n-tasks" "$N_TASKS" int
require_pattern "--n-concurrent" "$N_CONCURRENT" int

# T1011: --probe-task only has a meaning when a probe runs. Its value is a
# plain task name, never a glob or a path: it ends up in "-i *NAME". Whether it
# is a task of this run is checked once the tasks are resolved.
if [[ "$PROBE_TASK_GIVEN" == "true" ]]; then
  require_pattern "--probe-task" "$PROBE_TASK" name
  if [[ -n "$REUSE_ARM_A" || "$SKIP_GUARD" == "true" ]]; then
    echo "ERROR: --probe-task needs a probe, and --reuse-arm-a and --skip-guard run none." >&2
    exit 1
  fi
fi

if [[ "$MODEL_TIER" != "economy" && "$MODEL_TIER" != "frontier" ]]; then
  echo "ERROR: --model-tier must be 'economy' or 'frontier', got '$MODEL_TIER'" >&2
  exit 1
fi

if [[ -n "$MODEL_OVERRIDE" ]]; then
  MODEL="$MODEL_OVERRIDE"
elif [[ "$MODEL_TIER" == "frontier" ]]; then
  MODEL="$FRONTIER_MODEL"
else
  MODEL="$ECONOMY_MODEL"
fi

if [[ -n "$REUSE_ARM_A" ]]; then
  if [[ ! -f "$REUSE_ARM_A/result.json" ]]; then
    echo "ERROR: --reuse-arm-a '$REUSE_ARM_A' is not a finished Harbor job folder (no result.json)." >&2
    exit 1
  fi
  REUSE_ARM_A="$(cd "$REUSE_ARM_A" && pwd)"
fi

if ! command -v harbor >/dev/null 2>&1; then
  echo "ERROR: 'harbor' not found on PATH. Activate the Harbor venv first" >&2
  echo "       (see docs/benchmarks/environment.md for the install path used" >&2
  echo "       by T417/T418; docs/benchmarks/tb-delta-runner.md for this" >&2
  echo "       script's own preconditions)." >&2
  exit 1
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "ERROR: python3 not found on PATH (needed for JSON parsing)." >&2
  exit 1
fi

if [[ ! -f "$SUBSET_JSON" ]]; then
  echo "ERROR: frozen subset not found at $SUBSET_JSON (T418 must run first)." >&2
  exit 1
fi

mkdir -p "$JOBS_DIR" "$SCORECARD_DIR"
export PYTHONPATH="$REPO_ROOT${PYTHONPATH:+:$PYTHONPATH}"

RUN_ID="$(date -u +%Y%m%dT%H%M%SZ)"
RUN_OUT_DIR="$SCORECARD_DIR/.runs/$RUN_ID"
mkdir -p "$RUN_OUT_DIR"

log() { echo "[tb-delta $(date -u +%H:%M:%S)] $*"; }

# T992: arm B uploads what emage.code installs, taken from one commit and not
# from the working tree (which may hold uncommitted files and the user's own
# .claude/settings.json). Sets PROJECTION_COMMIT, exports
# TB_DELTA_PROJECTION_ROOT (read by scripts/tb_delta_agent.py). The copy goes
# into a temporary folder, not into the run folder (docs/benchmarks/scorecards/
# .runs/ is tracked in git); projection_commit in the scorecard is the record.
PROJECTION_TMP=""
cleanup_projection() {
  local rc=$?
  # Only the folder that prepare_projection created with mktemp -d.
  if [[ -n "$PROJECTION_TMP" && -d "$PROJECTION_TMP" ]]; then
    rm -rf -- "$PROJECTION_TMP" || true
  fi
  return "$rc"
}

prepare_projection() {
  local dest
  PROJECTION_COMMIT="$(git -C "$REPO_ROOT" rev-parse --verify "${PROJECTION_REF}^{commit}" 2>/dev/null)" || {
    echo "ERROR: --projection-ref '$PROJECTION_REF' is not a commit in $REPO_ROOT." >&2
    exit 1
  }
  dest="$(mktemp -d "${TMPDIR:-/tmp}/tb-delta-projection.XXXXXX")" || {
    echo "ERROR: mktemp -d failed." >&2
    exit 1
  }
  [[ "$dest" == /* ]] || dest="$PWD/$dest"
  PROJECTION_TMP="$dest"
  trap cleanup_projection EXIT
  if ! git -C "$REPO_ROOT" archive "$PROJECTION_COMMIT" \
        .claude .mcp.json AGENTS.md CLAUDE.md | tar -x -C "$dest"; then
    echo "ERROR: git archive of $PROJECTION_COMMIT failed; the commit must hold" >&2
    echo "       .claude/, .mcp.json, AGENTS.md and CLAUDE.md." >&2
    exit 1
  fi
  local links
  links="$(find "$dest" -type l)" || {
    echo "ERROR: could not check the projection for symbolic links." >&2
    exit 1
  }
  if [[ -n "$links" ]]; then
    echo "ERROR: $PROJECTION_COMMIT holds a symbolic link in the projection; it could point outside the copy." >&2
    exit 1
  fi
  rm -f -- "$dest/.claude/settings.json" "$dest/.claude/settings.local.json"
  export TB_DELTA_PROJECTION_ROOT="$dest"
  log "Projection: ${PROJECTION_COMMIT} (--projection-ref $PROJECTION_REF) -> $dest (temporary, removed on exit)"
}

# ---------------------------------------------------------------------------
# Step 1: resolve task list from the frozen subset
# ---------------------------------------------------------------------------
if [[ ${#EXPLICIT_TASKS[@]} -gt 0 ]]; then
  TASKS_JSON="$(printf '%s\n' "${EXPLICIT_TASKS[@]}" | python3 -c '
import json, sys
print(json.dumps([line.strip() for line in sys.stdin if line.strip()]))
')"
else
  TASKS_JSON="$(python3 -c "
import json
with open('$SUBSET_JSON') as f:
    subset = json.load(f)
names = [t['name'] for t in subset['tasks']][:$N_TASKS]
print(json.dumps(names))
")"
fi
mapfile -t TASK_NAMES < <(python3 -c "import json,sys; [print(n) for n in json.loads(sys.argv[1])]" "$TASKS_JSON")
if [[ ${#TASK_NAMES[@]} -eq 0 ]]; then
  echo "ERROR: no tasks resolved (check --n-tasks / --task / $SUBSET_JSON)." >&2
  exit 1
fi
# T1011: the probe task is one of the tasks of the run, or the run stops here.
# Default: the first task. The set and the order of TASK_NAMES do not change.
if [[ "$PROBE_TASK_GIVEN" != "true" ]]; then
  PROBE_TASK="${TASK_NAMES[0]}"
else
  probe_found=false
  for t in "${TASK_NAMES[@]}"; do
    if [[ "$t" == "$PROBE_TASK" ]]; then probe_found=true; fi
  done
  if [[ "$probe_found" != "true" ]]; then
    echo "ERROR: --probe-task '$PROBE_TASK' is not one of the tasks of this run (${TASK_NAMES[*]})." >&2
    exit 1
  fi
fi
log "Task(s) selected: ${TASK_NAMES[*]}"
log "Budget probe task: $PROBE_TASK"
log "Model: $MODEL (tier: $MODEL_TIER)  k=$K  n_tasks=${#TASK_NAMES[@]}  max_budget_seconds=$MAX_BUDGET_SECONDS  max_budget_usd=$MAX_BUDGET_USD"

# T992: a reused arm A must be comparable: same model, same tasks, K trials per
# task. Checked now, before anything costs money; no harbor needed.
if [[ -n "$REUSE_ARM_A" ]]; then
  if ! REUSE_PROBLEMS="$(python3 "$SCRIPT_DIR/tb_delta_scorecard.py" \
        --check-arm "$REUSE_ARM_A" --model "$MODEL" --k "$K" \
        --tasks "$(IFS=,; echo "${TASK_NAMES[*]}")")"; then
    echo "ERROR: --reuse-arm-a '$REUSE_ARM_A' is not comparable to this run:" >&2
    echo "$REUSE_PROBLEMS" | sed 's/^/  - /' >&2
    exit 1
  fi
  log "Reused arm A matches: model $MODEL, ${#TASK_NAMES[@]} task(s), k=$K."
fi

INCLUDE_FLAGS=()
for t in "${TASK_NAMES[@]}"; do
  # docs/benchmarks/tb-subset.json (T418) stores bare task names (e.g.
  # "overfull-hbox"); Harbor's dataset registers them dataset-qualified
  # (e.g. "terminal-bench/overfull-hbox") and -i/--include-task-name matches
  # the qualified name exactly unless given a glob -- confirmed against
  # `harbor run --print-config` at authoring time (see
  # docs/benchmarks/tb-delta-runner.md). The "*" prefix bridges the two
  # without needing to touch tb-subset.json's frozen bare-name schema.
  INCLUDE_FLAGS+=(-i "*${t}")
done

# Common flags shared by BOTH arms verbatim -- this is the mechanism that
# guarantees "same model, dataset, timeouts, resources, seed, -k": both arms
# are built from the exact same array plus only the --agent value differs.
# (Harbor 0.21.0 has no --seed flag on `harbor run` -- confirmed against
# `harbor run --help`'s full option surface; see docs/benchmarks/
# tb-delta-runner.md's "Open finding: no --seed flag" section. Neither arm
# sets one, so this axis is trivially identical between arms even though it
# is not independently controllable.)
COMMON_FLAGS=(
  -d "$DATASET"
  "${INCLUDE_FLAGS[@]}"
  -l "${#TASK_NAMES[@]}"
  -k "$K"
  -m "$MODEL"
  -n "$N_CONCURRENT"
  --agent-setup-timeout-multiplier "$AGENT_SETUP_TIMEOUT_MULTIPLIER"
  -y
)

arm_run_config() {
  local agent="$1"
  harbor run -a "$agent" "${COMMON_FLAGS[@]}" --print-config 2>/dev/null
}

prepare_projection

# ---------------------------------------------------------------------------
# Step 2: config-diff proof (T419 acceptance criterion 2) -- runs every time.
# ---------------------------------------------------------------------------
log "Dumping resolved Harbor run configs for both arms (--print-config, no Docker)..."
CONFIG_A="$RUN_OUT_DIR/config-arm-a.json"
CONFIG_B="$RUN_OUT_DIR/config-arm-b.json"
arm_run_config "$ARM_A_AGENT" > "$CONFIG_A"
arm_run_config "$ARM_B_AGENT" > "$CONFIG_B"

DIFF_RESULT="$(python3 - "$CONFIG_A" "$CONFIG_B" "$ARM_A_AGENT" "$ARM_B_AGENT" <<'PYEOF'
import json, sys

path_a, path_b, agent_a, agent_b = sys.argv[1:5]
with open(path_a) as f:
    a = json.load(f)
with open(path_b) as f:
    b = json.load(f)

def flatten(obj, prefix=""):
    out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.update(flatten(v, f"{prefix}.{k}" if prefix else k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.update(flatten(v, f"{prefix}[{i}]"))
    else:
        out[prefix] = obj
    return out

flat_a = flatten(a)
flat_b = flatten(b)
keys = sorted(set(flat_a) | set(flat_b))

diffs = []
for k in keys:
    va, vb = flat_a.get(k, "<missing>"), flat_b.get(k, "<missing>")
    if va != vb:
        diffs.append((k, va, vb))

# The ONLY field allowed to differ is the agent identity field
# (agents[0].name), which is expected to hold "claude-code" for Arm A and
# the custom import path for Arm B -- that IS the projection difference this
# whole harness exists to isolate. Anything else differing is a runner
# defect per task-T419.md's non-negotiable acceptance criterion 2.
allowed_prefix = "agents[0].name"
unexpected = [d for d in diffs if d[0] != allowed_prefix]

result = {
    "clean": len(unexpected) == 0,
    "all_diffs": [{"field": k, "arm_a": va, "arm_b": vb} for k, va, vb in diffs],
    "unexpected_diffs": [{"field": k, "arm_a": va, "arm_b": vb} for k, va, vb in unexpected],
    "expected_field": allowed_prefix,
    "arm_a_agent": agent_a,
    "arm_b_agent": agent_b,
}
print(json.dumps(result, indent=2))
PYEOF
)"
echo "$DIFF_RESULT" > "$RUN_OUT_DIR/config-diff.json"
echo "$DIFF_RESULT"

CONFIG_DIFF_CLEAN="$(python3 -c "import json,sys; print(json.loads(sys.argv[1])['clean'])" "$DIFF_RESULT")"
if [[ "$CONFIG_DIFF_CLEAN" != "True" ]]; then
  echo "" >&2
  echo "FAIL: the two arms' Harbor run configs differ in more than the" >&2
  echo "projection (see $RUN_OUT_DIR/config-diff.json 'unexpected_diffs')." >&2
  echo "This is a runner defect per task-T419.md's non-negotiable criterion" >&2
  echo "2. Aborting before running anything -- do not proceed on a dirty diff." >&2
  exit 1
fi
log "Config diff clean: only agents[0].name differs between arms (as expected)."

if [[ "$CONFIG_ONLY" == "true" ]]; then
  log "--config-only: stopping here (no Docker run performed)."
  exit 0
fi

# ---------------------------------------------------------------------------
# Step 3: budget guard (T408) -- real probe, then extrapolate, then decide.
# ---------------------------------------------------------------------------
run_arm() {
  # $1 = arm label (A|B), $2 = agent, $3... = extra harbor run flags
  local label="$1" agent="$2"
  shift 2
  local job_name="tb-delta-${RUN_ID}-arm-${label}"
  local before after elapsed
  before="$(date +%s)"
  if ! harbor run -a "$agent" "${COMMON_FLAGS[@]}" \
        --job-name "$job_name" -o "$JOBS_DIR" "$@" \
        > "$RUN_OUT_DIR/arm-${label}.stdout.log" 2>&1; then
    echo "ERROR: harbor run failed for Arm $label (agent=$agent). See:" >&2
    echo "       $RUN_OUT_DIR/arm-${label}.stdout.log" >&2
    return 1
  fi
  after="$(date +%s)"
  elapsed=$((after - before))
  echo "$elapsed" > "$RUN_OUT_DIR/arm-${label}.elapsed_seconds"
  # Job-level result.json (jobs/<job_name>/result.json) only carries summary
  # stats -- trial_results there is always empty. Per-trial detail (rewards,
  # timing, cost) lives one level down at
  # jobs/<job_name>/<task>__<suffix>/result.json (confirmed against a real
  # run's on-disk layout during this task's own validation). Return the JOB
  # DIRECTORY; the scorecard parser globs it for trial-level result.json
  # files itself.
  echo "$JOBS_DIR/$job_name"
}

# T992: money guard helpers. job_cost prints "<sum> <trials with cost>
# <trials>": the summed agent_result.cost_usd of a Harbor job folder ("null"
# when no trial reported a cost), then the two counts.
job_cost() {
  python3 "$SCRIPT_DIR/tb_delta_scorecard.py" --print-cost-of "$1"
}

# LC_ALL=C: the decimal separator is always a point, whatever the locale.
times_usd() {  # $1 = USD amount, $2 = factor
  LC_ALL=C awk -v c="$1" -v n="$2" 'BEGIN { printf "%.4f", c * n }'
}

# $1 = summed USD, $2 = trials that reported a cost, $3 = planned trials:
# sum / trials with cost x planned trials (a sum with gaps is too low).
project_usd() {
  LC_ALL=C awk -v s="$1" -v n="$2" -v t="$3" 'BEGIN { printf "%.4f", s / n * t }'
}

# True only for a plain number within the cap; any error counts as "over".
usd_within_cap() {  # $1 = projected USD
  local re='^[0-9]+([.][0-9]+)?$'
  [[ "$1" =~ $re ]] || return 1
  LC_ALL=C awk -v p="$1" -v m="$MAX_BUDGET_USD" 'BEGIN { exit !(p <= m) }'
}

stop_no_cost() {  # $1 = what reported no cost
  echo "" >&2
  echo "STOP (T992): $1 reported no usable cost (agent_result.cost_usd is null, 0 or" >&2
  echo "not valid in every trial), so --max-budget-usd cannot be checked. Not running on." >&2
  exit 1
}

if [[ "$SKIP_GUARD" == "true" ]]; then
  log "SKIP_GUARD set: skipping the budget-guard probe (not recommended)."
elif [[ -n "$REUSE_ARM_A" ]]; then
  log "--reuse-arm-a set: no probe and no run of arm A (arm A = $REUSE_ARM_A)."
else
  log "Budget guard: running Arm A's task $PROBE_TASK as a real probe (1 task, k=1)..."
  # Probe scope is exactly 1 task, k=1, regardless of the full plan's size --
  # "a small number of completed task-runs" per task-T408.md.
  PROBE_COMMON_FLAGS=(
    -d "$DATASET" -i "*${PROBE_TASK}" -l 1 -k 1 -m "$MODEL" -n 1
    --agent-setup-timeout-multiplier "$AGENT_SETUP_TIMEOUT_MULTIPLIER" -y
  )
  probe_before="$(date +%s)"
  probe_job="tb-delta-${RUN_ID}-probe"
  if ! harbor run -a "$ARM_A_AGENT" "${PROBE_COMMON_FLAGS[@]}" \
        --job-name "$probe_job" -o "$JOBS_DIR" \
        > "$RUN_OUT_DIR/probe.stdout.log" 2>&1; then
    echo "ERROR: budget-guard probe run itself failed. See $RUN_OUT_DIR/probe.stdout.log" >&2
    exit 1
  fi
  probe_after="$(date +%s)"
  probe_elapsed=$((probe_after - probe_before))

  read -r probe_cost _ _ <<< "$(job_cost "$JOBS_DIR/$probe_job")"
  if [[ -z "$probe_cost" ]]; then
    echo "ERROR: could not read the cost of the probe job." >&2
    exit 1
  fi
  if [[ "$probe_cost" == "null" ]]; then
    stop_no_cost "the probe"
  fi

  total_trials=$(( 2 * K * ${#TASK_NAMES[@]} ))          # both arms, full plan
  remaining_trials=$(( total_trials - 1 ))                 # probe already ran 1
  projected_remaining=$(( probe_elapsed * remaining_trials ))
  projected_total=$(( probe_elapsed + projected_remaining ))
  projected_usd="$(times_usd "$probe_cost" "$total_trials")"
  time_over=false; [[ "$projected_total" -gt "$MAX_BUDGET_SECONDS" ]] && time_over=true
  usd_over=true; usd_within_cap "$projected_usd" && usd_over=false

  cat > "$RUN_OUT_DIR/budget-guard.json" <<EOJSON
{
  "probe_elapsed_seconds": $probe_elapsed,
  "probe_task": "$PROBE_TASK",
  "total_trials_planned": $total_trials,
  "remaining_trials_after_probe": $remaining_trials,
  "projected_total_seconds": $projected_total,
  "max_budget_seconds": $MAX_BUDGET_SECONDS,
  "probe_cost_usd": $probe_cost,
  "projected_total_usd": $projected_usd,
  "max_budget_usd": $MAX_BUDGET_USD,
  "aborted_by_time": $time_over,
  "aborted_by_usd": $usd_over,
  "aborted": $([ "$time_over" = true ] || [ "$usd_over" = true ] && echo true || echo false)
}
EOJSON
  log "Probe elapsed: ${probe_elapsed}s. Projected total (extrapolated): ${projected_total}s. Cap: ${MAX_BUDGET_SECONDS}s."
  log "Probe cost: ${probe_cost} USD. Projected total: ${projected_usd} USD for ${total_trials} trials. Cap: ${MAX_BUDGET_USD} USD."

  if [[ "$time_over" == "true" || "$usd_over" == "true" ]]; then
    echo "" >&2
    echo "BUDGET GUARD ABORT (T408/T992): projected ${projected_total}s (cap" >&2
    echo "${MAX_BUDGET_SECONDS}s) and ${projected_usd} USD (cap ${MAX_BUDGET_USD} USD)," >&2
    echo "extrapolated from a real ${probe_elapsed}s probe run. Aborting before" >&2
    echo "running the rest of the plan (Arm A's remaining trials and all of" >&2
    echo "Arm B never ran). See $RUN_OUT_DIR/budget-guard.json." >&2
    exit 2
  fi
  log "Budget guard: projection is within both caps. Proceeding."
fi

# ---------------------------------------------------------------------------
# Step 4: run both arms for real (Arm A includes the probe's task; small
# duplication of the probe's single trial is accepted as the cost of a real,
# non-simulated pre-flight measurement -- see docs/benchmarks/
# tb-delta-runner.md's budget-guard section for the tradeoff). With
# --reuse-arm-a, arm A is the given finished job folder and is not run.
# ---------------------------------------------------------------------------
if [[ -n "$REUSE_ARM_A" ]]; then
  JOB_DIR_A="$REUSE_ARM_A"
  log "Arm A reused: $JOB_DIR_A"
else
  log "Running Arm A (${ARM_A_AGENT})..."
  JOB_DIR_A="$(run_arm A "$ARM_A_AGENT")"
  log "Arm A job dir: $JOB_DIR_A"
fi

# T992: money check with a real number. Arm B is planned at the cost of arm A,
# so the comparison costs about twice arm A. A sum with missing numbers is too
# low, so it is divided by the trials that have a cost and multiplied by the
# planned trials of both arms (2 x k x tasks).
read -r A_COST A_N_COST A_N_TRIALS <<< "$(job_cost "$JOB_DIR_A")"
if [[ -z "$A_COST" ]]; then
  echo "ERROR: could not read the cost of $JOB_DIR_A." >&2
  exit 1
fi
if [[ "$A_COST" == "null" ]]; then
  stop_no_cost "arm A"
fi
PLANNED_TRIALS=$(( 2 * K * ${#TASK_NAMES[@]} ))
A_PROJECTED_USD="$(project_usd "$A_COST" "$A_N_COST" "$PLANNED_TRIALS")"
log "Arm A cost: ${A_COST} USD from ${A_N_COST} of ${A_N_TRIALS} trials. Projected for both arms (${PLANNED_TRIALS} trials): ${A_PROJECTED_USD} USD. Cap: ${MAX_BUDGET_USD} USD."
if [[ "$A_N_COST" -lt "$A_N_TRIALS" ]]; then
  log "WARNING: $(( A_N_TRIALS - A_N_COST )) of ${A_N_TRIALS} trials of arm A reported no cost; the projection uses the mean of the others."
fi
if ! usd_within_cap "$A_PROJECTED_USD"; then
  echo "" >&2
  echo "BUDGET GUARD ABORT (T992): arm A cost ${A_COST} USD (${A_N_COST} of ${A_N_TRIALS} trials);" >&2
  echo "both arms would cost about ${A_PROJECTED_USD} USD, over the ${MAX_BUDGET_USD} USD cap. Arm B did not run." >&2
  exit 2
fi

log "Running Arm B (${ARM_B_AGENT})..."
JOB_DIR_B="$(run_arm B "$ARM_B_AGENT")"
log "Arm B job dir: $JOB_DIR_B"

# ---------------------------------------------------------------------------
# Step 5: parse results and write the scorecard (scripts/tb_delta_scorecard.py,
# schema tb-delta-scorecard-v2: cost, input tokens and turns first).
# ---------------------------------------------------------------------------
SCORECARD_PATH="$SCORECARD_DIR/tb-delta-scorecard-${RUN_ID}.json"
python3 "$SCRIPT_DIR/tb_delta_scorecard.py" \
  --job-a "$JOB_DIR_A" --job-b "$JOB_DIR_B" --out "$SCORECARD_PATH" \
  --run-out-dir "$RUN_OUT_DIR" --model "$MODEL" --tier "$MODEL_TIER" \
  --k "$K" --max-budget-seconds "$MAX_BUDGET_SECONDS" \
  --max-budget-usd "$MAX_BUDGET_USD" --subset "$SUBSET_JSON" \
  --agent-a "$ARM_A_AGENT" --agent-b "$ARM_B_AGENT" \
  --projection-commit "$PROJECTION_COMMIT"

log "Scorecard written: $SCORECARD_PATH"
log "Done."
