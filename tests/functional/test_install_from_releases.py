"""Updates from real older releases keep the user's own files (T1032, ADR-020).

The installers of v13.0.0 (four assistants) and v14.0.0 (six) run from their ``git archive`` trees, then this
repository's installer, with and without rsync. v8.0.0 stands for the releases that installed prepare-release.
Needs the three tags (the ``unit-tests`` CI job fetches them); without one a test skips locally and fails in CI.
"""
from __future__ import annotations

import io
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path

from tests._helpers.repo import repo_root
from tests.functional.test_install_cursor_removal import unavailable
from tests.functional.test_install_owned_tree import RECORD, state
from tests.functional.test_install_projections_only import path_without_rsync, run_installer

INSTALLER = repo_root() / "scripts" / "install.sh"
SAVED, SUFFIX = ".emage-code-saved", ".before-emage-code"
OLD_TREES = (".github", ".opencode", ".claude", ".cline", ".clinerules")
NEW_TREES = (".agents", ".codex")
OWN = {rel: f"my own {rel}\n" for rel in (
    ".claude/agents/mine.md", ".claude/rules/mine.md", ".claude/skills/mine/SKILL.md", ".claude/settings.local.json",
    ".claude/commands/prepare-release.md", ".clinerules/mine.md", ".cline/skills/mine/SKILL.md",
    ".opencode/agents/mine.md", ".github/agents/mine.agent.md", ".github/workflows/ci.yml", ".github/CODEOWNERS",
    ".github/SECURITY.md", ".github/renovate.json", ".github/actions/build/action.yml", ".github/ISSUE_TEMPLATE.md")}
# An agent of ours with a shorter tool list: the user's only protection, so it must not be lost in silence.
CHANGED = ".claude/agents/qa-engineer.md"
CONFIGS = ("mcp.json", "opencode.json", "mcp_config.json", "config.toml", ".provenance.json")


def extract(tag: str, folder: Path) -> Path:
    git = ["git", "-C", str(repo_root())]
    probe = subprocess.run([*git, "rev-parse", "--verify", "-q", f"refs/tags/{tag}^{{commit}}"], capture_output=True,
                           check=False)
    if probe.returncode != 0:
        unavailable(f"tag {tag} is not available (run: git fetch --depth=1 origin tag {tag})")
    data = subprocess.run([*git, "archive", "--format=tar", tag], capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        tar.extractall(folder / tag, filter="data")
    return folder / tag / "scripts" / "install.sh"


class FromReleases(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        if not shutil.which("bash"):
            unavailable("bash not available on PATH")
        tmp = tempfile.TemporaryDirectory(prefix="emage-from-releases-")
        cls.addClassCleanup(tmp.cleanup)
        cls.tmp = Path(tmp.name)
        cls.old = {tag: extract(tag, cls.tmp) for tag in ("v8.0.0", "v13.0.0", "v14.0.0")}
        cls.copiers = [("cp", path_without_rsync(cls.tmp))] + ([("rsync", None)] if shutil.which("rsync") else [])
        cls.fresh = cls.tmp / "fresh"
        cls.install(INSTALLER, cls.fresh)

    @classmethod
    def install(cls, installer: Path, target: Path, *flags: str, path: str | None = None, platform: str = "all") -> str:
        proc = run_installer(installer, target, "--platform", platform, *flags, path=path)
        if proc.returncode != 0:
            raise AssertionError(proc.stdout + proc.stderr)
        return proc.stderr

    def contents(self, root: Path) -> dict[str, bytes]:
        """The assistant folders without the merged configurations."""
        return {p.relative_to(root).as_posix(): p.read_bytes() for tree in OLD_TREES + NEW_TREES
                for p in (root / tree).rglob("*") if p.is_file() and not p.name.endswith(CONFIGS)}

    def add_own_files(self, target: Path) -> None:
        for rel, text in OWN.items():
            (target / rel).parent.mkdir(parents=True, exist_ok=True)
            (target / rel).write_text(text, encoding="utf-8")
        text = (target / CHANGED).read_text(encoding="utf-8")
        lines = [line for line in text.splitlines(keepends=True) if not line.startswith("tools:")]
        self.assertLess(len(lines), len(text.splitlines()), "no tool list to shorten")
        (target / CHANGED).write_text("".join([lines[0], "tools: Read\n", *lines[1:]]), encoding="utf-8")

    def assert_current(self, target: Path, own: dict[str, str]) -> None:
        wanted = self.contents(self.fresh) | {rel: text.encode() for rel, text in own.items()}
        found = self.contents(target)
        self.assertEqual(sorted(found), sorted(wanted))
        self.assertEqual([rel for rel in found if found[rel] != wanted[rel]], [])

    def update_from(self, tag: str, name: str, path: str | None, *flags: str) -> None:
        target = self.tmp / name
        self.install(self.old[tag], target, path=path)
        self.assertEqual((target / ".codex").exists(), tag == "v14.0.0")
        self.assertFalse((target / ".claude" / RECORD).exists())
        self.add_own_files(target)
        before, changed = state(target), (target / CHANGED).read_bytes()
        err = self.install(INSTALLER, target, *flags, path=path)
        after = state(target)
        self.assertEqual([rel for rel in OWN if after[rel] != before[rel]], [], "an own file was written")
        self.assert_current(target, OWN)
        copies = {p.relative_to(target).as_posix() for p in target.rglob(f"*{SUFFIX}*") if p.is_file()}
        saved = f"{SAVED}/{CHANGED}{SUFFIX}"
        self.assertEqual(copies - {f"AGENTS.md{SUFFIX}", f"CLAUDE.md{SUFFIX}"}, {saved})
        self.assertEqual((target / saved).read_bytes(), changed)
        self.assertIn(f"its content is saved as {target}/{saved}.", err)
        self.assertEqual(err.count("emage.code no longer ships"), 1, err)
        self.assertIn("emage.code no longer ships .claude/commands/prepare-release.md", err)
        # The JSON merges rewrite their files with the same bytes, so the times of those are not compared.
        err = self.install(INSTALLER, target, *flags, path=path)
        again = state(target)
        self.assertEqual({rel: entry[:2] for rel, entry in again.items()}, {rel: entry[:2] for rel, entry in after.items()})
        self.assertEqual([rel for rel in again if not rel.endswith(CONFIGS) and rel.startswith(OLD_TREES + NEW_TREES)
                          and again[rel] != after[rel]], [])
        self.assertNotRegex(err, "is saved as|no longer ships|there was no|older version")

    def test_the_first_update_keeps_every_own_file_and_the_second_changes_nothing(self) -> None:
        for tag in ("v13.0.0", "v14.0.0"):
            for label, path in self.copiers:
                for flags in ((), ("--update",), ("--projections-only",)):
                    with self.subTest(tag=tag, copier=label, flags=flags):
                        if tag == "v13.0.0" and flags == ("--projections-only",):
                            continue  # the same code as the other two; v14.0.0 covers the mode
                        self.update_from(tag, f"{tag}-{label}{''.join(flags)}", path, *flags)

    def test_back_to_v14_and_forward_again(self) -> None:
        """The older installer writes its versions over ours and, with --update, deletes own files and records."""
        for label, path in self.copiers:
            for flags in ((), ("--update",)):
                with self.subTest(copier=label, flags=flags):
                    target = self.tmp / f"back-{label}{''.join(flags)}"
                    self.install(INSTALLER, target, path=path)
                    own = {} if flags else {".claude/agents/mine.md": "mine\n"}
                    for rel, text in own.items():
                        (target / rel).write_text(text, encoding="utf-8")
                    self.install(self.old["v14.0.0"], target, *flags, path=path)
                    self.assertEqual((target / ".claude" / RECORD).exists(), not flags)
                    err = self.install(INSTALLER, target, *flags, path=path)
                    self.assert_current(target, own)
                    self.assertFalse((target / SAVED).exists())
                    self.assertNotRegex(err, "you changed|no longer ships|there was no")

    def test_the_authoring_command_of_an_old_release_is_removed(self) -> None:
        target = self.tmp / "v8"
        self.install(self.old["v8.0.0"], target, platform="claude-code")
        self.assertTrue((target / ".claude/commands/prepare-release.md").is_file())
        err = self.install(INSTALLER, target, "--update", platform="claude-code")
        self.assertFalse((target / ".claude/commands/prepare-release.md").exists())
        self.assertFalse((target / SAVED).exists())
        self.assertNotIn("no longer ships", err)


if __name__ == "__main__":
    unittest.main()
