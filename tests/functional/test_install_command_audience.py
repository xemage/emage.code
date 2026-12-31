"""Authoring-only commands never reach a target project (T725, TD-T671-P5).

Every command declares ``audience: authoring | target | both`` (T556). Until
T725 nothing acted on it, so ``/prepare-release`` (``authoring``) was installed
into every target project, where it names paths that do not exist there.

The contract under test:

* ``sync.mjs`` keeps every command in the generated trees (the authoring set)
  and lists the ``authoring`` ones, relative to the tree, under
  ``authoringOnly`` in each tree's ``.generated-manifest.json``; a missing or
  unknown ``audience:`` stops the generator.
* ``install.sh`` removes those paths from a target after installing a tree, in
  every mode, so a plain install never leaves one and ``--update`` /
  ``--projections-only`` delete a copy an older install left behind -- under
  ``rsync`` and under the ``cp`` fallback.
* ``.agents/`` and ``.codex/`` belong to the client (ADR-019 D6): the installer never writes such a path there
  and removes only one that it recorded, so a copy of unknown origin stays (test_install_owned_tree.py).
* An authoring checkout -- recognised, as ``/discover-skills`` does, by the
  registry file ``implementation/registry/index.json`` -- keeps them; the
  repository root is one (its parity oracle is such an install, see
  ``test_root_install_parity``).
* A bad ``authoringOnly`` entry stops the installer before anything is written.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests._helpers.repo import implementation_root, knowledge_root, repo_root
from tests.functional.test_install_projections_only import _snapshot, path_without_rsync, run_installer
from tests.functional.test_install_script import _bash_functions

INSTALLER = repo_root() / "scripts" / "install.sh"
PLATFORMS_DIR = implementation_root() / "platforms"
MANIFEST_NAME = ".generated-manifest.json"
AUTHORING_MARKER = Path("implementation") / "registry" / "index.json"
ROOT_DRIFT = repo_root() / "tests" / "_baselines" / "root-install-drift.json"
SINGLE_PLATFORMS = ("github", "opencode", "claude-code", "cline", "codex", "antigravity")
CLIENT_OWNED_TREES = (".agents", ".codex")
_AUDIENCE_RE = re.compile(r"^audience:\s*(\S+)\s*$", re.M)


def platform_manifests() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8"))
            for p in sorted(PLATFORMS_DIR.glob("*.json")) if not p.name.startswith("_")]


def authoring_commands() -> set[str]:
    """Base names of the knowledge commands that declare ``audience: authoring``."""
    names = set()
    for path in sorted((knowledge_root() / "commands").glob("*.md")):
        match = _AUDIENCE_RE.search(path.read_text(encoding="utf-8").split("\n---\n", 1)[0])
        if match and match.group(1) == "authoring":
            names.add(path.stem)
    return names


def expected_authoring_only(manifest: dict) -> list[str]:
    commands = manifest["fileMap"].get("commands")
    if commands is None:
        return []
    if "skillPrefix" in commands:  # a command generated as a skill
        return sorted(f"{commands['dir']}/{commands['skillPrefix']}{name}/SKILL.md" for name in authoring_commands())
    return sorted(f"{commands['dir']}/{name}{commands['ext']}" for name in authoring_commands())


def generated_lists() -> dict[str, list[str]]:
    """outputDir -> the authoringOnly list of its generated manifest."""
    out = {}
    for manifest in platform_manifests():
        tree = manifest["outputDir"]
        data = json.loads((implementation_root() / tree / MANIFEST_NAME).read_text(encoding="utf-8"))
        out[tree] = data["authoringOnly"]
    return out


def withheld_present(target: Path) -> set[str]:
    """Every authoring-only path that exists in the target."""
    return {f"{tree}/{rel}" for tree, rels in generated_lists().items()
            for rel in rels if (target / tree / rel).exists()}


def all_withheld(trees: tuple[str, ...] | None = None) -> set[str]:
    return {f"{tree}/{rel}" for tree, rels in generated_lists().items() for rel in rels
            if trees is None or tree in trees}


def swept_trees() -> tuple[str, ...]:
    """The trees that the installer replaces as a whole, so that an old copy of unknown origin goes too."""
    return tuple(tree for tree in generated_lists() if tree not in CLIENT_OWNED_TREES)


class TestGeneratorListsAuthoringCommands(unittest.TestCase):
    def test_prepare_release_is_the_authoring_command(self) -> None:
        # Guards against a vacuous suite: today exactly one command is authoring-only.
        self.assertEqual(authoring_commands(), {"prepare-release"})

    def test_manifest_lists_exactly_the_authoring_commands(self) -> None:
        for manifest in platform_manifests():
            tree = manifest["outputDir"]
            with self.subTest(platform=manifest["platform"]):
                data = json.loads((implementation_root() / tree / MANIFEST_NAME)
                                  .read_text(encoding="utf-8"))
                self.assertEqual(data["authoringOnly"], expected_authoring_only(manifest))
                for rel in data["authoringOnly"]:
                    self.assertIn(rel, data["files"])
                    self.assertTrue((implementation_root() / tree / rel).is_file(),
                                    f"the mirror must keep {tree}/{rel}")

    def test_generator_rejects_unknown_or_missing_audience(self) -> None:
        if not shutil.which("node"):
            self.skipTest("node not on PATH")
        for frontmatter_line in ("audience: Authoring", None):
            with self.subTest(audience=frontmatter_line), \
                    tempfile.TemporaryDirectory(prefix="emage-audience-") as tmp:
                knowledge = Path(tmp) / "knowledge"
                shutil.copytree(knowledge_root(), knowledge)
                command = knowledge / "commands" / "prepare-release.md"
                text = command.read_text(encoding="utf-8")
                replacement = "" if frontmatter_line is None else frontmatter_line + "\n"
                command.write_text(text.replace("audience: authoring\n", replacement, 1),
                                   encoding="utf-8")
                proc = subprocess.run(
                    ["node", str(implementation_root() / "scripts" / "sync.mjs"),
                     "--root", str(implementation_root()), "--knowledge", str(knowledge),
                     "--check"],
                    capture_output=True, text=True, timeout=300, check=False)
                self.assertNotEqual(proc.returncode, 0, proc.stdout)
                self.assertIn("audience:", proc.stderr)
                self.assertIn("prepare-release.md", proc.stderr)


class _InstallFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not shutil.which("bash"):
            raise unittest.SkipTest("bash not available on PATH")
        cls._tmp = tempfile.TemporaryDirectory(prefix="emage-command-audience-")
        cls.tmp = Path(cls._tmp.name)
        cls.no_rsync = path_without_rsync(cls.tmp)
        if not all_withheld():
            raise AssertionError("no authoring-only command is listed; the suite would be vacuous")

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def copiers(self):
        out = [("cp", self.no_rsync)]
        if shutil.which("rsync"):
            out.insert(0, ("rsync", None))
        return out

    def install(self, target: Path, *args: str, path: str | None = None) -> None:
        proc = run_installer(INSTALLER, target, *args, path=path)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def plant_stale_copies(self, target: Path) -> None:
        """What an install before T725 left: every authoring-only command."""
        for rel in all_withheld(swept_trees()):
            (target / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(implementation_root() / rel, target / rel)


class TestTargetInstallWithholds(_InstallFixture):
    def test_platform_all_target_has_no_authoring_command(self) -> None:
        for label, path in self.copiers():
            with self.subTest(copier=label):
                target = self.tmp / f"all-{label}"
                self.install(target, "--platform", "all", path=path)
                self.assertEqual(withheld_present(target), set())
                self.assertEqual(list(target.rglob("*prepare-release*")), [])
                # A `both` command still ships: the filter is not over-broad.
                self.assertTrue((target / ".claude/commands/plan.md").is_file())
                self.assertTrue((target / ".github/prompts/plan.prompt.md").is_file())

    def test_each_single_platform_target_has_no_authoring_command(self) -> None:
        for platform in SINGLE_PLATFORMS:
            with self.subTest(platform=platform):
                target = self.tmp / f"single-{platform}"
                self.install(target, "--platform", platform)
                self.assertEqual(list(target.rglob("*prepare-release*")), [])

    def test_dry_run_of_a_target_install_writes_nothing(self) -> None:
        target = self.tmp / "dry-run"
        proc = run_installer(INSTALLER, target, "--platform", "all", "--dry-run")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertFalse(target.exists())


class TestAuthoringCheckoutKeeps(_InstallFixture):
    def test_registry_file_marks_an_authoring_checkout(self) -> None:
        for label, path in self.copiers():
            with self.subTest(copier=label):
                target = self.tmp / f"authoring-{label}"
                (target / AUTHORING_MARKER).parent.mkdir(parents=True)
                (target / AUTHORING_MARKER).write_text("{}\n", encoding="utf-8")
                self.install(target, "--platform", "all", path=path)
                self.assertEqual(withheld_present(target), all_withheld())
                for rel in all_withheld():
                    self.assertEqual((target / rel).read_bytes(),
                                     (implementation_root() / rel).read_bytes())

    def test_implementation_dir_alone_is_not_an_authoring_checkout(self) -> None:
        # Every target has implementation/runtime/; only the registry file counts.
        target = self.tmp / "runtime-only"
        (target / "implementation" / "registry").mkdir(parents=True)
        self.install(target, "--platform", "all")
        self.assertEqual(withheld_present(target), set())

    def test_repository_root_is_an_authoring_checkout(self) -> None:
        self.assertTrue((repo_root() / AUTHORING_MARKER).is_file())
        # The declared drift of the root-parity gate: a tree that waits for the user's approved root refresh.
        declared = json.loads(ROOT_DRIFT.read_text(encoding="utf-8"))["drift"]
        # A declared path is either not in the root yet or there with other content (T1013); only the first is absent.
        absent = {path for path in declared if not (repo_root() / path).exists()}
        self.assertEqual(withheld_present(repo_root()), all_withheld() - absent)
        self.assertLessEqual(all_withheld(swept_trees()), withheld_present(repo_root()))


class TestStaleCopiesAreRemoved(_InstallFixture):
    def _refresh_removes(self, mode: str) -> None:
        for label, path in self.copiers():
            with self.subTest(copier=label, mode=mode):
                target = self.tmp / f"stale{mode}-{label}"
                self.install(target, "--platform", "all", path=path)
                self.plant_stale_copies(target)
                self.assertEqual(withheld_present(target), all_withheld(swept_trees()))
                proc = run_installer(INSTALLER, target, "--platform", "all", mode,
                                     "--dry-run", path=path)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                self.assertIn("prepare-release", proc.stdout)
                self.assertEqual(withheld_present(target), all_withheld(swept_trees()), "dry-run removed")
                self.install(target, "--platform", "all", mode, path=path)
                self.assertEqual(withheld_present(target), set())

    def test_update_removes_a_stale_copy(self) -> None:
        self._refresh_removes("--update")

    def test_projections_only_removes_a_stale_copy(self) -> None:
        self._refresh_removes("--projections-only")


class TestSymlinkedAuthoringMarkerIsRefused(_InstallFixture):
    """SEC-T725-03: a link on the marker path could switch the filter off (``-f`` follows it, and
    under ``--projections-only`` implementation/ is not a managed path). Refused before any write."""

    def _plant(self, target: Path, link: str) -> None:
        real = self.tmp / f"{target.name}-real"
        (real / "registry").mkdir(parents=True)
        (real / "registry" / "index.json").write_text("{}\n", encoding="utf-8")
        if link == "implementation":
            shutil.rmtree(target / "implementation", ignore_errors=True)
            (target / "implementation").symlink_to(real)
        elif link == "registry":
            (target / "implementation").mkdir(exist_ok=True)
            (target / "implementation" / "registry").symlink_to(real / "registry")
        else:
            (target / "implementation" / "registry").mkdir(parents=True, exist_ok=True)
            (target / AUTHORING_MARKER).symlink_to(real / "registry" / "index.json")

    def test_a_link_on_the_marker_path_stops_the_run_before_any_write(self) -> None:
        for mode in ("--projections-only", "--update"):
            for link in ("implementation", "registry", "index.json"):
                with self.subTest(mode=mode, link=link):
                    target = self.tmp / f"marker-link{mode}-{link.replace('.', '-')}"
                    self.install(target, "--platform", "claude-code")
                    self.plant_stale_copies(target)
                    self._plant(target, link)
                    before = _snapshot(target)
                    proc = run_installer(INSTALLER, target, "--platform", "claude-code", mode)
                    self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                    self.assertTrue("authoring-checkout marker path" in proc.stderr
                                    or "refusing to write through a symlink" in proc.stderr, proc.stderr)
                    self.assertEqual(_snapshot(target), before, "the refused run wrote")

    def test_projections_only_names_the_marker_link(self) -> None:
        # implementation/ is not a managed path here, so only the new guard can refuse it.
        target = self.tmp / "marker-link-message"
        self.install(target, "--platform", "claude-code")
        self._plant(target, "implementation")
        proc = run_installer(INSTALLER, target, "--platform", "claude-code", "--projections-only")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("refusing a symlink on the authoring-checkout marker path", proc.stderr)
        self.assertIn("Nothing was written.", proc.stderr)


class TestWithholdNeverDeletesTheSource(unittest.TestCase):
    """SEC-T725-01: when the target tree, or the directory of an entry, is the source's own
    directory (a bind mount; a symlink is the same for ``-ef`` and stands in for it here, with the
    symlink guard stubbed out as a bind mount would pass it), nothing is removed from it."""

    def _run(self, root: Path, target_tree: Path) -> subprocess.CompletedProcess:
        script = ("set -eu\nDRY_RUN=0\n"
                  f"TARGET={str(root / 'target')!r}\nIMPLEMENTATION={str(root / 'impl')!r}\n"
                  + _bash_functions("ascii_printable", "printable", "run", "withhold_authoring_only")
                  + "\ntarget_is_authoring_checkout() { return 1; }\n"
                  "authoring_only_paths() { printf '%s\\n' commands/prepare-release.md; }\n"
                  "refuse_unsafe_path() { :; }\n"
                  "withhold_authoring_only .claude\n")
        return subprocess.run(["bash", "-c", script], capture_output=True, text=True, timeout=60, check=False)

    def _layout(self, root: Path) -> Path:
        source = root / "impl" / ".claude" / "commands"
        source.mkdir(parents=True)
        (source / "prepare-release.md").write_text("authoring\n", encoding="utf-8")
        (root / "target").mkdir()
        return source / "prepare-release.md"

    def test_an_aliased_tree_or_commands_directory_keeps_the_source_file(self) -> None:
        for alias in ("tree", "commands"):
            with self.subTest(alias=alias), tempfile.TemporaryDirectory(prefix="emage-withhold-") as tmp:
                root = Path(tmp)
                source_file = self._layout(root)
                if alias == "tree":
                    (root / "target" / ".claude").symlink_to(root / "impl" / ".claude")
                else:
                    (root / "target" / ".claude").mkdir()
                    (root / "target" / ".claude" / "commands").symlink_to(source_file.parent)
                proc = self._run(root, root / "target" / ".claude")
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertTrue(source_file.is_file(), "the source mirror's command was deleted")
                expected = ("no authoring-only command is removed from it" if alias == "tree"
                            else "commands/prepare-release.md is not removed from it")
                self.assertIn(expected, proc.stderr)

    def test_a_separate_target_copy_is_still_removed_even_when_hard_linked(self) -> None:
        for kind in ("copy", "hardlink"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory(prefix="emage-withhold-") as tmp:
                root = Path(tmp)
                source_file = self._layout(root)
                commands = root / "target" / ".claude" / "commands"
                commands.mkdir(parents=True)
                if kind == "copy":
                    shutil.copyfile(source_file, commands / "prepare-release.md")
                else:
                    os.link(source_file, commands / "prepare-release.md")
                proc = self._run(root, root / "target" / ".claude")
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertFalse((commands / "prepare-release.md").exists(), "the target copy was kept")
                self.assertEqual(source_file.read_text(encoding="utf-8"), "authoring\n")


class TestBadAuthoringOnlyEntryIsRefused(_InstallFixture):
    def _repo_with(self, name: str, mutate) -> Path:
        """A copy of scripts/ and implementation/ whose .claude manifest data ``mutate`` edits
        in place; ``mutate`` returning False deletes the manifest instead."""
        repo = self.tmp / name
        shutil.copytree(repo_root() / "scripts", repo / "scripts",
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(implementation_root(), repo / "implementation",
                        ignore=shutil.ignore_patterns("__pycache__", "_index"))
        manifest = repo / "implementation" / ".claude" / MANIFEST_NAME
        data = json.loads(manifest.read_text(encoding="utf-8"))
        if mutate(data) is False:
            manifest.unlink()
        else:
            manifest.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        return repo

    def _assert_refused(self, name: str, mutate) -> None:
        repo = self._repo_with(f"bad-repo-{name}", mutate)
        target = self.tmp / f"bad-target-{name}"
        proc = run_installer(repo / "scripts" / "install.sh", target, "--platform", "claude-code")
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("authoringOnly", proc.stderr)
        self.assertFalse(target.exists(), "the installer wrote before refusing")

    def test_unsafe_entries_stop_the_install_before_any_write(self) -> None:
        cases = {"parent": ["../AGENTS.md"], "absolute": ["/etc/passwd"],
                 "not-a-list": "commands/plan.md", "newline": ["a\nb"]}
        for name, entry in cases.items():
            with self.subTest(case=name):
                self._assert_refused(name, lambda data, entry=entry: data.update(authoringOnly=entry))

    def test_a_missing_list_or_manifest_fails_closed(self) -> None:
        """SEC-T725-02, SEC-T762-05: no longer read as an empty list (which kept every
        authoring-only command in the target)."""
        cases = {"missing-key": lambda data: data.pop("authoringOnly"),
                 "missing-files-key": lambda data: data.pop("files"),
                 "missing-manifest": lambda data: False}
        for name, mutate in cases.items():
            with self.subTest(case=name):
                self._assert_refused(name, mutate)


class TestAuthoringOnlyListScript(unittest.TestCase):
    """scripts/authoring-only-paths.py on its own: each check, on a synthetic manifest."""

    SCRIPT = repo_root() / "scripts" / "authoring-only-paths.py"

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory(prefix="emage-authoring-list-")
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        (self.root / "platforms").mkdir()
        self.platform({"outputDir": ".claude", "fileMap": {"commands": {"dir": "commands", "ext": ".md"}}})
        self.files = ["agents/a.md", "commands/plan.md", "commands/prepare-release.md", "settings.json"]

    def platform(self, spec: dict, name: str = "claude-code") -> None:
        (self.root / "platforms" / f"{name}.json").write_text(json.dumps(spec), encoding="utf-8")

    def run_script(self, entries, *, tree: str = ".claude", platform: str = "claude-code",
                   kept=("settings.json", "settings.local.json"), extra: dict | None = None):
        data = {"platform": platform, "files": self.files, "authoringOnly": entries, **(extra or {})}
        manifest = self.root / "manifest.json"
        manifest.write_text(json.dumps(data), encoding="utf-8")
        return subprocess.run(["python3", "-I", str(self.SCRIPT), str(manifest), str(self.root / "platforms"),
                               tree, *kept], capture_output=True, text=True, timeout=60, check=False)

    def assert_refused(self, proc, reason: str) -> None:
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertEqual(proc.stdout, "", "a refused list must print nothing")
        self.assertIn(reason, proc.stderr)

    def test_the_shipped_form_is_printed(self) -> None:
        proc = self.run_script(["commands/prepare-release.md"])
        self.assertEqual((proc.returncode, proc.stdout), (0, "commands/prepare-release.md\n"), proc.stderr)

    def test_every_shipped_manifest_passes(self) -> None:
        for manifest in platform_manifests():
            tree = manifest["outputDir"]
            with self.subTest(tree=tree):
                proc = subprocess.run(
                    ["python3", "-I", str(self.SCRIPT), str(implementation_root() / tree / MANIFEST_NAME),
                     str(PLATFORMS_DIR), tree], capture_output=True, text=True, timeout=60, check=False)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertEqual(proc.stdout.splitlines(), expected_authoring_only(manifest))

    def test_an_entry_not_listed_in_files_is_refused(self) -> None:
        self.assert_refused(self.run_script(["commands/not-generated.md"]), "is not listed in files")

    def test_an_entry_outside_the_commands_directory_is_refused(self) -> None:
        for entry in ("agents/a.md", "settings.json"):
            with self.subTest(entry=entry):
                self.assert_refused(self.run_script([entry]), "commands directory")

    def test_a_nested_entry_or_the_directory_itself_is_refused(self) -> None:
        self.files += ["commands/sub/x.md", "commands"]
        for entry in ("commands/sub/x.md", "commands"):
            with self.subTest(entry=entry):
                self.assert_refused(self.run_script([entry]), "commands directory")

    def test_a_platform_without_commands_may_list_nothing(self) -> None:
        self.platform({"outputDir": ".cline", "fileMap": {}}, "cline")
        self.assertEqual(self.run_script([], tree=".cline", platform="cline").returncode, 0)
        self.assert_refused(self.run_script(["commands/plan.md"], tree=".cline", platform="cline"),
                            "commands directory")

    def test_a_command_generated_as_a_skill_must_be_a_prefixed_skill(self) -> None:
        self.platform({"outputDir": ".agents", "fileMap": {"commands": {"dir": "skills", "skillPrefix": "emage-"}}},
                      "antigravity")
        good = "skills/emage-prepare-release/SKILL.md"
        bad = ("skills/release-workflow/SKILL.md", "skills/emage-/SKILL.md", "skills/emage-x/other.md",
               "skills/emage-x/a/SKILL.md", "skills/emage-x")
        self.files += [good, *bad]
        proc = self.run_script([good], tree=".agents", platform="antigravity")
        self.assertEqual((proc.returncode, proc.stdout), (0, good + "\n"), proc.stderr)
        for entry in bad:
            with self.subTest(entry=entry):
                self.assert_refused(self.run_script([entry], tree=".agents", platform="antigravity"), "commands directory")
        for prefix in ("", 1):
            self.platform({"outputDir": ".agents", "fileMap": {"commands": {"dir": "skills", "skillPrefix": prefix}}},
                          "antigravity")
            self.assert_refused(self.run_script([good], tree=".agents", platform="antigravity"), "skillPrefix")

    def test_an_entry_under_a_kept_name_is_refused(self) -> None:
        # A commands directory that is also a kept project-local name (GitHub's workflows/, say).
        self.platform({"outputDir": ".github", "fileMap": {"commands": {"dir": "workflows", "ext": ".yml"}}},
                      "github")
        self.files.append("workflows/release.yml")
        proc = self.run_script(["workflows/release.yml"], tree=".github", platform="github",
                               kept=("workflows", "CODEOWNERS"))
        self.assert_refused(proc, "project-local name")

    def test_a_kept_name_at_any_depth_is_refused(self) -> None:
        """SEC-T938-01: rsync --exclude=<name> keeps a file of that name at any depth, so a kept
        name as the last (or any) component is the project's own, not only as the first."""
        self.files.append("commands/copilot-instructions.md")
        proc = self.run_script(["commands/copilot-instructions.md"], kept=("copilot-instructions.md",))
        self.assert_refused(proc, "project-local name")

    def test_a_dot_component_is_refused(self) -> None:
        """SEC-T938-01: `commands/.` names the directory itself; it is not a plain relative path."""
        self.files += ["commands/.", "commands/./plan.md"]
        for entry in ("commands/.", "commands/./plan.md"):
            with self.subTest(entry=entry):
                self.assert_refused(self.run_script([entry]), "is not a plain relative path")

    def test_every_shipped_manifest_passes_with_the_installer_kept_names(self) -> None:
        """The kept names are the arrays install.sh passes (tree_kept_names), read from its source."""
        installer = (repo_root() / "scripts" / "install.sh").read_text(encoding="utf-8")
        arrays = {".github": "GITHUB", ".opencode": "OPENCODE", ".claude": "CLAUDE", ".cline": "CLINE",
                  ".agents": "AGENTS", ".codex": "CODEX"}
        for manifest in platform_manifests():
            tree = manifest["outputDir"]
            with self.subTest(tree=tree):
                match = re.search(rf"^{arrays[tree]}_LOCAL_PATHS=\((.*?)\)", installer, re.S | re.M)
                self.assertIsNotNone(match, tree)
                kept = match.group(1).split()
                self.assertTrue(kept, tree)
                proc = subprocess.run(
                    ["python3", "-I", str(self.SCRIPT), str(implementation_root() / tree / MANIFEST_NAME),
                     str(PLATFORMS_DIR), tree, *kept], capture_output=True, text=True, timeout=60, check=False)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                self.assertEqual(proc.stdout.splitlines(), expected_authoring_only(manifest))

    def test_a_platform_file_for_another_tree_is_refused(self) -> None:
        self.assert_refused(self.run_script(["commands/prepare-release.md"], tree=".opencode"), "outputDir")

    def test_missing_keys_and_bad_types_are_refused(self) -> None:
        cases = {"no-files": ({"files": None}, "files is not a list"),
                 "bad-platform": ({"platform": "../x"}, "plain platform name"),
                 "unknown-platform": ({"platform": "nope"}, "unreadable")}
        for name, (extra, reason) in cases.items():
            with self.subTest(case=name):
                self.assert_refused(self.run_script(["commands/prepare-release.md"], extra=extra), reason)
        manifest = self.root / "manifest.json"
        manifest.write_text(json.dumps({"platform": "claude-code", "files": []}), encoding="utf-8")
        proc = subprocess.run(["python3", "-I", str(self.SCRIPT), str(manifest), str(self.root / "platforms"),
                               ".claude"], capture_output=True, text=True, timeout=60, check=False)
        self.assert_refused(proc, "the authoringOnly key is missing")


if __name__ == "__main__":
    unittest.main()
