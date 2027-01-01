"""install.sh for Codex and Antigravity (T1007, ADR-019 D6): the real trees, through the real installer.

The rules of the two helpers are tested on their own in test_install_owned_tree.py and
test_merge_codex_toml.py; here is what the installer makes of them: every platform choice and order, every mode,
nothing of the user's lost, and every refusal before the first write of the whole run.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path

from tests._helpers.repo import implementation_root, repo_root
from tests.functional.test_install_owned_tree import MARKER, RECORD, state
from tests.functional.test_install_projections_only import path_without_rsync, run_installer

INSTALLER = repo_root() / "scripts" / "install.sh"
IMPL = implementation_root()
AUTHORING = "skills/emage-prepare-release/SKILL.md"
MODES = ((), ("--update",), ("--projections-only",))
# Files of the user's own that no run may touch. None of them is at a path that emage.code ships.
FOREIGN = {".agents/skills/mine/SKILL.md": "mine\n", ".agents/skills/api-design/notes.md": "notes\n",
           ".agents/hooks.json": "{}\n", ".agents/agents/mine.md": "mine\n", ".agents/rules/mine.md": "mine\n",
           ".codex/hooks.json": "{}\n", ".codex/agents/mine.toml": "x = 1\n", ".codex/rules/mine.rules": "# mine\n",
           ".codex/instructions/mine.md": "mine\n"}
OWN_TOML = 'model = "m"\n\n[mcp_servers.mine]\ncommand = "mine"\n\n[mcp_servers.gitlab]\ncommand = "my-gitlab"\n'


def shipped(tree: str) -> set[str]:
    data = json.loads((IMPL / tree / MARKER).read_text(encoding="utf-8"))
    merged = {"config.toml", "config.toml.provenance.json", "mcp_config.json", "mcp_config.json.provenance.json"}
    return {MARKER, *data["files"]} - merged - set(data["authoringOnly"])


def bytes_of(root: Path) -> dict[str, tuple]:
    """state() without the modification times: two installs made at different moments can be equal."""
    return {rel: entry[:2] for rel, entry in state(root).items()}


class InstallCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not shutil.which("bash"):
            raise unittest.SkipTest("bash not available on PATH")

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="emage-codex-antigravity-")
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.target = self.tmp / "target"

    def install(self, platform: str, *args: str, target: Path | None = None, installer: Path = INSTALLER,
                path: str | None = None) -> subprocess.CompletedProcess[str]:
        proc = run_installer(installer, target or self.target, "--platform", platform, *args, path=path)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return proc

    def refuse(self, platform: str, *needles: str) -> None:
        """Every mode, and its dry run, stops with exit 1 and leaves the target as it was."""
        before = state(self.target)
        for mode in MODES:
            for dry in ((), ("--dry-run",)):
                with self.subTest(platform=platform, mode=mode, dry=dry):
                    proc = run_installer(INSTALLER, self.target, "--platform", platform, *mode, *dry)
                    self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                    for needle in needles:
                        self.assertIn(needle, proc.stderr)
                    self.assertEqual(state(self.target), before, "a refused run wrote")

    def put(self, files: dict[str, str]) -> None:
        for rel, text in files.items():
            (self.target / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.target / rel).write_text(text, encoding="utf-8")

    def files(self, tree: str) -> set[str]:
        root = self.target / tree
        return {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}


class PlatformChoices(InstallCase):
    def test_codex_alone(self) -> None:
        proc = self.install("codex")
        self.assertEqual(self.files(".codex"), shipped(".codex") | {RECORD, "config.toml"})
        self.assertEqual(self.files(".agents"), {r for r in shipped(".agents") if r.startswith("skills/")} | {RECORD})
        self.assertEqual({p.name for p in self.target.iterdir()}, {".agents", ".codex", "AGENTS.md", RECORD, "docs", "implementation"})
        self.assertIn("npx -y @playwright/mcp@", proc.stdout)
        self.assertIn("for example emage-new-project", proc.stdout)

    def test_antigravity_alone(self) -> None:
        self.install("antigravity")
        self.assertEqual(self.files(".agents"), shipped(".agents") | {RECORD, "mcp_config.json",
                                                                      "mcp_config.json.provenance.json"})
        self.assertEqual({p.name for p in self.target.iterdir()}, {".agents", "AGENTS.md", RECORD, "docs", "implementation"})

    def test_every_order_ends_in_the_trees_that_all_installs(self) -> None:
        results = []
        for number, order in enumerate((("all",), ("codex", "antigravity"), ("antigravity", "codex"))):
            target = self.tmp / str(number)
            for platform in order:
                self.install(platform, target=target)
            results.append({tree: bytes_of(target / tree) for tree in (".agents", ".codex")})
        self.assertEqual(results[0], results[1])
        self.assertEqual(results[0], results[2])

    def test_a_repeated_run_changes_nothing_in_any_mode(self) -> None:
        self.put(FOREIGN | {".codex/config.toml": OWN_TOML})
        self.install("codex")
        self.install("antigravity")
        before = bytes_of(self.target)
        codex, agents = state(self.target / ".codex"), state(self.target / ".agents")
        # The JSON merge of every platform rewrites its file with the same bytes, so its time is not compared.
        def rest(tree): return {rel: e for rel, e in tree.items() if not rel.startswith("mcp_config.json")}
        for platform in ("codex", "antigravity"):
            for mode in MODES:
                with self.subTest(platform=platform, mode=mode):
                    self.install(platform, *mode)
                    self.assertEqual(state(self.target / ".codex"), codex)
                    self.assertEqual(rest(state(self.target / ".agents")), rest(agents))
                    after = bytes_of(self.target)
                    # AGENTS.md names the paths of the platform that was installed last; the root record holds it.
                    last = ("AGENTS.md", RECORD)
                    self.assertEqual({r: v for r, v in after.items() if r not in last},
                                     {r: v for r, v in before.items() if r not in last})

    def test_a_run_for_another_platform_does_not_touch_the_two_folders(self) -> None:
        self.install("all")
        before = state(self.target / ".agents"), state(self.target / ".codex")
        proc = self.install("cline", "--update")
        self.assertEqual((state(self.target / ".agents"), state(self.target / ".codex")), before)
        self.assertNotIn(".agents", proc.stderr)

    def test_the_result_does_not_depend_on_rsync(self) -> None:
        self.install("all")
        other = self.tmp / "without-rsync"
        self.install("all", target=other, path=path_without_rsync(self.tmp))
        for tree in (".agents", ".codex"):
            self.assertEqual(bytes_of(self.target / tree), bytes_of(other / tree))

    def test_authoring_only_commands(self) -> None:
        self.install("codex")
        self.assertFalse((self.target / ".agents" / AUTHORING).exists())
        self.put({"implementation/registry/index.json": "{}\n"})
        self.install("codex", "--projections-only")
        self.assertTrue((self.target / ".agents" / AUTHORING).is_file())


class TheUsersFilesStay(InstallCase):
    def test_foreign_files_survive_every_mode(self) -> None:
        self.put(FOREIGN | {"AGENTS.md": "x\n"})
        for platform in ("codex", "antigravity", "all"):
            for mode in MODES:
                self.install(platform, *mode)
        for rel, text in FOREIGN.items():
            self.assertEqual((self.target / rel).read_text(encoding="utf-8"), text, rel)

    def test_update_says_what_it_changes_for_the_selected_assistants_only(self) -> None:
        """TL-T1026-09 and TD-T1027-01. Only three folders are replaced, and not with --projections-only."""
        trees = {"github": [".github"], "opencode": [".opencode"], "claude-code": [".claude"],
                 "cline": [".cline", ".clinerules"], "codex": [".codex", ".agents"], "antigravity": [".agents"]}
        every = [".github", ".opencode", ".claude", ".cline", ".clinerules", ".codex", ".agents"]
        runtime = [f"implementation/runtime/{name}" for name in ("memory", "security", "handoff")]
        self.install("all")
        root = re.escape(str(self.target))
        for platform, wanted in {**trees, "all": every}.items():
            for mode, replaced in (("--update", runtime), ("--projections-only", [])):
                with self.subTest(platform=platform, mode=mode):
                    err = self.install(platform, mode).stderr
                    self.assertEqual(re.findall(rf"^warning: {mode} replaces {root}/(\S+) entirely\. Other files there "
                                                "will be lost\\.$", err, re.M), replaced)
                    self.assertEqual(re.findall(rf"^note: in {root}/(\S+) {mode} changes only files of emage\.code; "
                                                "your own files there stay\\.$", err, re.M), wanted)

    def test_the_cline_note_is_printed_for_cline_only(self) -> None:
        """TL-T1020-01: new server versions reach Cline only by hand."""
        note = "Cline reads the MCP servers only from its own configuration, not from .cline/mcp.json"
        for mode in ((), ("--update",), ("--projections-only",), ("--dry-run",)):
            for platform, wanted in (("cline", 1), ("all", 1), ("claude-code", 0)):
                with self.subTest(platform=platform, mode=mode):
                    self.assertEqual(self.install(platform, *mode).stdout.count(note), wanted)

    def test_update_removes_a_file_that_is_no_longer_shipped_and_keeps_a_changed_one(self) -> None:
        self.install("all")
        repo = self.tmp / "repo"
        shutil.copytree(repo_root() / "scripts", repo / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(IMPL, repo / "implementation", ignore=shutil.ignore_patterns("__pycache__", "_index"))
        for tree, gone in ((".agents", ["skills/api-design/SKILL.md", "rules/git-workflow.md"]),
                           (".codex", ["agents/qa-engineer.toml"])):
            marker = repo / "implementation" / tree / MARKER
            data = json.loads(marker.read_text(encoding="utf-8"))
            data["files"] = [rel for rel in data["files"] if rel not in gone]
            marker.write_text(json.dumps(data), encoding="utf-8")
        self.put(FOREIGN | {".agents/rules/git-workflow.md": "changed\n"})
        proc = self.install("all", "--update", installer=repo / "scripts" / "install.sh")
        self.assertFalse((self.target / ".agents/skills/api-design/SKILL.md").exists())
        self.assertFalse((self.target / ".codex/agents/qa-engineer.toml").exists())
        self.assertIn("removed .agents/skills/api-design/SKILL.md", proc.stdout)
        self.assertEqual((self.target / ".agents/rules/git-workflow.md").read_text(encoding="utf-8"), "changed\n")
        self.assertIn("no longer ships .agents/rules/git-workflow.md, and it is not as emage.code wrote it; it stays", proc.stderr)
        for rel, text in FOREIGN.items():
            self.assertEqual((self.target / rel).read_text(encoding="utf-8"), text, rel)

    def test_own_servers_and_settings_in_both_configurations_stay(self) -> None:
        own_json = {"mcpServers": {"mine": {"command": "m"}, "gitlab": {"env": {"GITLAB_API_URL": "https://g.invalid"}},
                                   "playwright": {"disabledTools": ["browser_tabs", "browser_drag"], "disabled": True}},
                    "other": 1}
        self.put({".codex/config.toml": OWN_TOML, ".agents/mcp_config.json": json.dumps(own_json)})
        proc = self.install("all")
        text = (self.target / ".codex/config.toml").read_text(encoding="utf-8")
        self.assertTrue(text.startswith(OWN_TOML))
        servers = tomllib.loads(text)["mcp_servers"]
        self.assertEqual((servers["mine"], servers["gitlab"]), ({"command": "mine"}, {"command": "my-gitlab"}))
        self.assertIn("memory", servers)
        self.assertIn("you define gitlab yourself", proc.stderr)
        merged = json.loads((self.target / ".agents/mcp_config.json").read_text(encoding="utf-8"))
        source = json.loads((IMPL / ".agents/mcp_config.json").read_text(encoding="utf-8"))["mcpServers"]
        self.assertEqual((merged["other"], merged["mcpServers"]["mine"]), (1, {"command": "m"}))
        self.assertEqual(merged["mcpServers"]["gitlab"]["env"],
                         {**source["gitlab"]["env"], "GITLAB_API_URL": "https://g.invalid"})
        # The generated denials are all back, and a tool that only the user denied stays denied.
        self.assertEqual(merged["mcpServers"]["playwright"],
                         {**source["playwright"], "disabled": True,
                          "disabledTools": [*source["playwright"]["disabledTools"], "browser_tabs"]})
        self.assertIn("kept your key mcpServers.gitlab.env.GITLAB_API_URL, mcpServers.playwright.disabledTools.browser_tabs",
                      proc.stderr)


class RefusalsComeBeforeTheFirstWrite(InstallCase):
    def setUp(self) -> None:
        super().setUp()
        self.put({"AGENTS.md": "mine\n"})  # --update needs one; a run that writes would replace it

    def test_files_of_the_user_in_the_way(self) -> None:
        paths = (".agents/skills/api-design/SKILL.md", ".codex/agents/qa-engineer.toml")
        self.put({rel: "mine\n" for rel in paths})
        for platform in ("codex", "all"):
            self.refuse(platform, "files of your own are in the way", *(str(self.target / rel) for rel in paths))

    def test_a_link_deep_in_a_tree(self) -> None:
        outside = self.tmp / "outside"
        outside.mkdir()
        for rel, platform in ((".agents/skills/api-design", "codex"), (".agents/agents", "antigravity"),
                              (".agents/skills/api-design/SKILL.md", "all"), (".codex/agents/qa-engineer.toml", "codex")):
            path = self.target / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.symlink_to(outside)
            self.refuse(platform, f"refusing to write through a symlink: {path}")
            path.unlink()
        self.assertEqual(list(outside.iterdir()), [])

    def test_a_broken_configuration_or_record(self) -> None:
        for rel, text, platform, needle in (
                (".codex/config.toml", "a = \n", "codex", "is not valid TOML"),
                (".codex/config.toml", "# >>> emage.code MCP servers >>>\n", "all", "are not one pair of these lines"),
                (".agents/mcp_config.json", "{", "antigravity", "is not valid JSON"),
                (f".agents/{RECORD}", "{}", "codex", "cannot use the record of installed files"),
                (f".codex/{RECORD}", "{", "all", "cannot use the record of installed files")):
            self.put({rel: text})
            self.refuse(platform, needle, str(self.target / rel))
            (self.target / rel).unlink()

    def test_a_dry_run_reports_and_writes_nothing(self) -> None:
        shutil.rmtree(self.target)
        proc = self.install("all", "--dry-run")
        self.assertFalse(self.target.exists())
        for tree in (".agents", ".codex"):
            self.assertRegex(proc.stdout, rf"DRY-RUN: {re.escape(str(self.target / tree))} \([a-z, ]+\): \d+ file\(s\) written")


class AgentsDocument(InstallCase):
    def test_paths_of_each_platform_exist_and_all_names_each_folder_once(self) -> None:
        for platform in ("codex", "antigravity", "all"):
            target = self.tmp / f"doc-{platform}"
            self.install(platform, target=target)
            text = (target / "AGENTS.md").read_text(encoding="utf-8")
            # One line describes how every platform's folder is made; it is the same text on every platform.
            own = "\n".join(line for line in text.splitlines() if "per-platform folder is **derived**" not in line)
            paths = set(re.findall(r"`(\.(?:agents|codex)/[^`]*)`", own))
            self.assertIn(".agents/skills/", paths)
            named = {"codex": (".codex/instructions/poc-guidelines.md", ".codex/instructions/git-workflow.md"),
                     "antigravity": (".agents/rules/poc-guidelines.md",),
                     "all": (".codex/instructions/", ".codex/instructions/git-workflow.md")}
            self.assertLessEqual(set(named[platform]), paths)
            self.assertIn("`emage-<command>`", text)
            for rel in paths:
                self.assertTrue((target / rel).exists(), f"{platform}: AGENTS.md names {rel}")
            # Codex reads at most 32 KiB of AGENTS.md.
            self.assertLess(len(text.encode("utf-8")), 32 * 1024)
        roots = next(line for line in text.splitlines() if line.startswith("- Use the installed platform folders"))
        skills = next(line for line in text.splitlines() if "active platform projection (" in line)
        for line, names in ((roots, (".agents/", ".codex/", ".cline/")), (skills, (".agents/skills/",))):
            for name in names:
                self.assertEqual(line.count(f"`{name}`"), 1, line)


if __name__ == "__main__":
    unittest.main()
