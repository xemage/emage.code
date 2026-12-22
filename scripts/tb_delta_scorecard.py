#!/usr/bin/env python3
"""Scorecard builder for ``scripts/tb-delta.sh`` (T992, schema v2).

Reads two finished Harbor job folders (arm A and arm B) and writes one JSON
scorecard. Cost, input tokens and turns come first under ``"primary"``: with
25 tasks (or 10) a score difference is noise, a cost difference is not. The
reward difference is kept under ``"guard"`` and is only a check that the score
did not collapse.

Inputs per trial (Harbor 0.21.0):

* ``<trial>/result.json``: ``task_name``, ``verifier_result.rewards``,
  ``exception_info``, ``started_at``, ``finished_at`` and ``agent_result``
  with ``n_input_tokens`` (includes cache), ``n_cache_tokens``,
  ``n_output_tokens`` and ``cost_usd``. Each of the four can be ``null``.
* ``<trial>/agent/claude-code.txt``: Claude Code ``stream-json`` output, one
  JSON object per line. The ``system``/``init`` line lists ``mcp_servers``
  (``name`` and ``status``); ``result`` lines have ``num_turns``,
  ``is_error``, ``stop_reason`` and ``terminal_reason``; ``assistant`` lines
  have ``message.model``; ``system`` lines with the subtype
  ``model_refusal_fallback`` or ``model_refusal_no_fallback`` tell that the
  model's safeguards declined (T1011).

Turns: a log can hold more than one ``result`` line (a refusal, then a
fallback model carries on). The turns of all ``result`` lines are added; the
pilot of plan-239 took the last line only and recorded 1 turn for a trial
with 26. A ``result`` line whose ``num_turns`` is not a plain number makes the
trial's turns ``None`` (unknown), never a smaller number.

Refusals (T1011, additive fields of each trial row): ``model_refused`` (a
refusal event or a refusal stop reason is in the log), ``ended_by_refusal``
(the last ``result`` line is a refusal, or a refusal without fallback came
and no ``result`` line says the trial went on) and ``models_answered`` (sorted
names from ``message.model`` of ``assistant`` lines; ``<synthetic>`` is not a
model; helper models that appear only in ``modelUsage`` are left out; a name
that does not match ``MODEL_RE`` is listed as ``(invalid)``). All three are
``None`` for a trial without a log. Free text of the log is never copied.

A trial without the log gives ``turns`` of ``None`` and no MCP servers.
``config.agent.model_name`` of ``result.json`` is the model of the trial.

``compare`` uses only the tasks for which every trial of BOTH arms has the
number: a trial without a number would otherwise make one arm look cheaper.
``check_arm`` tells whether a finished job folder can be reused as arm A.
The module needs neither Harbor, nor a container, nor the network.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import statistics
import sys
from pathlib import Path

SCHEMA_VERSION = "tb-delta-scorecard-v2"
LOG_RELATIVE_PATH = Path("agent") / "claude-code.txt"
TOKEN_FIELDS = ("n_input_tokens", "n_cache_tokens", "n_output_tokens")


def _load_json(path: Path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _first_reward(trial: dict):
    rewards = (trial.get("verifier_result") or {}).get("rewards") or {}
    if "reward" in rewards:
        return rewards["reward"]
    if rewards:
        return next(iter(rewards.values()))
    return None


def _seconds(trial: dict):
    started, finished = trial.get("started_at"), trial.get("finished_at")
    if not (started and finished):
        return None
    try:
        t0 = datetime.datetime.fromisoformat(started.replace("Z", "+00:00"))
        t1 = datetime.datetime.fromisoformat(finished.replace("Z", "+00:00"))
    except ValueError:
        return None
    return (t1 - t0).total_seconds()


MAX_NUMBER = 1e12  # above any real cost, token count or turn count
MAX_LOG_LINE = 10_000_000  # characters; a longer line is read in pieces
MAX_LOG_LINES = 1_000_000  # lines (or pieces of a long line) read per log
MAX_SERVERS = 100
MAX_MODELS = 20
SYNTHETIC_MODEL = "<synthetic>"  # Claude Code's placeholder, not a model
REFUSAL_SUBTYPES = ("model_refusal_fallback", "model_refusal_no_fallback")
MODEL_RE = re.compile(r"[a-z0-9][a-z0-9._:-]{0,63}(?:\[[a-z0-9]{1,8}\])?")
LABEL_RE = re.compile(r"[A-Za-z0-9 .:_-]{1,64}")


def _clean(value):
    """A number the container may have written; None unless it is a real number
    from 0 to MAX_NUMBER (no text, bool, NaN, infinity or negative value)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value if 0 <= value <= MAX_NUMBER else None


def _label(value) -> str:
    """A short plain label; anything else becomes "(invalid)"."""
    return value if isinstance(value, str) and LABEL_RE.fullmatch(value) else "(invalid)"


def _events(handle):
    """The JSON objects of a stream-json log; unreadable lines are skipped and
    at most MAX_LOG_LINES lines (or pieces of a long line) are read."""
    for _ in range(MAX_LOG_LINES):
        line = handle.readline(MAX_LOG_LINE)
        if not line:
            return
        try:
            event = json.loads(line)
        except (ValueError, RecursionError):
            continue
        if isinstance(event, dict):
            yield event


def _refusal_marked(result: dict) -> bool:
    """A result line that says the model refused (stop or terminal reason)."""
    if result.get("stop_reason") == "refusal":
        return True
    reason = result.get("terminal_reason")
    return isinstance(reason, str) and "refusal" in reason.lower()


class _LogFacts:
    """What one stream-json log says; ``add`` takes the events in order."""

    def __init__(self):
        self.servers: dict = {}
        self.turns = None
        self.turns_unknown = False
        self.refusal_event = False
        self.no_fallback = False
        self.result_marked = False
        self.last_result = None
        self.models: set = set()

    def add(self, event: dict) -> None:
        kind = event.get("type")
        if kind == "system":
            self._system(event)
        elif kind == "assistant":
            self._assistant(event)
        elif kind == "result":
            self._result(event)

    def _system(self, event: dict) -> None:
        subtype = event.get("subtype")
        if subtype in REFUSAL_SUBTYPES:
            self.refusal_event = True
            self.no_fallback = self.no_fallback or subtype == "model_refusal_no_fallback"
        elif subtype == "init":
            listed = event.get("mcp_servers")
            for server in listed if isinstance(listed, list) else []:
                if len(self.servers) < MAX_SERVERS and isinstance(server, dict) and "name" in server:
                    self.servers[_label(server["name"])] = _label(server.get("status"))

    def _assistant(self, event: dict) -> None:
        message = event.get("message")
        name = message.get("model") if isinstance(message, dict) else None
        if not isinstance(name, str) or name == SYNTHETIC_MODEL:
            return
        if len(self.models) < MAX_MODELS:
            self.models.add(name if MODEL_RE.fullmatch(name) else "(invalid)")

    def _result(self, event: dict) -> None:
        self.last_result = event
        self.result_marked = self.result_marked or _refusal_marked(event)
        if "num_turns" not in event:
            return
        number = _clean(event["num_turns"])
        if number is None:
            self.turns_unknown = True
        else:
            self.turns = (self.turns or 0) + number

    def ended_by_refusal(self) -> bool:
        last = self.last_result
        if last is not None and _refusal_marked(last):
            return True
        failed = last is None or last.get("is_error") is True
        return self.no_fallback and failed

    def as_dict(self) -> dict:
        ended = self.ended_by_refusal()
        return {
            "turns": None if self.turns_unknown else self.turns,
            "servers": self.servers,
            "model_refused": self.refusal_event or self.result_marked or ended,
            "ended_by_refusal": ended,
            "models_answered": sorted(self.models),
        }


def _read_log(log_path: Path):
    """The facts of a stream-json log as a dict (turns, servers, model_refused,
    ended_by_refusal, models_answered), or None when there is no log."""
    if log_path.is_symlink() or not log_path.is_file():
        return None
    facts = _LogFacts()
    with open(log_path, encoding="utf-8", errors="replace") as handle:
        for event in _events(handle):
            facts.add(event)
    return facts.as_dict()


def _bare(name):
    """Task or model name without a ``terminal-bench/`` or ``anthropic/`` prefix."""
    return name.rsplit("/", 1)[-1] if isinstance(name, str) else name


def _model_of(trial: dict):
    agent = (trial.get("config") or {}).get("agent") or {}
    return _bare(agent.get("model_name"))


def read_trial(trial_dir: Path) -> dict:
    """Read ``result.json`` and ``agent/claude-code.txt`` of one trial."""
    trial_dir = Path(trial_dir)
    trial = _load_json(trial_dir / "result.json")
    agent_result = trial.get("agent_result") or {}
    facts = _read_log(trial_dir / LOG_RELATIVE_PATH) or {}
    return {
        "trial_name": trial.get("trial_name"),
        "task": _bare(trial.get("task_name")),
        "model": _model_of(trial),
        "agent": (trial.get("agent_info") or {}).get("name"),
        "reward": _first_reward(trial),
        "seconds": _seconds(trial),
        "n_input_tokens": _clean(agent_result.get("n_input_tokens")),
        "n_cache_tokens": _clean(agent_result.get("n_cache_tokens")),
        "n_output_tokens": _clean(agent_result.get("n_output_tokens")),
        "cost_usd": _clean(agent_result.get("cost_usd")),
        "turns": _clean(facts.get("turns")),
        "mcp_servers": facts.get("servers", {}),
        "model_refused": facts.get("model_refused"),
        "ended_by_refusal": facts.get("ended_by_refusal"),
        "models_answered": facts.get("models_answered"),
        "exception": trial.get("exception_info") or None,
    }


def _has_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _trial_row(trial: dict) -> dict:
    keys = ("task", "reward", "seconds", "n_input_tokens", "n_cache_tokens",
            "n_output_tokens", "cost_usd", "turns", "model", "model_refused",
            "ended_by_refusal", "models_answered")
    row = {key: trial[key] for key in keys}
    row["errored"] = bool(trial["exception"])
    return row


def _sum_or_none(values: list):
    """Sum of the numbers in values; None when there is no number at all."""
    numbers = [v for v in values if _has_number(v)]
    return sum(numbers) if numbers else None


def _mcp_statuses(trials: list) -> dict:
    merged: dict = {}
    for trial in trials:
        for name, status in trial["mcp_servers"].items():
            merged.setdefault(name, set()).add(status)
    return merged


def summarize_arm(job_dir: Path, name: str) -> dict:
    """All trials of one arm: the v1 keys plus tokens, turns and MCP statuses."""
    job_dir = Path(job_dir)
    summary_path = job_dir / "result.json"
    summary = _load_json(summary_path) if summary_path.is_file() else {}
    trials = [read_trial(p.parent) for p in sorted(job_dir.glob("*/result.json"))]
    rewards = [t["reward"] for t in trials if t["reward"] is not None]
    result = {
        "agent": name,
        "job_dir": str(job_dir),
        "job_summary_stats": summary.get("stats"),
        "n_trials": len(trials),
        "n_trials_with_reward": len(rewards),
        "errored_trials": [
            {"trial_name": t["trial_name"], "exception": t["exception"],
             "ended_by_refusal": t["ended_by_refusal"]}
            for t in trials
            if t["exception"]
        ],
        "n_trials_with_refusal": sum(1 for t in trials if t["model_refused"] is True),
        "n_trials_ended_by_refusal": sum(
            1 for t in trials if t["ended_by_refusal"] is True),
        "rewards": rewards,
        "mean_reward": statistics.fmean(rewards) if rewards else None,
        "stdev_reward": statistics.pstdev(rewards) if len(rewards) > 1 else 0.0,
        "elapsed_seconds_per_trial": [
            t["seconds"] for t in trials if t["seconds"] is not None
        ],
        "cost_usd_total": _sum_or_none([t["cost_usd"] for t in trials]),
        "n_trials_with_cost": sum(1 for t in trials if _has_number(t["cost_usd"])),
        "turns": _sum_or_none([t["turns"] for t in trials]),
        "mcp_servers": _mcp_statuses(trials),
        "trials": [_trial_row(t) for t in trials],
    }
    for field in TOKEN_FIELDS:
        result[field] = _sum_or_none([t[field] for t in trials])
    return result


def _per_task(trials: list, field: str) -> dict:
    """task -> list of the field's values over the task's trials."""
    grouped: dict = {}
    for trial in trials:
        grouped.setdefault(trial["task"], []).append(trial.get(field))
    return grouped


def _common_tasks(arm_a: dict, arm_b: dict, field: str) -> tuple:
    """(values of A by task, values of B by task, tasks where every trial of
    both arms has the number)."""
    a = _per_task(arm_a.get("trials") or [], field)
    b = _per_task(arm_b.get("trials") or [], field)
    common = sorted(
        task for task in a.keys() & b.keys()
        if all(_has_number(v) for v in a[task] + b[task])
    )
    return a, b, common


def _over(values: dict, tasks: list) -> list:
    return [v for task in tasks for v in values[task]]


def _ratio_over_common(arm_a: dict, arm_b: dict, field: str) -> tuple:
    """(sum of B / sum of A over the common tasks, number of tasks)."""
    a, b, common = _common_tasks(arm_a, arm_b, field)
    divisor = sum(_over(a, common))
    if not common or divisor == 0:
        return None, len(common)
    return sum(_over(b, common)) / divisor, len(common)


def _reward_difference(arm_a: dict, arm_b: dict) -> tuple:
    a, b, common = _common_tasks(arm_a, arm_b, "reward")
    if not common:
        return None, 0
    mean_a = statistics.fmean(_over(a, common))
    mean_b = statistics.fmean(_over(b, common))
    return mean_b - mean_a, len(common)


def compare(arm_a: dict, arm_b: dict) -> dict:
    """B/A ratios of cost, input tokens and turns, and the reward difference
    B - A, each over the tasks where every trial of both arms has the number.

    ``n_tasks_compared`` holds the number of tasks behind each value.
    """
    cost, n_cost = _ratio_over_common(arm_a, arm_b, "cost_usd")
    tokens, n_tokens = _ratio_over_common(arm_a, arm_b, "n_input_tokens")
    turns, n_turns = _ratio_over_common(arm_a, arm_b, "turns")
    reward, n_reward = _reward_difference(arm_a, arm_b)
    return {
        "cost_ratio_b_to_a": cost,
        "input_tokens_ratio_b_to_a": tokens,
        "turns_ratio_b_to_a": turns,
        "mean_reward_b_minus_a": reward,
        "n_tasks_compared": {"cost": n_cost, "input_tokens": n_tokens,
                             "turns": n_turns, "reward": n_reward},
    }


def _model_problems(trials: list, model: str) -> list:
    wanted = _bare(model)
    problems = []
    for trial in trials:
        if trial["model"] is None:
            problems.append(f"trial {trial['trial_name']}: no model recorded")
        elif trial["model"] != wanted:
            problems.append(
                f"trial {trial['trial_name']}: model {trial['model']} is not {wanted}"
            )
    return problems


def _task_problems(trials: list, tasks: list, k: int) -> list:
    counts: dict = {}
    for trial in trials:
        counts[trial["task"]] = counts.get(trial["task"], 0) + 1
    wanted = {_bare(t) for t in tasks}
    problems = [f"task {t} is missing" for t in sorted(wanted - counts.keys())]
    problems += [f"task {t} is not selected" for t in sorted(counts.keys() - wanted)]
    problems += [
        f"task {t}: {n} trials, expected {k}"
        for t, n in sorted(counts.items()) if t in wanted and n != k
    ]
    return problems


def check_arm(job_dir: Path, model: str, tasks: list, k: int) -> list:
    """Problems that make a finished job folder unusable as arm A (empty list
    when it matches). A trial without a model field is a problem."""
    trials = [read_trial(p.parent) for p in sorted(Path(job_dir).glob("*/result.json"))]
    if not trials:
        return [f"no trial result.json under {job_dir}"]
    wrong = [f"trial {t['trial_name']}: agent {t['agent']} is not claude-code"
             for t in trials if t["agent"] != "claude-code"]
    return wrong + _model_problems(trials, model) + _task_problems(trials, tasks, k)


# (flag, argparse keyword arguments); the order is the order in --help.
_OPTIONS = (
    ("--job-a", {"help": "arm A job folder"}),
    ("--job-b", {"help": "arm B job folder"}),
    ("--out", {"help": "scorecard JSON file to write"}),
    ("--run-out-dir", {"default": None}),
    ("--model", {"default": None}),
    ("--tier", {"default": None}),
    ("--k", {"type": int, "default": None}),
    ("--max-budget-seconds", {"type": int, "default": None}),
    ("--max-budget-usd", {"type": float, "default": None}),
    ("--subset", {"help": "tb-subset.json", "default": None}),
    ("--agent-a", {"default": "claude-code"}),
    ("--agent-b", {"default": "scripts.tb_delta_agent:EmageCodeClaudeCode"}),
    ("--projection-commit", {"default": None}),
    ("--print-cost-of", {"metavar": "JOBDIR", "default": None,
                         "help": "print '<summed cost_usd or null> <trials with "
                                 "cost> <trials>' of a job folder and exit"}),
    ("--check-arm", {"metavar": "JOBDIR", "default": None,
                     "help": "with --model, --tasks (comma separated) and --k: "
                             "print the problems of a job folder reused as arm "
                             "A, one per line; exit 1 if there is one"}),
    ("--tasks", {"default": None}),
)


def parse_args(argv: list) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for flag, kwargs in _OPTIONS:
        parser.add_argument(flag, **kwargs)
    return parser.parse_args(argv)


def _json_default(value):
    if isinstance(value, (set, frozenset)):
        return sorted(value)
    raise TypeError(f"not JSON serializable: {type(value).__name__}")


def _build(args: argparse.Namespace, arm_a: dict, arm_b: dict) -> dict:
    result = compare(arm_a, arm_b)
    subset = _load_json(Path(args.subset)) if args.subset else {}
    return {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "runner": "scripts/tb-delta.sh",
        "dataset": "terminal-bench/terminal-bench-2",
        "subset_ref": "docs/benchmarks/tb-subset.json",
        "subset_frozen_at": subset.get("frozen_at"),
        "projection_commit": args.projection_commit,
        "k": args.k,
        "model": {"name": args.model, "tier": args.tier},
        "primary": {
            "cost_ratio_b_to_a": result["cost_ratio_b_to_a"],
            "input_tokens_ratio_b_to_a": result["input_tokens_ratio_b_to_a"],
            "turns_ratio_b_to_a": result["turns_ratio_b_to_a"],
            "n_tasks_compared": {
                key: result["n_tasks_compared"][key]
                for key in ("cost", "input_tokens", "turns")
            },
            "note": "Cost first, then input tokens and turns (B divided by "
                    "A, over the tasks where every trial of both arms has "
                    "the number; null when there is none or A is 0).",
        },
        "guard": {
            "mean_reward_b_minus_a": result["mean_reward_b_minus_a"],
            "n_tasks_compared": result["n_tasks_compared"]["reward"],
            "note": "A check only. With few tasks a reward difference is "
                    "noise; a lower B is a reason to read single tasks.",
        },
        "spread": {
            "arm_a_stdev": arm_a["stdev_reward"],
            "arm_b_stdev": arm_b["stdev_reward"],
        },
        "arms": {"A": arm_a, "B": arm_b},
        "max_budget_seconds": args.max_budget_seconds,
        "max_budget_usd": args.max_budget_usd,
        "run_artifacts_dir": args.run_out_dir,
    }


def _print_cost(job_dir: Path) -> int:
    """For the money guard: a trial with cost 0 counts as a trial without cost."""
    arm = summarize_arm(job_dir, "")
    costs = [t["cost_usd"] for t in arm["trials"] if t["cost_usd"]]
    shown = f"{sum(costs):.6f}" if costs else "null"
    print(f"{shown} {len(costs)} {arm['n_trials']}")
    return 0


def _print_problems(args: argparse.Namespace) -> int:
    if not (args.model and args.tasks and args.k):
        print("error: --check-arm needs --model, --tasks and --k", file=sys.stderr)
        return 1
    tasks = [t for t in args.tasks.split(",") if t]
    problems = check_arm(Path(args.check_arm), args.model, tasks, args.k)
    for problem in problems:
        print(problem)
    return 1 if problems else 0


def main(argv: list) -> int:
    args = parse_args(argv)
    if args.print_cost_of:
        return _print_cost(Path(args.print_cost_of))
    if args.check_arm:
        return _print_problems(args)
    if not (args.job_a and args.job_b and args.out):
        print("error: --job-a, --job-b and --out are required", file=sys.stderr)
        return 1
    arm_a = summarize_arm(Path(args.job_a), args.agent_a)
    arm_b = summarize_arm(Path(args.job_b), args.agent_b)
    scorecard = _build(args, arm_a, arm_b)
    text = json.dumps(scorecard, indent=2, default=_json_default)
    Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
