"""An install keeps what the project has written itself (T1026; QA-T1019-01, -05).

Before T1026 ``install.sh`` without ``--update`` copied its whole ``docs/`` over that of the project.
Adding an assistant to a project that already had emage.code replaced both task lists by the empty
templates, with exit code 0 and no message. A first install replaced the project's own ``AGENTS.md`` in
the same silence, and its ``CLAUDE.md`` with a note but without a copy.

Now an existing file under ``docs/`` stays byte for byte, and an ``AGENTS.md`` or ``CLAUDE.md`` that
emage.code did not write is copied to ``<name>.before-emage-code`` before it is replaced.

Every test runs the installer of this worktree against temporary targets, with ``rsync`` and, where files
are copied into ``docs/``, with ``rsync`` absent from ``PATH`` (the CI image has none).
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests._helpers.repo import implementation_root, repo_root
from tests.functional.test_install_projections_only import _snapshot, run_installer
from tests.functional.test_install_target_inside_repo import _paths
from tests.functional.test_install_update_root import _CopierMatrix, path_without

INSTALLER = repo_root() / "scripts" / "install.sh"
SOURCE_DOCS = implementation_root() / "docs"
DOCS_FILES = sorted(p.relative_to(SOURCE_DOCS).as_posix() for p in SOURCE_DOCS.rglob("*")
                    if p.is_file() and "__pycache__" not in p.parts)
# Windows line endings and a row that --update would drop: a plain install must touch neither.
ACTIVE = ("# Our tasks\r\n\r\n"
          "| ID | Title | Owner | Status | Priority | Depends on | Last update |\r\n"
          "|----|-------|-------|--------|----------|-----------|-------------|\r\n"
          "| T001 | Our first task | backend-developer | in_progress | P0 | — | 2026-12-01 |\r\n"
          "| note | not a task row | — | pending | P2 | — | 2026-12-01 |\r\n").encode()
COMPLETED = ("# Done\n\n| ID | Title | Owner | Done on | Outcome / artifact |\n|---|---|---|---|---|\n"
             "| T000 | Our setup | devops-engineer | 2026-11-30 | `README.md` |\n").encode()
OWN = b"# Our rules\n\nAlways answer in Welsh.\n"
SUFFIX = ".before-emage-code"


def _write_own_docs(target: Path) -> None:
    """Every shipped file under docs/ gets content of the project, and docs/ a file of its own."""
    for rel in DOCS_FILES:
        (target / "docs" / rel).write_bytes(f"our own {rel}\n".encode())
    (target / "docs/tasks/active-tasks.md").write_bytes(ACTIVE)
    (target / "docs/tasks/completed-tasks.md").write_bytes(COMPLETED)
    (target / "docs/our-notes.md").write_text("not shipped by emage.code\n", encoding="utf-8")
    # Older than every shipped file: `rsync --update` in place of `--ignore-existing` would replace them.
    for path in (target / "docs").rglob("*"):
        if path.is_file():
            os.utime(path, (0, 0))


def _copies(target: Path) -> list[str]:
    return sorted(rel for rel in _paths(target) if SUFFIX in rel)


class TestDocsStayWithoutUpdate(_CopierMatrix):

    def _project(self, name: str) -> Path:
        target = self.tmp / name
        shutil.copytree(self.fresh, target, symlinks=True)
        _write_own_docs(target)
        return target

    def _install(self, target: Path, *args: str, path: str | None = None) -> subprocess.CompletedProcess[str]:
        proc = run_installer(INSTALLER, target, *args, path=path)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return proc

    def test_a_second_install_leaves_every_existing_file(self) -> None:
        """The same assistant again, another one, and all of them. The snapshot holds content, mode and
        time, so an untouched file is proven, not a rewritten one."""
        self.assertEqual(len(DOCS_FILES), 10, DOCS_FILES)
        for label, path in self.copiers():
            for platform in ("claude-code", "codex", "all"):
                with self.subTest(copier=label, platform=platform):
                    target = self._project(f"again-{label}-{platform}")
                    before = _snapshot(target / "docs")
                    self._install(target, "--platform", platform, path=path)
                    self.assertEqual(_snapshot(target / "docs"), before)

    def test_missing_files_are_added(self) -> None:
        for label, path in self.copiers():
            with self.subTest(copier=label):
                target = self._project(f"missing-{label}")
                (target / "docs/plans/_template.md").unlink()
                shutil.rmtree(target / "docs/decisions")
                before = _snapshot(target / "docs")
                self._install(target, "--platform", "claude-code", path=path)
                after = _snapshot(target / "docs")
                added = {"plans/_template.md", "decisions/_template.md"}
                self.assertEqual(set(after) - set(before), added)
                self.assertEqual({rel: after[rel] for rel in before}, before)
                for rel in added:
                    self.assertEqual((target / "docs" / rel).read_bytes(), (SOURCE_DOCS / rel).read_bytes())

    def test_a_new_project_gets_the_shipped_files(self) -> None:
        for label, path in self.copiers():
            with self.subTest(copier=label):
                target = self.tmp / f"new-{label}"
                self._install(target, "--platform", "cline", path=path)
                self.assertEqual({rel: (target / "docs" / rel).read_bytes() for rel in _snapshot(target / "docs")},
                                 {rel: (SOURCE_DOCS / rel).read_bytes() for rel in DOCS_FILES})

    def test_a_link_to_a_missing_file_stays_a_link(self) -> None:
        """Nothing is written through it, and it does not stop the run (TL-T1026-04)."""
        for label, path in self.copiers():
            for flags in ((), ("--update",)):
                with self.subTest(copier=label, flags=flags):
                    name = f"dangling-{label}-{'-'.join(flags) or 'plain'}"
                    target, outside = self._project(name), self.tmp / f"{name}-outside.md"
                    link = target / "docs/plans/_template.md"
                    link.unlink()
                    link.symlink_to(outside)
                    self._install(target, "--platform", "claude-code", *flags, path=path)
                    self.assertEqual(os.readlink(link), str(outside))
                    self.assertFalse(outside.exists())

    def test_a_closed_folder_stays_closed(self) -> None:
        """SEC-T1026-01, docs/ only: `rsync -a` gave an existing folder the mode that it has in the clone."""
        folders = ("docs", *sorted({f"docs/{rel.partition('/')[0]}" for rel in DOCS_FILES if "/" in rel}))
        self.assertIn("docs/tasks", folders)
        for label, path in self.copiers():
            for flags in ((), ("--update",)):
                with self.subTest(copier=label, flags=flags):
                    target = self._project(f"closed-{label}-{'-'.join(flags) or 'plain'}")
                    (target / "docs/plans/_template.md").unlink()
                    for rel in folders:
                        os.chmod(target / rel, 0o700)
                    self._install(target, "--platform", "claude-code", *flags, path=path)
                    self.assertEqual({rel: oct((target / rel).stat().st_mode & 0o777) for rel in folders},
                                     dict.fromkeys(folders, "0o700"))
                    self.assertTrue((target / "docs/plans/_template.md").is_file(), "a missing file is still added")

    def test_closed_program_and_assistant_folders_stay_closed(self) -> None:
        """SEC-T1026-01, the rest: implementation/runtime/ and the seven assistant folders, and what is below."""
        self.assertTrue((self.fresh / "implementation/runtime/memory/context_retriever_mcp_server").is_dir())
        for label, path in self.copiers():
            for flags in ((), ("--update",)):
                with self.subTest(copier=label, flags=flags):
                    target = self._project(f"closed-all-{label}-{'-'.join(flags) or 'plain'}")
                    roots = ("implementation", ".github", ".opencode", ".claude", ".cline", ".clinerules", ".codex",
                             ".agents", ".vscode")
                    folders = [p for rel in roots for p in (target / rel, *(target / rel).rglob("*")) if p.is_dir()]
                    changed = (target / ".claude/commands/plan.md", target / "implementation/runtime/memory/build.py")
                    for file in changed:
                        file.write_text("changed\n", encoding="utf-8")
                    for folder in folders:
                        folder.chmod(0o700)
                    self._install(target, "--platform", "all", *flags, path=path)
                    self.assertEqual([str(p) for p in folders if p.stat().st_mode & 0o777 != 0o700], [])
                    for file in changed:
                        self.assertNotEqual(file.read_text(encoding="utf-8"), "changed\n")

    def test_a_cp_that_fails_on_no_clobber_is_enough(self) -> None:
        """`cp -n` exits 1 on some systems when it skips a file, so the installer must not depend on it."""
        farm = Path(path_without(self.tmp, "rsync", "cp"))
        wrapper = farm / "cp"
        wrapper.write_text('#!/bin/sh\nfor a in "$@"; do case "$a" in --) break ;; '
                           '-*n*) echo "cp: no -n here" >&2; exit 1 ;; esac; done\n'
                           f'exec {shutil.which("cp")} "$@"\n', encoding="utf-8")
        wrapper.chmod(0o755)
        for flags in ((), ("--update",)):
            with self.subTest(flags=flags):
                target = self._project(f"strict-cp-{'-'.join(flags) or 'plain'}")
                (target / "docs/plans/_template.md").unlink()
                self._install(target, "--platform", "claude-code", *flags, path=str(farm))
                self.assertEqual((target / "docs/plans/_template.md").read_bytes(),
                                 (SOURCE_DOCS / "plans/_template.md").read_bytes())
                self.assertEqual((target / "docs/wiki/home.md").read_bytes(), b"our own wiki/home.md\n")


class TestWrongTypeUnderDocs(_CopierMatrix):
    """A file where docs/ needs a folder was deleted (rsync, no --update) or stopped the run half-way."""

    MODES = ((), ("--update",), ("--dry-run",), ("--update", "--dry-run"))

    def _plant(self, target: Path, rel: str) -> None:
        path = target / rel
        if path.is_dir():
            shutil.rmtree(path)
            path.write_text("a file of the project\n", encoding="utf-8")
        else:
            path.unlink()
            path.mkdir()
            (path / "own.md").write_text("a folder of the project\n", encoding="utf-8")

    def test_it_is_refused_before_the_first_write(self) -> None:
        for label, path in self.copiers():
            for rel in ("docs", "docs/plans", "docs/wiki/home.md"):
                target = self.tmp / f"type-{label}-{rel.replace('/', '-')}"
                shutil.copytree(self.fresh, target, symlinks=True)
                self._plant(target, rel)
                (target / "AGENTS.md").write_text("changed: a refused run must not rewrite it\n",
                                                  encoding="utf-8")
                before, paths = _snapshot(target), _paths(target)
                for flags in self.MODES:
                    with self.subTest(copier=label, rel=rel, flags=flags):
                        proc = run_installer(INSTALLER, target, "--platform", "claude-code", *flags, path=path)
                        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                        self.assertIn(f"{target / rel} is a ", proc.stderr)
                        self.assertIn("Nothing was written", proc.stderr)
                        self.assertEqual((_snapshot(target), _paths(target)), (before, paths))

    def test_projections_only_does_not_look_at_docs(self) -> None:
        target = self.tmp / "type-projections-only"
        shutil.copytree(self.fresh, target, symlinks=True)
        self._plant(target, "docs/plans")
        proc = run_installer(INSTALLER, target, "--platform", "claude-code", "--projections-only")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual((target / "docs/plans").read_text(encoding="utf-8"), "a file of the project\n")


class TestOwnInstructionFilesAreSaved(_CopierMatrix):

    def _with(self, name: str, **files: bytes) -> Path:
        """A project without emage.code; `files` maps AGENTS or CLAUDE to the content of the .md file."""
        target = self.tmp / name
        target.mkdir()
        for stem, content in files.items():
            (target / f"{stem}.md").write_bytes(content)
        return target

    def _install(self, target: Path, *args: str) -> subprocess.CompletedProcess[str]:
        proc = run_installer(INSTALLER, target, *args)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return proc

    def test_an_own_file_is_saved_and_named(self) -> None:
        for platform, names in (("codex", ("AGENTS.md",)), ("claude-code", ("AGENTS.md", "CLAUDE.md")),
                                ("all", ("AGENTS.md", "CLAUDE.md"))):
            for flags in ((), ("--update",), ("--projections-only",)):
                with self.subTest(platform=platform, flags=flags):
                    target = self._with(f"own-{platform}-{'-'.join(flags) or 'plain'}", AGENTS=OWN,
                                        CLAUDE=b"@AGENTS.md\n\nOur own notes.\n")
                    before = {name: (target / name).read_bytes() for name in names}
                    proc = self._install(target, "--platform", platform, *flags)
                    self.assertEqual(_copies(target), [name + SUFFIX for name in names])
                    for name in names:
                        self.assertEqual((target / (name + SUFFIX)).read_bytes(), before[name])
                        self.assertNotEqual((target / name).read_bytes(), before[name])
                        self.assertIn(f"note: replacing the existing {target / name} with the generated one; "
                                      f"its content is saved as {target / name}{SUFFIX}", proc.stderr)

    def test_a_file_that_the_platform_does_not_write_stays(self) -> None:
        target = self._with("own-other", CLAUDE=OWN)
        self._install(target, "--platform", "codex")
        self.assertEqual((target / "CLAUDE.md").read_bytes(), OWN)
        self.assertEqual(_copies(target), [])

    def test_an_earlier_copy_is_never_overwritten(self) -> None:
        target = self._with("own-twice", AGENTS=OWN)
        self._install(target, "--platform", "cline")
        (target / "AGENTS.md").write_bytes(b"# Our second rules\n")
        self._install(target, "--platform", "cline", "--update")
        expected = {f"AGENTS.md{SUFFIX}": OWN, f"AGENTS.md{SUFFIX}.2": b"# Our second rules\n"}
        self.assertEqual({rel: (target / rel).read_bytes() for rel in _copies(target)}, expected)
        # The same content again: the copy that is there is enough.
        (target / "AGENTS.md").write_bytes(OWN)
        proc = self._install(target, "--platform", "cline")
        self.assertIn(f"its content is saved as {target / 'AGENTS.md'}{SUFFIX}", proc.stderr)
        self.assertEqual({rel: (target / rel).read_bytes() for rel in _copies(target)}, expected)

    def test_a_link_at_the_name_of_the_copy_is_not_followed(self) -> None:
        for kind in ("to-a-file", "dangling"):
            with self.subTest(kind=kind):
                outside = self.tmp / f"link-{kind}-outside.md"
                target = self._with(f"link-{kind}", AGENTS=OWN)
                if kind == "to-a-file":
                    outside.write_bytes(OWN)  # equal content must not count as a copy either
                (target / f"AGENTS.md{SUFFIX}").symlink_to(outside)
                self._install(target, "--platform", "cline")
                self.assertEqual((target / f"AGENTS.md{SUFFIX}.2").read_bytes(), OWN)
                self.assertTrue((target / f"AGENTS.md{SUFFIX}").is_symlink())
                self.assertEqual(outside.exists(), kind == "to-a-file")

    def test_the_copy_has_no_more_permissions_than_the_file(self) -> None:
        for mode, wanted in ((0o600, 0o600), (0o640, 0o640), (0o666, 0o644)):
            with self.subTest(mode=oct(mode)):
                target = self._with(f"mode-{mode:o}", AGENTS=OWN)
                os.chmod(target / "AGENTS.md", mode)
                os.utime(target / "AGENTS.md", ns=(10**18, 10**18))
                self._install(target, "--platform", "cline")
                info = (target / f"AGENTS.md{SUFFIX}").stat()
                self.assertEqual((info.st_mode & 0o777, info.st_mtime_ns), (wanted, 10**18))

    def test_a_dry_run_names_the_copy_and_writes_nothing(self) -> None:
        target = self._with("dry", AGENTS=OWN, CLAUDE=OWN)
        before, paths = _snapshot(target), _paths(target)
        proc = self._install(target, "--platform", "claude-code", "--dry-run")
        for name in ("AGENTS.md", "CLAUDE.md"):
            self.assertIn(f"{target / name}{SUFFIX}", proc.stderr)
        self.assertEqual((_snapshot(target), _paths(target)), (before, paths))

    def test_odd_content(self) -> None:
        odd = b"\xff\xfe\x00 not text \r\n\x00"
        target = self._with("odd", AGENTS=odd, CLAUDE=b"")
        self._install(target, "--platform", "claude-code")
        self.assertEqual(_copies(target), [f"AGENTS.md{SUFFIX}", f"CLAUDE.md{SUFFIX}"])
        self.assertEqual((target / f"AGENTS.md{SUFFIX}").read_bytes(), odd)


class TestOurInstructionFiles(_CopierMatrix):
    """With the record of an earlier run the installer knows its own file (ADR-020 D5)."""

    def _again(self, name: str, *flags: str, line: str, newline: str) -> tuple[Path, str, dict[str, bytes]]:
        target = self.tmp / f"ours-{name}-{'-'.join(flags) or 'plain'}-{len(newline)}"
        shutil.copytree(self.fresh, target, symlinks=True)
        for stem in ("AGENTS.md", "CLAUDE.md"):
            text = (target / stem).read_text(encoding="utf-8") + line
            (target / stem).write_bytes(text.replace("\n", newline).encode())
        before = {stem: (target / stem).read_bytes() for stem in ("AGENTS.md", "CLAUDE.md")}
        proc = run_installer(INSTALLER, target, "--platform", "claude-code", *flags)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        return target, proc.stderr, before

    def test_an_unchanged_one_gives_no_copy_and_a_changed_one_is_saved(self) -> None:
        """Windows line endings are no change; an own line is."""
        for flags in ((), ("--update",), ("--projections-only",)):
            for newline in ("\n", "\r\n"):
                with self.subTest(flags=flags, newline=repr(newline)):
                    target, err, _ = self._again("same", *flags, line="", newline=newline)
                    self.assertEqual(_copies(target), [])
                    self.assertNotIn(SUFFIX, err)
                    target, err, before = self._again("line", *flags, line="\nOur own line.\n", newline=newline)
                    self.assertEqual({rel: (target / rel).read_bytes() for rel in _copies(target)},
                                     {name + SUFFIX: data for name, data in before.items()})
                    for name in before:
                        self.assertIn(f"its content is saved as {target / name}{SUFFIX}", err)

    def test_the_help_says_what_stays(self) -> None:
        proc = subprocess.run(["bash", str(INSTALLER), "--help"], capture_output=True, text=True, check=True)
        text = " ".join(proc.stdout.split())
        self.assertIn("Without --update, a file that exists in docs/ stays as it is, the task ledgers included", text)
        self.assertIn("AGENTS.md.before-emage-code", text)
        self.assertNotIn("names exactly", text)


class TestTargetWithAColon(unittest.TestCase):
    """SEC-T1026-03: rsync takes a relative `a:b` for the folder b on the computer a and calls ssh."""

    def _run(self, cwd: Path, target: str, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["bash", str(INSTALLER), "--target", target, "--platform", "cline", *args], cwd=cwd,
                              capture_output=True, text=True, timeout=300, check=False,
                              env={**os.environ, "RSYNC_RSH": "false"})

    def test_it_is_refused_before_the_first_write(self) -> None:
        with tempfile.TemporaryDirectory(prefix="emage-colon-") as tmp:
            cwd = Path(tmp)
            (cwd / "a:b").mkdir()
            (cwd / "a:b/AGENTS.md").write_bytes(OWN)
            for target in ("a:b", "a:b/c", "a::b", ":b"):
                for flags in ((), ("--update",), ("--projections-only",), ("--dry-run",)):
                    with self.subTest(target=target, flags=flags):
                        proc = self._run(cwd, target, *flags)
                        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                        self.assertIn(f"write ./{target}. Nothing was written.", proc.stderr)
                        self.assertEqual(sorted(_paths(cwd)), ["a:b", "a:b/AGENTS.md"])

    def test_a_windows_drive_is_told_the_form_of_git_bash(self) -> None:
        """TL-T1034-03: `./C:/x` is no help there."""
        with tempfile.TemporaryDirectory(prefix="emage-drive-") as tmp:
            for target in ("C:/x", "c:\\x"):
                with self.subTest(target=target):
                    proc = self._run(Path(tmp), target)
                    self.assertEqual((proc.returncode, _paths(Path(tmp))), (1, set()), proc.stdout + proc.stderr)
                    self.assertIn("is written /c/folder in Git Bash, not C:/folder. Nothing was written.", proc.stderr)
                    self.assertNotIn("./", proc.stderr)

    def test_the_named_form_and_absolute_paths_work(self) -> None:
        with tempfile.TemporaryDirectory(prefix="emage-colon-") as tmp:
            cwd = Path(tmp)
            for name, target in (("a:b", "./a:b"), ("c:d", f"{cwd}/c:d"), ("x/e:f", "x/e:f")):
                with self.subTest(target=target):
                    proc = self._run(cwd, target)
                    self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                    self.assertTrue((cwd / name / ".cline/mcp.json").is_file())
