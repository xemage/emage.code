#!/usr/bin/env python3
"""Measure the project instructions that every session and subagent loads.

Counts characters, not tokens: the rendered AGENTS.md, CLAUDE.md (Claude Code
only) and every rule without a path scope. Tokens are shown as characters / 4,
an estimate. tests/functional/test_context_size.py holds the ceilings.

    python3 scripts/context_size.py [--root DIR] [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ALWAYS = "**"
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)
PATHS_LINE = re.compile(r'^paths: "(.*)"$', re.M)


def render_agents(root: Path) -> str:
    """Return AGENTS.md as the installer writes it for all platforms."""
    with tempfile.TemporaryDirectory() as folder:
        dest = Path(folder) / "AGENTS.md"
        subprocess.run(
            [sys.executable, str(root / "scripts/render_installed_agents.py"),
             "--source", str(root / "implementation/AGENTS.md"),
             "--dest", str(dest), "--platform", "all"],
            check=True,
        )
        return dest.read_text(encoding="utf-8")


def always_loaded_rules(rules_dir: Path) -> dict[str, int]:
    """Map each rule that loads at session start to its size without frontmatter."""
    sizes = {}
    for path in sorted(rules_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        head = FRONTMATTER.match(text)
        scope = PATHS_LINE.search(head.group(1)) if head else None
        if scope is None or scope.group(1) == ALWAYS:
            sizes[path.name] = len(text) - (head.end() if head else 0)
    return sizes


def measure(root: Path) -> dict[str, dict[str, int]]:
    """Return {platform: {file: characters}} for Claude Code and Opencode."""
    agents = len(render_agents(root))
    claude = {"AGENTS.md": agents, "CLAUDE.md": len((root / "CLAUDE.md").read_text(encoding="utf-8"))}
    claude.update(always_loaded_rules(root / "implementation/.claude/rules"))
    opencode_dir = root / "implementation/.opencode"
    listed = json.loads((opencode_dir / "opencode.json").read_text(encoding="utf-8"))["instructions"]
    opencode = {"AGENTS.md": agents}
    opencode.update({name: len((opencode_dir / name).read_text(encoding="utf-8")) for name in listed})
    return {"claude-code": claude, "opencode": opencode}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--json", action="store_true", help="print the totals in characters as JSON")
    args = parser.parse_args(argv)
    sizes = measure(args.root.resolve())
    if args.json:
        print(json.dumps({name: sum(files.values()) for name, files in sizes.items()}))
        return 0
    for name, files in sizes.items():
        for file, chars in files.items():
            print(f"{chars:8d} chars {round(chars / 4):7d} tokens  {name}  {file}")
        total = sum(files.values())
        print(f"{total:8d} chars {round(total / 4):7d} tokens  {name}  TOTAL")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
