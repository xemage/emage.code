"""Codex and Antigravity projections (ADR-019): what the generator writes, checked against the vendors' documentation.

The key and name lists below were read on 2026-12-22: Codex from https://developers.openai.com/codex/config-schema.json
(CLI 0.179.0) and its "Subagents" and "Rules" pages, Antigravity from https://antigravity.google/docs (CLI 1.6.2).
"""
import ast
import json
import re
import shutil
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IMPL = ROOT / "implementation"
CODEX, AGENTS = IMPL / ".codex", IMPL / ".agents"
SOURCE_AGENTS = sorted((IMPL / "knowledge/agents").glob("*.md"))

CODEX_SERVER_KEYS = {"command", "args", "env", "env_vars", "url", "http_headers", "env_http_headers", "bearer_token_env_var",
                     "default_tools_approval_mode", "enabled_tools", "disabled_tools"}
CODEX_FEATURES_OFF = {"apps": False, "plugins": False, "request_permissions_tool": False}
ANTIGRAVITY_SERVER_KEYS = {"command", "args", "env", "serverUrl", "headers", "disabledTools"}
# Names documented for hooks ("Supported tools") or custom agents. An unknown name can hang an Antigravity agent.
ANTIGRAVITY_TOOLS = {"send_message", "read_file", "write_file", "edit_file", "run_command", "search_web", "invoke_subagent"}
TRIGGERS = {"always_on", "model_decision", "glob", "manual"}


def source_tools(path: Path) -> list[str]:
    line = re.search(r"^tools: \[(.*)\]$", path.read_text(encoding="utf-8"), re.M)
    return [t.strip() for t in line.group(1).split(",") if t.strip()]


def as_skills(text: str) -> str:
    """`/plan` in a source text is the skill `emage-plan` on both clients (TL-T1010-04)."""
    names = "|".join(sorted((p.stem for p in (IMPL / "knowledge/commands").glob("*.md")), key=len, reverse=True))
    text = re.sub(rf"`commands/({names})\.md`", r"`.agents/skills/emage-\1/SKILL.md`", text)
    return re.sub(rf"(?<![A-Za-z0-9_./>-])/({names})(?![A-Za-z0-9_/.-])", r"emage-\1", text)


def frontmatter(path: Path) -> tuple[dict, str]:
    """The generated subset of YAML: `key: "text"`, `key: true` and a block list."""
    _, head, body = path.read_text(encoding="utf-8").split("---\n", 2)
    data, key = {}, None
    for line in head.splitlines():
        if line.startswith("  - "):
            data[key].append(line[4:])
            continue
        key, _, value = line.partition(":")
        value = value.strip()
        data[key] = [] if value == "" else json.loads(value)
    return data, body


def servers_with(key: str) -> set[str]:
    """Server names of servers.yaml whose entry holds the line `    <key>`."""
    found, name = set(), None
    for line in (IMPL / "knowledge/mcp/servers.yaml").read_text(encoding="utf-8").splitlines():
        head = re.match(r"^  ([a-z][a-z0-9-]*):\s*$", line)
        name = head.group(1) if head else name
        if line.startswith(f"    {key}"):
            found.add(name)
    return found


class CodexTests(unittest.TestCase):
    def setUp(self):
        self.config = tomllib.loads((CODEX / "config.toml").read_text(encoding="utf-8"))

    def test_config_holds_only_documented_server_keys(self):
        self.assertEqual(set(self.config), {"mcp_servers"}, "no sandbox, approval or model setting may be generated (ADR-019 D5)")
        for name, server in self.config["mcp_servers"].items():
            with self.subTest(server=name):
                self.assertLessEqual(set(server), CODEX_SERVER_KEYS)
                self.assertEqual("command" in server, "url" not in server)

    def test_every_restricted_server_asks_before_each_call(self):
        servers = self.config["mcp_servers"]
        restricted = servers_with("denyUnlessGranted: true")
        self.assertIn("gitlab", restricted)
        for name in servers:
            with self.subTest(server=name):
                self.assertEqual(servers[name].get("default_tools_approval_mode"), "prompt" if name in restricted else None)
        self.assertIn("browser_evaluate", servers["playwright"]["disabled_tools"])

    def test_a_restricted_server_offers_only_what_some_agent_holds(self):
        """SEC-T1009-02: Codex has no tool list for one agent, so the server is cut to the union of all roles."""
        held: dict[str, set[str]] = {}
        for source in SOURCE_AGENTS:
            for token in source_tools(source):
                if token.startswith("mcp__"):
                    server, _, tool = token[len("mcp__"):].partition("__")
                    held.setdefault(server, set()).add(tool or "*")
        for name, server in self.config["mcp_servers"].items():
            with self.subTest(server=name):
                named = held.get(name, set())
                self.assertEqual(server.get("enabled_tools"), sorted(named) if named and "*" not in named else None)
        gitlab = self.config["mcp_servers"]["gitlab"]["enabled_tools"]
        self.assertGreater(len(gitlab), 30)
        for tool in ("merge_merge_request", "push_files", "create_tag", "create_release", "gitlab_api_request"):
            self.assertNotIn(tool, gitlab)

    def test_every_denied_tool_of_the_source_is_denied_on_both_clients(self):
        source = (IMPL / "knowledge/mcp/servers.yaml").read_text(encoding="utf-8")
        denied = [t.strip() for t in re.search(r"^    denyTools: \[(.*)\]$", source, re.M).group(1).split(",")]
        self.assertEqual(len(denied), 6)
        self.assertEqual(self.config["mcp_servers"]["playwright"]["disabled_tools"], denied)
        antigravity = json.loads((AGENTS / "mcp_config.json").read_text(encoding="utf-8"))["mcpServers"]
        self.assertEqual(antigravity["playwright"]["disabledTools"], denied)

    def test_no_value_from_the_environment_is_written_and_no_server_is_half_configured(self):
        text = (CODEX / "config.toml").read_text(encoding="utf-8")
        self.assertNotIn("${", text)
        self.assertNotIn("{env:", text)
        for left_out in ("cwso", "hindsight"):
            self.assertNotIn(left_out, self.config["mcp_servers"])
        self.assertIn("GITLAB_PERSONAL_ACCESS_TOKEN", self.config["mcp_servers"]["gitlab"]["env_vars"])
        self.assertEqual(self.config["mcp_servers"]["gitlab"]["env"], {"GITLAB_PERMISSION_MODE": "modify"})

    def test_every_agent_states_its_limits(self):
        self.assertEqual({p.stem for p in (CODEX / "agents").iterdir()}, {p.stem for p in SOURCE_AGENTS})
        for source in SOURCE_AGENTS:
            with self.subTest(agent=source.stem):
                agent = tomllib.loads((CODEX / "agents" / f"{source.stem}.toml").read_text(encoding="utf-8"))
                self.assertEqual(set(agent), {"name", "description", "developer_instructions", "features"})
                self.assertEqual(agent["features"], CODEX_FEATURES_OFF)
                self.assertEqual(agent["name"], source.stem)
                text, tools = agent["developer_instructions"], source_tools(source)
                self.assertIn("does not enforce these limits", text)
                may, must_not = (re.search(rf"^- You {w}: (.*)\.$", text, re.M) for w in ("may", "must not"))
                self.assertIn("edit files", (may if "edit" in tools else must_not).group(1))
                self.assertIn("run commands", (may if "execute" in tools else must_not).group(1))
                named = re.search(r"^- MCP tools you may call: (.*)\.$", text, re.M).group(1)
                self.assertEqual(re.findall(r"`([^`]+)`", named), [t for t in tools if t.startswith("mcp__")])
                body = as_skills(source.read_text(encoding="utf-8").split("---\n", 2)[2].strip())
                self.assertTrue(text.strip().endswith(body), "the body must survive TOML escaping unchanged")

    def test_agents_md_fits_the_default_limit(self):
        self.assertLess((IMPL / "AGENTS.md").stat().st_size, 32 * 1024)

    def test_command_rules_only_tighten_and_match_their_examples(self):
        tree = ast.parse((CODEX / "rules/emage-code.rules").read_text(encoding="utf-8"))
        rules = [{k.arg: ast.literal_eval(k.value) for k in node.value.keywords} for node in tree.body]
        self.assertGreaterEqual(len(rules), 9)

        def matches(pattern, command):
            words = command.split()
            return len(words) >= len(pattern) and all(w in p if isinstance(p, list) else w == p for p, w in zip(pattern, words))

        for rule in rules:
            with self.subTest(pattern=rule["pattern"]):
                self.assertIn(rule["decision"], ("prompt", "forbidden"))
                for command in rule["match"]:
                    self.assertTrue(matches(rule["pattern"], command), command)
                for command in rule["not_match"]:
                    self.assertFalse(matches(rule["pattern"], command), command)


class AntigravityTests(unittest.TestCase):
    def test_agents_hold_only_documented_tools_and_no_mcp_tool(self):
        self.assertEqual({p.stem for p in (AGENTS / "agents").iterdir()}, {p.stem for p in SOURCE_AGENTS})
        for source in SOURCE_AGENTS:
            with self.subTest(agent=source.stem):
                data, body = frontmatter(AGENTS / "agents" / source.name)
                tools = source_tools(source)
                self.assertEqual(data["name"], source.stem)
                self.assertTrue(data["tools"], "an empty list would give the default tools")
                self.assertIs(data["excludeDefaultComponents"], True, "without it the default tools are not excluded")
                self.assertIs(data["inheritMcp"], False, "the vendor's default is true")
                self.assertIn("send_message", data["tools"], "without the default tools an agent needs it to report")
                self.assertLessEqual(set(data["tools"]), ANTIGRAVITY_TOOLS)
                self.assertEqual("run_command" in data["tools"], "execute" in tools)
                self.assertEqual("write_file" in data["tools"], "edit" in tools)
                self.assertEqual("edit_file" in data["tools"], "edit" in tools)
                self.assertEqual("invoke_subagent" in data["tools"], "agent" in tools)
                self.assertIs(data["mainAgent"], source.stem in ("orchestrator", "poc-orchestrator"))
                self.assertIs(data["subagent"], True)
                # SEC-T1009-04: AGENTS.md may not reach an agent without the default components.
                note = body.split("# ", 2)[1] if body.lstrip().startswith("## Before") else ""
                self.assertIn("Read `AGENTS.md` in the project root", note)
                self.assertIn("you keep the tools of your own session", note)
                self.assertIn("You have only these tools: " + ", ".join(f"`{t}`" for t in data["tools"]) + ".", note)
                self.assertEqual("You cannot list or search files" in note, "execute" not in tools)
                missing = [t for t in tools if t.startswith("mcp__")]
                self.assertEqual("you have no MCP tool" in note, bool(missing))
                for token in missing:
                    self.assertIn(f"`{token}`", note)

    def test_rules_have_a_valid_trigger_and_fit_the_limit(self):
        rules = sorted((AGENTS / "rules").glob("*.md"))
        self.assertEqual(len(rules), len(list((IMPL / "knowledge/instructions").glob("*.md"))))
        for rule in rules:
            with self.subTest(rule=rule.name):
                data, _ = frontmatter(rule)
                self.assertIn(data["trigger"], TRIGGERS)
                self.assertNotEqual(data["trigger"], "always_on", "nothing may add to the always-loaded text")
                self.assertTrue(data["description"])
                self.assertLess(rule.stat().st_size, 24_000)
                if data["trigger"] == "glob":
                    self.assertNotRegex(data["globs"], r"[{}]", "the client splits globs at commas")
                    self.assertTrue(all(g.strip() for g in data["globs"].split(",")))

    def test_mcp_config(self):
        servers = json.loads((AGENTS / "mcp_config.json").read_text(encoding="utf-8"))["mcpServers"]
        for name, server in servers.items():
            with self.subTest(server=name):
                self.assertLessEqual(set(server), ANTIGRAVITY_SERVER_KEYS)
                self.assertNotIn("${", json.dumps(server))
        self.assertNotIn("cwso", servers)
        self.assertNotIn("hindsight", servers)
        self.assertEqual(servers["gitlab"]["env"], {"GITLAB_PERMISSION_MODE": "modify"})
        self.assertIn("browser_evaluate", servers["playwright"]["disabledTools"])


class SharedSkillTests(unittest.TestCase):
    def test_skills_and_commands_are_generated_once(self):
        names = {p.name for p in (AGENTS / "skills").iterdir()}
        skills = {p.name for p in (IMPL / "knowledge/skills").iterdir() if p.is_dir()}
        commands = {f"emage-{p.stem}" for p in (IMPL / "knowledge/commands").glob("*.md")}
        self.assertEqual(names, skills | commands)
        self.assertFalse((CODEX / "skills").exists())
        for name in names:
            with self.subTest(skill=name):
                data, body = frontmatter(AGENTS / "skills" / name / "SKILL.md")
                self.assertEqual(data["name"], name)
                self.assertTrue(0 < len(data["description"]) <= 1024)
                self.assertNotIn("{{input}}", body)
                self.assertEqual(as_skills(body), body, "a command is named by its skill")

    def test_a_command_names_the_file_of_its_role_on_both_clients(self):
        for source in sorted((IMPL / "knowledge/commands").glob("*.md")):
            role = re.search(r'^agent: "(.*)"$', source.read_text(encoding="utf-8"), re.M)
            with self.subTest(command=source.stem):
                self.assertIsNotNone(role)
                body = (AGENTS / "skills" / f"emage-{source.stem}" / "SKILL.md").read_text(encoding="utf-8")
                for rel in (f".agents/agents/{role.group(1)}.md", f".codex/agents/{role.group(1)}.toml"):
                    self.assertIn(f"`{rel}`", body)
                    self.assertTrue((IMPL / rel).is_file())


class RefusalTests(unittest.TestCase):
    """The generator stops with an error when a source or manifest cannot be expressed; files written before stay."""

    def run_with(self, edit) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "implementation"
            for part in ("knowledge", "platforms", "_extras", "scripts"):
                shutil.copytree(IMPL / part, root / part)
            edit(root)
            return subprocess.run(["node", str(root / "scripts/sync.mjs"), "--root", str(root)], capture_output=True, text=True, timeout=120)

    def test_a_server_the_client_cannot_configure_is_left_out_and_named(self):
        """ADR-019 D4: Codex forwards a variable only under its own name; the run goes on for the other platforms."""
        edit = self.replace("knowledge/mcp/servers.yaml", "BRAVE_API_KEY: { fromEnv: BRAVE_API_KEY", "BRAVE_API_KEY: { fromEnv: OTHER_KEY")
        result = self.run_with(edit)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertRegex(result.stdout, r"\[codex\] left out, [^\n]*: brave, hindsight, cwso\n")
        self.assertRegex(result.stdout, r"\[antigravity\] left out, [^\n]*: hindsight, cwso\n")

    def replace(self, rel, old, new):
        def edit(root):
            path = root / rel
            text = path.read_text(encoding="utf-8")
            self.assertIn(old, text)
            path.write_text(text.replace(old, new), encoding="utf-8")
        return edit

    def test_unchanged_copy_works(self):
        self.assertEqual(self.run_with(lambda root: None).returncode, 0)

    def test_refusals(self):
        cases = {
            "toolMap has no entry": self.replace("platforms/antigravity.json", '"search": "",', ""),
            "names no platform that generates skills": self.replace("platforms/codex.json", '"antigravity"', '"nobody"'),
            "without applyTo has no trigger": self.replace("knowledge/instructions/git-workflow.md", 'applyTo: "**"\n', ""),
        }
        for message, edit in cases.items():
            with self.subTest(message=message):
                result = self.run_with(edit)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)


if __name__ == "__main__":
    unittest.main()
