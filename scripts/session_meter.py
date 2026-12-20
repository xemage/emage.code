#!/usr/bin/env python3
"""Print one line of measured use per agent of a Claude Code session.

Reads the local session logs (~/.claude/projects/<folder>/) and prints turns,
context, tokens, estimated cost at list prices and time. It prints numbers, the
agent type and the short task label only, never message text, and sends nothing.

    python3 scripts/session_meter.py [--project-dir DIR] [--session ID] [--match TEXT]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

# US dollars per million tokens: input, cache read, 5-minute cache write,
# 1-hour cache write, output. Anthropic list prices, read on 2026-12-20. Haiku
# 5.5 has a higher card for prompts above 100,000 tokens (LONG_PROMPT).
PRICES = {
    "claude-fable-5-2": (8.00, 0.20, 10.00, 16.00, 40.00),
    "claude-opus-5-5": (4.00, 0.20, 5.00, 8.00, 20.00),
    "claude-opus-5": (5.00, 0.50, 6.25, 10.00, 25.00),
    "claude-sonnet-5-5": (2.00, 0.10, 2.50, 4.00, 10.00),
    "claude-sonnet-5": (2.00, 0.20, 2.50, 4.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.01, 0.125, 0.20, 0.50),
}
LONG_PROMPT = {"claude-haiku-5-5": (100_000, (0.50, 0.05, 0.625, 1.00, 2.50))}


def read_turns(log: Path) -> list[dict]:
    """Return the last record of every model response (a log repeats them)."""
    turns: dict[str, dict] = {}
    with log.open(encoding="utf-8") as lines:
        for line in lines:
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue  # the last line of a running session can be cut off
            message = record.get("message") if isinstance(record, dict) else None
            if not isinstance(message, dict) or record.get("type") != "assistant":
                continue
            if message.get("usage") and message.get("model") != "<synthetic>":
                turns[message.get("id") or str(len(turns))] = record
    return list(turns.values())


def split_usage(usage: dict) -> tuple[int, int, int, int, int]:
    """Return input, cache read, 5-minute write, 1-hour write and output tokens."""
    written = usage.get("cache_creation_input_tokens") or 0
    hour = (usage.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0
    return (usage.get("input_tokens") or 0, usage.get("cache_read_input_tokens") or 0,
            written - hour, hour, usage.get("output_tokens") or 0)


def cost_of(model: str, parts: tuple[int, int, int, int, int]) -> float | None:
    """Return the list price of one response, or None for a model without a price."""
    name = re.sub(r"-\d{8}$", "", model)
    if name not in PRICES:
        return None
    limit, long_prices = LONG_PROMPT.get(name, (None, None))
    prices = long_prices if limit and sum(parts[:4]) > limit else PRICES[name]
    return sum(count * price for count, price in zip(parts, prices)) / 1_000_000


def summarize(turns: list[dict]) -> dict:
    """Add up the turns of one agent."""
    parts = [split_usage(turn["message"]["usage"]) for turn in turns]
    costs = [cost_of(turn["message"].get("model", ""), part) for turn, part in zip(turns, parts)]
    times = [datetime.fromisoformat(turn["timestamp"].replace("Z", "+00:00")) for turn in turns]
    return {
        "turns": len(turns),
        "context": sum(parts[-1][:4]),
        "input": sum(sum(part[:4]) for part in parts),
        "cached": sum(part[1] for part in parts),
        "output": sum(part[4] for part in parts),
        "cost": None if None in costs else sum(costs),
        "minutes": (max(times) - min(times)).total_seconds() / 60,
    }


def format_line(label: str, use: dict) -> str:
    cost = "cost n/a (no price for the model)" if use["cost"] is None else f"~${use['cost']:.2f}"
    return (f"[meter] {label} | turns {use['turns']} | context {use['context']:,} tokens"
            f" | in {use['input']:,} (cached {use['cached']:,}) out {use['output']:,}"
            f" | {cost} | {use['minutes']:.0f} min")


def label_of(log: Path) -> str:
    """Return "<agent type>: <task label>" from the file beside a subagent log."""
    meta_file = log.with_suffix(".meta.json")
    if not meta_file.is_file():
        return "main session"
    meta = json.loads(meta_file.read_text(encoding="utf-8"))
    label = f"{meta.get('agentType', 'agent')}: {str(meta.get('description', ''))[:60]}"
    return "".join(char if char.isprintable() else " " for char in label)


def find_session(project_dir: Path, session: str | None) -> Path:
    """Return the main log of the named session, or of the newest one."""
    logs = sorted(project_dir.glob("*.jsonl"), key=lambda path: path.stat().st_mtime)
    if session:
        logs = [path for path in logs if path.stem == session]
    if not logs:
        raise FileNotFoundError(f"no session log in {project_dir}")
    return logs[-1]


def default_project_dir() -> Path:
    folder = re.sub(r"[^A-Za-z0-9]", "-", str(Path.cwd()))
    return Path.home() / ".claude/projects" / folder


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--project-dir", type=Path, default=None, help="default: the folder of the current directory")
    parser.add_argument("--session", help="session id; default: the newest session")
    parser.add_argument("--match", default="", help="only agents whose label contains this text, for example T982")
    args = parser.parse_args(argv)
    try:
        main_log = find_session(args.project_dir or default_project_dir(), args.session)
    except FileNotFoundError as error:
        print(f"session_meter: {error}; pass --project-dir", file=sys.stderr)
        return 1
    for log in [main_log, *sorted((main_log.with_suffix("") / "subagents").glob("agent-*.jsonl"))]:
        label, turns = label_of(log), read_turns(log)
        if turns and args.match in label:
            print(format_line(label, summarize(turns)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
