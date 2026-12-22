"""Ceiling for the instructions that every session loads (plan-237, T982).

A change that makes AGENTS.md or an always-loaded rule longer than the ceiling
fails here. Shorten the text, move it to the agent, skill or wiki page that
needs it, or raise the ceiling in tests/_baselines/context-size.json in the
same merge request and say why there.
"""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINE = ROOT / "tests/_baselines/context-size.json"


def load_script():
    spec = importlib.util.spec_from_file_location("context_size", ROOT / "scripts/context_size.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestContextSize(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.script = load_script()
        cls.ceilings = json.loads(BASELINE.read_text(encoding="utf-8"))["max_chars"]

    def test_always_loaded_text_stays_under_the_ceiling(self):
        sizes = self.script.measure(ROOT)
        self.assertEqual(sorted(sizes), sorted(self.ceilings))
        for platform, files in sizes.items():
            with self.subTest(platform=platform):
                self.assertLessEqual(sum(files.values()), self.ceilings[platform], files)

    def test_only_unscoped_rules_count(self):
        with tempfile.TemporaryDirectory() as folder:
            rules = Path(folder)
            (rules / "always.md").write_text('---\npaths: "**"\n---\nabcde', encoding="utf-8")
            (rules / "scoped.md").write_text('---\npaths: "**/*.py"\n---\nabcde', encoding="utf-8")
            (rules / "no-paths.md").write_text("---\ndescription: x\n---\nabc", encoding="utf-8")
            (rules / "plain.md").write_text("ab", encoding="utf-8")
            self.assertEqual(
                self.script.always_loaded_rules(rules),
                {"always.md": 5, "no-paths.md": 3, "plain.md": 2},
            )

    def test_descriptions_count_unless_only_the_user_starts_the_command(self):
        with tempfile.TemporaryDirectory() as folder:
            commands = Path(folder) / "commands"
            commands.mkdir()
            (commands / "a.md").write_text('---\ndescription: "abcde"\n---\nx', encoding="utf-8")
            (commands / "b.md").write_text('---\ndescription: "abc"\ndisable-model-invocation: true\n---\nx', encoding="utf-8")
            self.assertEqual(self.script.listed_descriptions(Path(folder)),
                             {"agents (descriptions)": 0, "skills (descriptions)": 0, "commands (descriptions)": 5})

    def test_commands_that_agents_must_run_stay_visible(self):
        commands = ROOT / "implementation/.claude/commands"
        for name in ("validate-tasks", "discover-skills", "security-audit", "evaluate-poc", "consolidate-memory"):
            with self.subTest(command=name):
                self.assertNotIn("disable-model-invocation", (commands / f"{name}.md").read_text(encoding="utf-8"))

    def test_no_server_loads_its_tools_in_every_session(self):
        servers = json.loads((ROOT / "implementation/.mcp.json").read_text(encoding="utf-8"))["mcpServers"]
        self.assertEqual({name for name, server in servers.items() if server.get("alwaysLoad") is not False}, set())

    def test_a_longer_rule_is_measured(self):
        before = self.script.always_loaded_rules(ROOT / "implementation/.claude/rules")
        self.assertIn("git-workflow.md", before)
        self.assertGreater(min(before.values()), 0)


if __name__ == "__main__":
    unittest.main()
