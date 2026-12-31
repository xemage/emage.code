"""T992: scripts/tb_delta_agent.py uploads what emage.code installs.

Harbor is replaced by stub modules in ``sys.modules``; no Harbor, container or
network is needed.
"""
from __future__ import annotations

import asyncio
import importlib.util
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

from tests._helpers.repo import repo_root

AGENT_PATH = repo_root() / "scripts" / "tb_delta_agent.py"
ENV_NAME = "TB_DELTA_PROJECTION_ROOT"


class StubEnvironment:
    def __init__(self):
        self.dirs: list = []
        self.files: list = []

    async def upload_dir(self, source, target):
        self.dirs.append((Path(source), target))

    async def upload_file(self, source, target):
        self.files.append((Path(source), target))


class StubClaudeCode:
    setup_calls = 0

    async def setup(self, environment):
        StubClaudeCode.setup_calls += 1


def _stub_modules() -> dict:
    claude = types.ModuleType("harbor.agents.installed.claude_code")
    claude.ClaudeCode = StubClaudeCode
    base = types.ModuleType("harbor.environments.base")
    base.BaseEnvironment = StubEnvironment
    return {"harbor.agents.installed.claude_code": claude,
            "harbor.environments.base": base}


def load_agent_module():
    spec = importlib.util.spec_from_file_location("tb_delta_agent_under_test", AGENT_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def make_projection(root: Path, skip: str | None = None) -> None:
    (root / ".claude" / "agents").mkdir(parents=True)
    (root / ".claude" / "agents" / "x.md").write_text("x")
    for name in (".mcp.json", "AGENTS.md", "CLAUDE.md"):
        if name != skip:
            (root / name).write_text("{}")


class AgentSetupTests(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.dict(sys.modules, _stub_modules())
        patcher.start()
        self.addCleanup(patcher.stop)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        StubClaudeCode.setup_calls = 0
        self.module = load_agent_module()

    def run_setup(self, env_value):
        env = {k: v for k, v in os.environ.items() if k != ENV_NAME}
        if env_value is not None:
            env[ENV_NAME] = env_value
        stub = StubEnvironment()
        with mock.patch.dict(os.environ, env, clear=True):
            asyncio.run(self.module.EmageCodeClaudeCode().setup(stub))
        return stub

    def test_four_uploads(self):
        make_projection(self.root)
        stub = self.run_setup(str(self.root))
        self.assertEqual(stub.dirs, [(self.root / ".claude", "/app/.claude")])
        self.assertEqual(
            stub.files,
            [(self.root / ".mcp.json", "/app/.mcp.json"),
             (self.root / "AGENTS.md", "/app/AGENTS.md"),
             (self.root / "CLAUDE.md", "/app/CLAUDE.md")],
        )
        self.assertEqual(StubClaudeCode.setup_calls, 1)

    def test_missing_file_raises_and_uploads_nothing(self):
        make_projection(self.root, skip="AGENTS.md")
        stub = StubEnvironment()
        with mock.patch.dict(os.environ, {ENV_NAME: str(self.root)}):
            with self.assertRaises(FileNotFoundError) as ctx:
                asyncio.run(self.module.EmageCodeClaudeCode().setup(stub))
        self.assertIn("AGENTS.md", str(ctx.exception))
        self.assertEqual((stub.dirs, stub.files), ([], []))

    def test_missing_claude_folder_raises(self):
        for name in (".mcp.json", "AGENTS.md", "CLAUDE.md"):
            (self.root / name).write_text("{}")
        with self.assertRaises(FileNotFoundError):
            self.run_setup(str(self.root))

    def test_unset_variable_raises_value_error_naming_it(self):
        with self.assertRaises(ValueError) as ctx:
            self.run_setup(None)
        self.assertIn(ENV_NAME, str(ctx.exception))

    def test_empty_relative_and_missing_folder_raise_value_error(self):
        make_projection(self.root)
        for value in ("", "relative/path", str(self.root / "does-not-exist")):
            with self.subTest(value=value):
                with self.assertRaises(ValueError) as ctx:
                    self.run_setup(value)
                self.assertIn(ENV_NAME, str(ctx.exception))

    def test_file_instead_of_folder_raises_value_error(self):
        make_projection(self.root)
        with self.assertRaises(ValueError):
            self.run_setup(str(self.root / "AGENTS.md"))

    def test_name_unchanged(self):
        self.assertEqual(self.module.EmageCodeClaudeCode.name(), "emage-code-claude-code")


if __name__ == "__main__":
    unittest.main()
