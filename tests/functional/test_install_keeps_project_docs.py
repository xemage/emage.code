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
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests._helpers.repo import implementation_root, repo_root
from tests.functional.test_install_projections_only import _snapshot, run_installer
from tests.functional.test_install_script import _bash_functions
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
AGENTS_MARK = "# emage.code v3 — Workspace Conventions"
CLAUDE_MARKS = ("@AGENTS.md", "This project follows the emage.code multi-agent protocol")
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
                (target / "AGENTS.md").write_text(f"{AGENTS_MARK}\nchanged: a refused run must not rewrite it\n",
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
                    self.assertNotIn("its previous content is not kept", proc.stderr)

    def _path_with_hook(self, name: str, hook: str) -> str:
        """A PATH whose cp and python3 run the shell line `hook` ($a is the argument) before the program
        itself, when an argument is a name of a copy."""
        farm = self.tmp / f"hook-{name}"
        farm.mkdir()
        for tool in ("cp", "python3"):
            (farm / tool).write_text(f'#!/bin/sh\nfor a in "$@"; do case "$a" in *{SUFFIX}*) {hook} ;; esac; done\n'
                                     f'exec {shutil.which(tool)} "$@"\n', encoding="utf-8")
            (farm / tool).chmod(0o755)
        return f"{farm}{os.pathsep}{os.environ['PATH']}"

    def test_a_copy_that_fails_is_not_announced(self) -> None:
        """TL-T1026-05: the note came first, so it named a copy that did not exist."""
        target = self._with("copy-fails", AGENTS=OWN)
        path = self._path_with_hook("fails", 'echo "no space left" >&2; exit 1')
        proc = run_installer(INSTALLER, target, "--platform", "cline", path=path)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertNotIn("is saved as", proc.stderr)
        self.assertIn(f"error: could not save {target / 'AGENTS.md'} as {target / 'AGENTS.md'}{SUFFIX}", proc.stderr)
        self.assertEqual(_paths(target), {"AGENTS.md"})
        self.assertEqual((target / "AGENTS.md").read_bytes(), OWN)

    def test_a_name_taken_after_the_check_is_not_written_through(self) -> None:
        """SEC-T1026-02: a link (or a file) that appears between the check and the write."""
        for kind in ("link", "dangling", "file"):
            with self.subTest(kind=kind):
                outside = self.tmp / f"late-{kind}-outside.md"
                if kind == "link":
                    outside.write_bytes(b"not ours\n")
                plant = f'[ -e "$a" ] || [ -L "$a" ] || ln -s "{outside}" "$a"'
                if kind == "file":
                    plant = '[ -e "$a" ] || echo "not ours" >"$a"'
                target = self._with(f"late-{kind}", AGENTS=OWN)
                # Only the first name is taken: the copy then goes to the second.
                hook = f'case "$a" in *.2) ;; *) {plant} ;; esac'
                proc = run_installer(INSTALLER, target, "--platform", "cline",
                                     path=self._path_with_hook(f"late-{kind}", hook))
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                self.assertEqual((target / f"AGENTS.md{SUFFIX}.2").read_bytes(), OWN)
                self.assertIn(f"is saved as {target / 'AGENTS.md'}{SUFFIX}.2", proc.stderr)
                self.assertEqual(outside.exists(), kind == "link")
                first = outside if kind == "link" else target / f"AGENTS.md{SUFFIX}"
                if kind != "dangling":
                    self.assertEqual(first.read_bytes(), b"not ours\n")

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

    def test_a_group_that_cannot_be_kept_gets_no_access(self) -> None:
        """The copy would be open to another group than the file is. A folder with the set-group-ID bit gives
        new files its own group; `chown` to the old one is refused here, as it is for a group one is not in."""
        groups = [g for g in os.getgroups() if g != os.getegid()]
        if not groups:
            self.skipTest("this user is in one group only")
        script = _bash_functions("copy_to_new_name") + '\ncopy_to_new_name "$1" "$2"\n'
        refused = script.replace("import sys\n", "import sys\n\n\ndef _refuse(*_):\n    raise OSError('no')\n\n\n"
                                 "os.fchown = _refuse\n", 1)
        self.assertNotEqual(refused, script)
        target = self._with("group", AGENTS=OWN)
        os.chmod(target / "AGENTS.md", 0o644)
        os.chown(target, -1, groups[0])
        os.chmod(target, 0o2755)
        for name, text, wanted in (("kept", script, (0o644, os.getegid())), ("refused", refused, (0o600, groups[0]))):
            with self.subTest(name):
                subprocess.run(["bash", "-c", text, "copy", target / "AGENTS.md", target / name], check=True)
                info = (target / name).stat()
                self.assertEqual((info.st_mode & 0o777, info.st_gid), wanted)

    def test_an_access_list_does_not_open_the_copy(self) -> None:
        """With an access list the group bits of a file are its mask, not what its group may do. Here the group
        may do nothing, but the mode is 0640."""
        target = self._with("acl", AGENTS=OWN)
        os.chmod(target / "AGENTS.md", 0o600)
        entries = ((0x01, 6, 2**32 - 1), (0x02, 4, 12345), (0x04, 0, 2**32 - 1), (0x10, 4, 2**32 - 1),
                   (0x20, 0, 2**32 - 1))  # owner rw, user 12345 r, group none, mask r, others none
        acl = struct.pack("<I", 2) + b"".join(struct.pack("<HHI", *entry) for entry in entries)
        try:
            os.setxattr(target / "AGENTS.md", "system.posix_acl_access", acl)
        except (AttributeError, OSError) as exc:
            self.skipTest(f"no access lists here: {exc}")
        self.assertEqual((target / "AGENTS.md").stat().st_mode & 0o777, 0o640)
        self._install(target, "--platform", "cline")
        self.assertEqual((target / f"AGENTS.md{SUFFIX}").stat().st_mode & 0o777, 0o600)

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
        self.assertEqual(_copies(target), [f"AGENTS.md{SUFFIX}"], "an empty file needs no copy")
        self.assertEqual((target / f"AGENTS.md{SUFFIX}").read_bytes(), odd)


class TestFilesOfEmageCodeGiveNoCopy(_CopierMatrix):

    def test_the_marks_are_the_first_lines_that_we_ship(self) -> None:
        """If a heading changes, the installer would save its own old file at every update."""
        installer = INSTALLER.read_text(encoding="utf-8")
        for mark in (AGENTS_MARK, *CLAUDE_MARKS):
            self.assertIn(mark, installer)
        for root in (implementation_root(), self.fresh):
            self.assertEqual((root / "AGENTS.md").read_text(encoding="utf-8").splitlines()[0], AGENTS_MARK)
            claude = (root / "CLAUDE.md").read_text(encoding="utf-8")
            self.assertEqual(claude.splitlines()[0], CLAUDE_MARKS[0])
            self.assertIn(CLAUDE_MARKS[1], claude)

    def test_no_copy_in_any_mode(self) -> None:
        """Own lines in our files are lost, as the Migration Guide says; only the note for CLAUDE.md names it.
        Windows line endings do not make our file look like one of the project."""
        for flags in ((), ("--update",), ("--projections-only",)):
            for newline in ("\n", "\r\n"):
                with self.subTest(flags=flags, newline=repr(newline)):
                    target = self.tmp / f"ours-{'-'.join(flags) or 'plain'}-{len(newline)}"
                    shutil.copytree(self.fresh, target, symlinks=True)
                    for name in ("AGENTS.md", "CLAUDE.md"):
                        text = (target / name).read_text(encoding="utf-8") + "\nOur own line.\n"
                        (target / name).write_bytes(text.replace("\n", newline).encode())
                    proc = run_installer(INSTALLER, target, "--platform", "claude-code", *flags)
                    self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                    self.assertEqual(_copies(target), [])
                    self.assertIn("CLAUDE.md with the generated one; its previous content is not kept", proc.stderr)
                    self.assertNotIn(SUFFIX, proc.stderr)

    def test_the_help_says_what_stays(self) -> None:
        proc = subprocess.run(["bash", str(INSTALLER), "--help"], capture_output=True, text=True, check=True)
        text = " ".join(proc.stdout.split())
        self.assertIn("without --update, a file that exists in docs/ stays as it is, the task ledgers included", text)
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

    def test_the_named_form_and_absolute_paths_work(self) -> None:
        with tempfile.TemporaryDirectory(prefix="emage-colon-") as tmp:
            cwd = Path(tmp)
            for name, target in (("a:b", "./a:b"), ("c:d", f"{cwd}/c:d"), ("x/e:f", "x/e:f")):
                with self.subTest(target=target):
                    proc = self._run(cwd, target)
                    self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                    self.assertTrue((cwd / name / ".cline/mcp.json").is_file())
