"""scripts/install-owned-tree.py: emage.code files in a folder that belongs to the project (T1007, ADR-019 D6).

Runs the helper against a small synthetic source, so that a file can be added to and retired from a manifest.
The rules for the first update and for AGENTS.md (ADR-020) are in test_install_first_update.py, the real trees and
the installer around it in test_install_codex_antigravity.py and test_install_from_releases.py.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests._helpers.repo import implementation_root, repo_root

HELPER = repo_root() / "scripts" / "install-owned-tree.py"
RECORD = ".emage-code-files.json"
MARKER = ".generated-manifest.json"
ANTIGRAVITY = {"platform": "antigravity", "outputDir": ".agents", "mcp": {"outputFile": "mcp_config.json"},
               "fileMap": {"skills": {"dir": "skills"}}}
CODEX = {"platform": "codex", "outputDir": ".codex", "mcp": {"outputFile": "config.toml"},
         "fileMap": {"skills": {"sharedWith": "antigravity"}}}
CLINE = {"platform": "cline", "outputDir": ".cline", "mcp": {"outputFile": "mcp.json"}, "fileMap": {}}
CLAUDE = {"platform": "claude-code", "outputDir": ".claude", "mcp": {"outputFile": "../.mcp.json"}, "fileMap": {}}
CLINE_FILES = {"skills/plan/SKILL.md": "plan\n", "mcp.json": "{}\n", "mcp.json.provenance.json": "{}\n",
               "../.clinerules/style.md": "style\n"}
CLAUDE_FILES = {"agents/qa.md": "qa 2\n", "commands/release.md": "release 2\n", "rules/new.md": "new\n",
                "../.mcp.json": "{}\n", "../.mcp.json.provenance.json": "{}\n"}
AGENTS_FILES = {"agents/qa.md": "qa\n", "rules/style.md": "style\n", "skills/plan/SKILL.md": "plan\n",
                "skills/plan/references/a/b.md": "deep\n", "skills/release/SKILL.md": "authoring\n",
                "mcp_config.json": "{}\n", "mcp_config.json.provenance.json": "{}\n"}
CODEX_FILES = {"agents/qa.toml": "qa\n", "instructions/style.md": "style\n", "rules/emage-code.rules": "rules\n",
               "config.toml": "\n", "config.toml.provenance.json": "{}\n"}
WITHHELD = "skills/release/SKILL.md"
SKILLS = {"skills/plan/SKILL.md", "skills/plan/references/a/b.md"}


def load_helper():
    spec = importlib.util.spec_from_file_location("install_owned_tree", HELPER)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look their module up
    spec.loader.exec_module(module)
    return module


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def state(root: Path) -> dict[str, tuple]:
    """Every path under root, links not followed: type, mode, content or link target, and mtime. An equal mtime
    proves that a file was not rewritten with the same bytes."""
    out = {}
    for path in sorted(root.rglob("*")):
        info = path.lstat()
        content = os.readlink(path) if path.is_symlink() else path.read_bytes() if path.is_file() else None
        out[path.relative_to(root).as_posix()] = (info.st_mode, content, None if path.is_dir() else info.st_mtime_ns)
    return out


class OwnedTreeCase(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="emage-owned-tree-")
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.impl, self.target = self.tmp / "impl", self.tmp / "target"
        self.target.mkdir()
        (self.impl / "platforms").mkdir(parents=True)
        # The helper reads its list and the renderer of AGENTS.md beside itself: the list here is a small one.
        self.scripts = self.tmp / "scripts"
        self.scripts.mkdir()
        for name in (HELPER.name, "render_installed_agents.py"):
            shutil.copy(HELPER.with_name(name), self.scripts / name)
        for name in ("AGENTS.md", "CLAUDE.md"):
            shutil.copy(implementation_root() / name, self.impl / name)
        self.write_shipped({})
        for spec in (ANTIGRAVITY, CODEX, CLINE, CLAUDE):
            (self.impl / "platforms" / f"{spec['platform']}.json").write_text(json.dumps(spec), encoding="utf-8")
        (self.impl / "platforms" / "_manifest.schema.json").write_text("{}", encoding="utf-8")
        self.agents, self.codex = dict(AGENTS_FILES), dict(CODEX_FILES)
        self.cline, self.claude = dict(CLINE_FILES), dict(CLAUDE_FILES)
        self.write_source()

    def write_source(self) -> None:
        for tree, name, files, withheld in ((".agents", "antigravity", self.agents, [WITHHELD]),
                                            (".codex", "codex", self.codex, []),
                                            (".cline", "cline", self.cline, []),
                                            (".claude", "claude-code", self.claude, ["commands/release.md"])):
            shutil.rmtree(self.impl / tree, ignore_errors=True)
            for rel, text in files.items():
                self.put(self.impl / tree / rel, text)
            self.put(self.impl / tree / MARKER, json.dumps(
                {"platform": name, "files": sorted(files), "authoringOnly": [w for w in withheld if w in files]}))

    def write_shipped(self, files: dict[str, dict[str, list[str]]]) -> None:
        """tree -> path -> the contents that an old release had there."""
        data = {"files": {tree: {rel: [digest(text) for text in texts] for rel, texts in paths.items()}
                          for tree, paths in files.items()}}
        (self.scripts / "shipped-files-v5-v14.json").write_text(json.dumps(data), encoding="utf-8")

    @staticmethod
    def put(path: Path, text: str) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def helper(self, *args: str, umask: int = 0o022) -> subprocess.CompletedProcess[str]:
        flags = [a for a in args if a.startswith("--")]
        names = [x for a in args if not a.startswith("--") for x in ("--platform", a)]
        if "--instructions" in flags:
            flags.insert(flags.index("--instructions") + 1, names[1] if len(names) == 2 else "all")
        return subprocess.run([sys.executable, "-I", str(self.scripts / HELPER.name), "--implementation", str(self.impl), "--target",
                               str(self.target), *names, *flags], capture_output=True, text=True, timeout=60,
                              check=False, preexec_fn=lambda: os.umask(umask))

    def install(self, *args: str) -> subprocess.CompletedProcess[str]:
        proc = self.helper(*args)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return proc

    def refuse(self, *args: str) -> str:
        """The run is refused in every mode and changes nothing; returns stderr of the writing mode."""
        before = state(self.tmp)
        for mode in ("--check", "--dry-run", None):
            proc = self.helper(*args, *([mode] if mode else []))
            self.assertEqual(proc.returncode, 1, f"{mode}: {proc.stdout}{proc.stderr}")
            self.assertTrue(proc.stderr.startswith("error: "), proc.stderr)
            self.assertIn("Nothing was written.", proc.stderr)
            self.assertNotIn("Traceback", proc.stderr)
            self.assertEqual(state(self.tmp), before, f"a refused run ({mode}) changed something")
        return proc.stderr

    def files(self, tree: str) -> set[str]:
        root = self.target / tree
        return {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}

    def record(self, tree: str = ".agents") -> dict:
        return json.loads((self.target / tree / RECORD).read_text(encoding="utf-8"))


class WhatIsInstalled(OwnedTreeCase):
    def test_codex_writes_only_the_skills_below_agents(self) -> None:
        self.install("codex")
        self.assertEqual(self.files(".agents"), SKILLS | {RECORD})
        self.assertEqual(self.files(".codex"), {MARKER, RECORD, "agents/qa.toml", "instructions/style.md",
                                                "rules/emage-code.rules"})

    def test_antigravity_writes_its_whole_tree_without_the_merged_config_and_no_codex_folder(self) -> None:
        self.install("antigravity")
        self.assertEqual(self.files(".agents"), SKILLS | {RECORD, MARKER, "agents/qa.md", "rules/style.md"})
        self.assertFalse((self.target / ".codex").exists())

    def test_the_record_names_the_platforms_and_the_hash_of_every_file(self) -> None:
        self.install("codex")
        record = self.record()
        self.assertEqual(record, {"schemaVersion": 1, "platforms": ["codex"],
                                  "files": {rel: digest(self.agents[rel]) for rel in SKILLS}})

    def test_every_install_order_ends_in_the_same_tree(self) -> None:
        orders = (("codex",), ("antigravity",)), (("antigravity",), ("codex",)), (("codex", "antigravity"),)
        results = []
        for order in orders:
            shutil.rmtree(self.target)
            self.target.mkdir()
            for names in order:
                self.install(*names)
            results.append({rel: entry[:2] for rel, entry in state(self.target).items()})
        self.assertEqual(results[0], results[1])
        self.assertEqual(results[0], results[2])
        self.assertEqual(self.record()["platforms"], ["antigravity", "codex"])

    def test_the_second_platform_never_shrinks_the_first(self) -> None:
        self.install("antigravity")
        before = self.files(".agents")
        self.install("codex")
        self.assertEqual(self.files(".agents"), before)
        self.install("codex")
        self.assertEqual(self.files(".agents"), before)

    def test_a_repeated_run_changes_nothing_at_all(self) -> None:
        self.install("codex", "antigravity")
        before = state(self.target)
        for names in (("codex",), ("antigravity",), ("codex", "antigravity")):
            self.install(*names)
            self.assertEqual(state(self.target), before, names)

    def test_check_and_dry_run_write_nothing(self) -> None:
        for mode in ("--check", "--dry-run"):
            proc = self.install("codex", mode)
            self.assertEqual(state(self.target), {})
        self.assertIn("DRY-RUN: ", proc.stdout)
        self.assertIn("2 file(s) written", proc.stdout)

    def test_nothing_is_group_or_world_writable_and_the_executable_bit_stays(self) -> None:
        for path in self.impl.rglob("*"):
            path.chmod(0o777 if path.is_dir() else 0o666)
        (self.impl / ".agents/skills/plan/SKILL.md").chmod(0o775)
        self.assertEqual(self.helper("codex", umask=0).returncode, 0)
        for path in self.target.rglob("*"):
            self.assertEqual(path.stat().st_mode & 0o022, 0, path)
        self.assertEqual((self.target / ".agents/skills/plan/SKILL.md").stat().st_mode & 0o777, 0o755)

    def test_an_own_file_that_became_group_writable_is_repaired_and_a_foreign_one_is_not(self) -> None:
        self.install("codex")
        own, foreign = self.target / ".codex/agents/qa.toml", self.put(self.target / ".codex/agents/mine.toml", "x\n")
        own.chmod(0o664)
        foreign.chmod(0o666)
        self.install("codex")
        self.assertEqual(own.stat().st_mode & 0o777, 0o644)
        self.assertEqual(foreign.stat().st_mode & 0o777, 0o666)


class AuthoringOnly(OwnedTreeCase):
    def test_withheld_in_a_target_and_kept_in_an_authoring_checkout(self) -> None:
        self.install("codex")
        self.assertNotIn(WITHHELD, self.files(".agents"))
        self.install("codex", "--authoring")
        self.assertIn(WITHHELD, self.files(".agents"))

    def test_a_recorded_one_is_removed_when_the_target_is_no_authoring_checkout_any_more(self) -> None:
        self.install("antigravity", "--authoring")
        self.install("antigravity")
        self.assertNotIn(WITHHELD, self.files(".agents"))

    def test_a_file_of_the_user_at_that_path_stays(self) -> None:
        mine = self.put(self.target / ".agents" / WITHHELD, "mine\n")
        self.install("antigravity")
        self.assertEqual(mine.read_text(encoding="utf-8"), "mine\n")


class ForeignFiles(OwnedTreeCase):
    def test_files_of_the_user_survive_install_refresh_and_a_retired_neighbour(self) -> None:
        mine = {rel: self.put(self.target / rel, f"mine {rel}\n") for rel in (
            ".agents/skills/mine/SKILL.md", ".agents/skills/plan/notes.md", ".agents/hooks.json", ".agents/.hidden",
            ".codex/agents/mine.toml", ".codex/hooks.json", ".codex/rules/mine.rules", ".codex/log/x")}
        (self.target / ".agents/skills/linked").symlink_to("mine")
        before = state(self.target)
        self.install("codex", "antigravity")
        self.agents.pop("skills/plan/SKILL.md")
        self.write_source()
        self.install("codex", "antigravity")
        after = state(self.target)
        self.assertFalse((self.target / ".agents/skills/plan/SKILL.md").exists())
        for rel in [*mine, ".agents/skills/linked"]:
            self.assertEqual(after[rel], before[rel], rel)

    def test_every_file_in_the_way_is_named_and_nothing_is_written(self) -> None:
        self.put(self.target / ".agents/skills/plan/SKILL.md", "mine\n")
        self.put(self.target / ".codex/agents/qa.toml", "mine\n")
        self.put(self.target / ".codex/agents/other.toml", "not in the way\n")
        err = self.refuse("codex", "antigravity")
        self.assertIn("files of your own are in the way", err)
        self.assertIn(str(self.target / ".agents/skills/plan/SKILL.md"), err)
        self.assertIn(str(self.target / ".codex/agents/qa.toml"), err)
        self.assertNotIn("other.toml", err)

    def test_an_unrecorded_marker_of_another_tool_is_in_the_way_too(self) -> None:
        self.put(self.target / ".agents" / MARKER, "{}")
        self.assertIn(MARKER, self.refuse("antigravity"))

    def test_an_identical_file_is_adopted(self) -> None:
        path = self.put(self.target / ".agents/skills/plan/SKILL.md", self.agents["skills/plan/SKILL.md"])
        before = path.stat().st_mtime_ns
        self.install("codex")
        self.assertEqual(path.stat().st_mtime_ns, before)
        self.assertIn("skills/plan/SKILL.md", self.record()["files"])

    def test_a_directory_or_a_parent_that_is_a_file_is_in_the_way(self) -> None:
        for blocker, make in ((".agents/skills/plan/SKILL.md", "directory"), (".agents/skills", "file"),
                              (".agents", "file"), (".codex/config.toml", "directory")):
            with self.subTest(path=blocker):
                shutil.rmtree(self.target)
                self.target.mkdir()
                if make == "file":
                    self.put(self.target / blocker, "mine\n")
                else:
                    self.put(self.target / blocker / "inner", "mine\n")
                err = self.refuse("codex")
                self.assertEqual(err.count(str(self.target)), 1, err)
                self.assertIn(f"    {self.target / blocker}\n", err)

    def test_a_fifo_is_in_the_way_and_does_not_block_the_run(self) -> None:
        (self.target / ".agents/skills/plan").mkdir(parents=True)
        os.mkfifo(self.target / ".agents/skills/plan/SKILL.md")
        proc = self.helper("codex")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("in the way", proc.stderr)

    @unittest.skipIf(os.geteuid() == 0, "root may write everywhere")
    def test_a_directory_without_write_permission_is_refused_up_front(self) -> None:
        locked = self.put(self.target / ".agents/skills/mine/SKILL.md", "mine\n").parent.parent
        locked.chmod(0o555)
        try:
            err = self.refuse("codex")
        finally:
            locked.chmod(0o755)
        self.assertIn(f"no permission to write in:\n    {locked}", err)


class ChangedAndRetiredFiles(OwnedTreeCase):
    def retire(self, *rels: str) -> None:
        for rel in rels:
            self.agents.pop(rel)
        self.write_source()

    def test_a_new_version_replaces_an_unchanged_file_silently(self) -> None:
        self.install("codex")
        self.agents["skills/plan/SKILL.md"] = "plan 2\n"
        self.write_source()
        proc = self.install("codex")
        self.assertEqual((self.target / ".agents/skills/plan/SKILL.md").read_text(encoding="utf-8"), "plan 2\n")
        self.assertEqual(proc.stderr, "")
        self.assertEqual(self.record()["files"]["skills/plan/SKILL.md"], digest("plan 2\n"))

    def test_a_recorded_file_that_the_user_changed_is_replaced_with_a_note(self) -> None:
        self.install("codex")
        path = self.put(self.target / ".agents/skills/plan/SKILL.md", "changed\n")
        dry = self.install("codex", "--dry-run")
        self.assertEqual(path.read_text(encoding="utf-8"), "changed\n")
        proc = self.install("codex")
        for run in (dry, proc):
            self.assertIn("note: you changed .agents/skills/plan/SKILL.md, a file of emage.code; the install replaces it", run.stderr)
        self.assertEqual(path.read_text(encoding="utf-8"), "plan\n")
        self.assertEqual(self.install("codex").stderr, "")

    def test_a_retired_file_goes_and_so_do_the_directories_it_leaves_empty(self) -> None:
        self.install("codex", "antigravity")
        self.retire("skills/plan/SKILL.md", "skills/plan/references/a/b.md")
        dry = self.install("codex", "--dry-run")
        self.assertIn("DRY-RUN: removed .agents/skills/plan/SKILL.md", dry.stdout)
        self.assertTrue((self.target / ".agents/skills/plan/SKILL.md").exists())
        self.install("codex")
        self.assertFalse((self.target / ".agents/skills").exists())
        self.assertTrue((self.target / ".agents/rules/style.md").exists())
        self.assertNotIn("skills/plan/SKILL.md", self.record()["files"])

    def test_the_tree_itself_and_a_directory_with_a_file_of_the_user_stay(self) -> None:
        self.install("codex")
        mine = self.put(self.target / ".agents/skills/plan/references/mine.md", "mine\n")
        self.retire("skills/plan/SKILL.md", "skills/plan/references/a/b.md")
        self.install("codex")
        self.assertEqual(self.files(".agents"), {RECORD, "skills/plan/references/mine.md"})
        self.assertFalse((mine.parent / "a").exists())
        mine.unlink()
        self.install("codex")
        self.assertTrue((self.target / ".agents").is_dir())

    def test_a_retired_file_that_the_user_changed_stays_and_is_the_users_from_then_on(self) -> None:
        self.install("codex")
        path = self.put(self.target / ".agents/skills/plan/SKILL.md", "changed\n")
        self.retire("skills/plan/SKILL.md")
        proc = self.install("codex")
        self.assertIn("no longer ships .agents/skills/plan/SKILL.md, and it is not as emage.code wrote it; it stays, "
                      "and your assistant still reads it", proc.stderr)
        self.assertEqual(path.read_text(encoding="utf-8"), "changed\n")
        self.assertNotIn("skills/plan/SKILL.md", self.record()["files"])
        before = state(self.target)
        self.assertEqual(self.install("codex").stderr, "")
        self.assertEqual(state(self.target), before)
        self.agents["skills/plan/SKILL.md"] = "back again\n"
        self.write_source()
        self.assertIn("in the way", self.refuse("codex"))

    def test_crlf_line_ends_of_a_checkout_are_no_change_of_the_user(self) -> None:
        """TL-T1010-09: with core.autocrlf every file of a clone has other bytes than the record."""
        self.install("codex")
        for rel in SKILLS:
            path = self.target / ".agents" / rel
            path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        self.agents["skills/plan/SKILL.md"] = "plan 2\n"
        self.retire("skills/plan/references/a/b.md")
        self.assertEqual(self.install("codex").stderr, "")
        self.assertEqual((self.target / ".agents/skills/plan/SKILL.md").read_bytes(), b"plan 2\n")
        self.assertFalse((self.target / ".agents/skills/plan/references").exists())

    def test_an_unrecorded_file_is_never_removed_even_when_its_content_is_ours(self) -> None:
        self.install("codex")
        copy = self.put(self.target / ".agents/skills/copy/SKILL.md", self.agents["skills/plan/SKILL.md"])
        self.retire("skills/plan/SKILL.md")
        self.install("codex")
        self.assertTrue(copy.is_file())

    def test_a_retired_file_that_is_already_gone_is_dropped_from_the_record(self) -> None:
        self.install("codex")
        shutil.rmtree(self.target / ".agents/skills/plan")
        self.retire("skills/plan/SKILL.md", "skills/plan/references/a/b.md")
        self.install("codex")
        self.assertEqual(self.record()["files"], {})

    def test_a_run_that_was_killed_before_the_record_is_completed_by_the_next(self) -> None:
        self.install("codex")
        clean = {rel: entry[:2] for rel, entry in state(self.target).items()}
        (self.target / ".agents" / RECORD).unlink()
        (self.target / ".agents/skills/plan/SKILL.md").unlink()
        self.assertEqual(self.install("codex").stderr, "")
        self.assertEqual({rel: entry[:2] for rel, entry in state(self.target).items()}, clean)


class Symlinks(OwnedTreeCase):
    def test_a_link_at_the_tree_a_parent_or_a_file_is_refused(self) -> None:
        for installed in (False, True):
            for rel in (".agents", ".agents/skills", ".agents/skills/plan", ".agents/skills/plan/SKILL.md",
                        f".agents/{RECORD}", ".codex", ".codex/config.toml"):
                with self.subTest(path=rel, installed=installed):
                    shutil.rmtree(self.target)
                    self.target.mkdir()
                    if installed:
                        self.install("codex")
                    path = self.target / rel
                    outside = Path(tempfile.mkdtemp(dir=self.tmp)) / "outside"
                    if path.exists():
                        shutil.move(path, outside)
                    else:
                        outside.mkdir()
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.symlink_to(outside)
                    self.assertIn(f"refusing to write through a symlink: {path}\n", self.refuse("codex"))

    def test_a_link_on_the_way_to_a_retired_file_is_refused(self) -> None:
        self.install("codex")
        outside = self.tmp / "outside"
        shutil.move(self.target / ".agents/skills/plan", outside)
        (self.target / ".agents/skills/plan").symlink_to(outside)
        self.agents = {rel: text for rel, text in self.agents.items() if "plan" not in rel}
        self.write_source()
        self.refuse("codex")
        self.assertTrue((outside / "SKILL.md").is_file())


class UntrustedRecord(OwnedTreeCase):
    GOOD = "0" * 64

    def broken(self, text: str | bytes, reason: str) -> None:
        with self.subTest(reason=reason, text=text[:80]):
            path = self.target / ".agents" / RECORD
            path.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
            err = self.refuse("codex")
            self.assertIn("cannot use the record of installed files", err)
            self.assertIn(reason, err)
            self.assertTrue(all(c == "\n" or " " <= c <= "~" for c in err), ascii(err))

    def with_files(self, files: object) -> str:
        return json.dumps({"schemaVersion": 1, "platforms": ["codex"], "files": files})

    def setUp(self) -> None:
        super().setUp()
        self.install("codex")
        self.victim = self.put(self.target / "victim", "x")

    def test_a_path_that_emage_code_never_writes_is_refused(self) -> None:
        for rel in ("../victim", "skills/../../victim", "skills/plan/../../../victim", str(self.victim), "/etc/passwd",
                    "victim", "skills", "skills/", "skills//x", "./skills/x", "skills/./x", "hooks.json", "skills\\x",
                    "mcp_config.json", RECORD, "instructions/style.md", "log/x", "skills/.git/config", "skills/x\nerror",
                    "skills/\u202ex", "skills/\x1b[2J", ""):
            self.broken(self.with_files({rel: digest("x")}), "which emage.code never writes")

    def test_a_broken_shape_is_refused(self) -> None:
        for text in ("", "{", "[]", "null", '{"schemaVersion": 1}', b"\xff\xfe", "[" * 100000,
                     json.dumps({"schemaVersion": 1, "platforms": [], "files": {}, "more": 1})):
            self.broken(text, "it is not")
        for version in (2, 0, "1", True, None):
            self.broken(json.dumps({"schemaVersion": version, "platforms": ["codex"], "files": {}}), "schemaVersion")
        for platforms in ("codex", ["cline"], ["nope"], [1], None):
            self.broken(json.dumps({"schemaVersion": 1, "platforms": platforms, "files": {}}), "platforms names")
        self.broken(self.with_files([]), "files is not an object")
        for value in ("", "0" * 63, "0" * 65, "G" * 64, "A" * 64, 1, None, self.GOOD + "\n"):
            self.broken(self.with_files({"skills/x/SKILL.md": value}), "has no sha256")
        self.broken(f'{{"schemaVersion": 1, "platforms": ["codex"], "files": {{"skills/a": "{self.GOOD}", '
                    f'"skills/a": "{self.GOOD}"}}}}', "it is not valid JSON")

    def test_an_oversized_record_and_a_directory_are_refused(self) -> None:
        self.broken(" " * ((1 << 20) + 1), "larger than")
        (self.target / ".agents" / RECORD).unlink()
        (self.target / ".agents" / RECORD).mkdir()
        self.assertIn("not a regular file", self.refuse("codex"))

    def test_a_record_that_names_a_file_of_the_user_cannot_delete_it_without_its_hash(self) -> None:
        mine = self.put(self.target / ".agents/skills/mine/SKILL.md", "mine\n")
        record = self.record()
        record["files"]["skills/mine/SKILL.md"] = self.GOOD
        (self.target / ".agents" / RECORD).write_text(json.dumps(record), encoding="utf-8")
        self.install("codex")
        self.assertEqual(mine.read_text(encoding="utf-8"), "mine\n")


class SourceChecks(OwnedTreeCase):
    def test_the_folders_cover_what_the_shipped_manifests_list(self) -> None:
        helper = load_helper()
        source = helper.Source(implementation_root(), authoring=True)
        for platform in ("github", "opencode", "claude-code", "cline", "codex", "antigravity"):
            parts = source.parts(platform)  # raises for a path outside OWNED_DIRS
            self.assertTrue(all(parts.values()), platform)
        self.assertEqual(set(source.parts("codex")), {".codex", ".agents"})
        self.assertEqual(set(source.parts("cline")), {".cline", ".clinerules"})
        self.assertTrue(all(rel.startswith("skills/") for rel in source.parts("codex")[".agents"]))

    def test_a_manifest_that_lists_an_unexpected_path_or_a_missing_file_stops_the_run(self) -> None:
        for rel in ("../x", "hooks.json", "settings/x"):
            with self.subTest(path=rel):
                data = json.loads((self.impl / ".codex" / MARKER).read_text(encoding="utf-8"))
                data["files"] = [rel]
                (self.impl / ".codex" / MARKER).write_text(json.dumps(data), encoding="utf-8")
                self.assertIn("does not accept", self.refuse("codex"))
        self.write_source()
        (self.impl / ".codex/agents/qa.toml").unlink()
        self.refuse("codex")

    def test_an_unknown_platform_is_refused(self) -> None:
        self.assertIn("unknown platform nope", self.refuse("nope"))

    def test_the_source_tree_as_target_is_left_alone(self) -> None:
        """A bind mount would pass the symlink guard; the source folder as the target stands in for it."""
        self.target = self.impl
        before = state(self.impl)
        proc = self.install("codex", "antigravity")
        self.assertIn("is the source tree itself", proc.stderr)
        self.assertEqual(state(self.impl), before)


if __name__ == "__main__":
    unittest.main()
