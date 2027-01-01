"""`install.sh` after Pi support was removed (T771, ADR-013 D5, the user's answer Q2
"Error + notice, never delete (Recommended)").

* ``--platform pi`` is rejected right after argument parsing in every mode: exit 1, the
  removal message of ADR-013 D5.1, and nothing written -- not even the target directory.
* A project that still holds an emage.code ``.pi/`` from an earlier release (detected by
  ``.pi/.generated-manifest.json`` declaring ``"platform": "pi"`` or by
  ``.pi/mcp.json.provenance.json``) gets a read-only notice on ``--update`` and
  ``--projections-only``; every byte under ``.pi/`` stays as it was.
* No ``.pi/``, a ``.pi/`` without the markers, or a symlinked ``.pi`` or marker: no notice,
  nothing read through the link, nothing written.
* End to end: a real ``git archive v10.0.0`` install (``--platform all``, which wrote
  ``.pi/``), with a file of the user's own and an edited ``.pi/mcp.json``, is updated with
  this tree's installer under rsync (when present) and the cp fallback.

Gemini CLI support was removed the same way (T778, ADR-014 D4, the user's answer Q1 "Error +
notice, never delete (Recommended)"); its cases mirror the Pi ones above, with these
differences: the markers are ``.gemini/.generated-manifest.json`` declaring
``"platform": "gemini"`` and ``.gemini/settings.json.provenance.json``; ``.gemini/`` is also
Gemini CLI's own folder, so the planted install carries a user ``settings.json`` key and a
``.env`` with a dummy value; and the notice must never open ``.gemini/settings.json`` or
``.gemini/.env`` (checked by source scan and by planting both as FIFOs, which block any open).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import shutil
import signal
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path

from tests._helpers.repo import repo_root
from tests.functional.test_install_cursor_removal import _InstallCase, unavailable
from tests.functional.test_install_script import _bash_functions
from tests.functional.test_install_projections_only import (
    _snapshot,
    path_without_rsync,
    run_installer,
)

INSTALLER = repo_root() / "scripts" / "install.sh"
REMOVED = ("error: platform 'pi' was removed in v11.0.0 (see docs/releases/v11.0.0.md). "
           "Existing .pi/ files in your project are not touched. Nothing was written.")
NOTICE = "holds a Pi install written by an earlier emage.code release"
USER_FILE = "# my own Pi note; the installer must never delete it\n"
PROVENANCE = {"schemaVersion": 1, "generatorOwnedKeys": ["context7", "gitlab"]}


def run_in_own_group(argv, timeout: float, **kwargs) -> subprocess.CompletedProcess:
    """subprocess.run in a new session; on timeout the whole process group is killed (TL-T780-06:
    a child blocked on a FIFO, `head` say, was left behind when only `bash` was killed)."""
    with subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                          start_new_session=True, **kwargs) as proc:
        try:
            out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.communicate()
            raise
    return subprocess.CompletedProcess(argv, proc.returncode, out, err)


def plant_pi_install(target: Path, *, manifest: bool = True, sidecar: bool = True) -> Path:
    """A .pi/ shaped like the one a v10.x install wrote, plus the user's own edits."""
    root = target / ".pi"
    (root / "agents").mkdir(parents=True)
    if manifest:
        (root / ".generated-manifest.json").write_text(json.dumps(
            {"generatedFrom": "knowledge/", "platform": "pi", "files": ["agents/x.md"]},
            indent=2) + "\n", encoding="utf-8")
    if sidecar:
        (root / "mcp.json.provenance.json").write_text(
            json.dumps(PROVENANCE, indent=2) + "\n", encoding="utf-8")
    (root / "agents" / "x.md").write_text("generated\n", encoding="utf-8")
    (root / "own-note.md").write_text(USER_FILE, encoding="utf-8")
    (root / "mcp.json").write_text(json.dumps(
        {"mcpServers": {"my-server": {"url": "https://example.invalid/mcp"},
                        "context7": {"url": "https://stale.example.invalid/mcp"}}},
        indent=2) + "\n", encoding="utf-8")
    return root


class TestPlatformPiIsRefusedEarly(_InstallCase):
    MODES = ((), ("--update",), ("--projections-only",), ("--dry-run",), ("--update", "--dry-run"))

    def test_pi_is_refused_with_the_removal_message_and_nothing_is_written(self) -> None:
        for label, path in self.copiers():
            for flags in self.MODES:
                with self.subTest(copier=label, flags=flags):
                    target = self.tmp / f"never-{label}-{'-'.join(f.strip('-') for f in flags) or 'plain'}"
                    proc = run_installer(INSTALLER, target, "--platform", "pi", *flags, path=path)
                    out = proc.stdout + proc.stderr
                    self.assertEqual(proc.returncode, 1, out)
                    self.assertEqual(proc.stderr.strip().splitlines(), [REMOVED])
                    self.assertFalse(target.exists(), "the target directory was created")
                    self.assertNotIn("Installed emage.code", out)
                    self.assertNotIn("Updated emage.code", out)

    def test_pi_leaves_an_existing_install_and_its_pi_folder_unchanged(self) -> None:
        for label, path in self.copiers():
            for flags in self.MODES:
                with self.subTest(copier=label, flags=flags):
                    target = self._target(f"existing-{label}-{'-'.join(f.strip('-') for f in flags) or 'plain'}")
                    plant_pi_install(target)
                    before = _snapshot(target)
                    proc = run_installer(INSTALLER, target, "--platform", "pi", *flags, path=path)
                    self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                    self.assertIn(REMOVED, proc.stderr)
                    self.assertEqual(_snapshot(target), before)

    def test_the_removed_value_is_matched_in_any_letter_case(self) -> None:
        for value in ("Pi", "PI", "pI"):
            with self.subTest(value=value):
                target = self.tmp / f"case-{value}"
                proc = run_installer(INSTALLER, target, "--platform", value)
                self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                self.assertIn(REMOVED, proc.stderr)
                self.assertFalse(target.exists())

    def test_help_and_the_unknown_platform_list_do_not_name_pi(self) -> None:
        proc = subprocess.run(["bash", str(INSTALLER), "--help"], capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0)
        self.assertIn("github | opencode | claude-code | cline | codex | antigravity | all", proc.stdout)
        self.assertNotRegex(proc.stdout, r"(?i)(\.pi\b|\bpi\b)")
        typo = run_installer(INSTALLER, self.tmp / "typo", "--platform", "pii")
        self.assertEqual(typo.returncode, 1)
        self.assertIn("supported: github, opencode, claude-code, cline, codex, antigravity, all.", typo.stderr)

    def test_all_installs_no_pi_folder(self) -> None:
        self.assertFalse((self.fresh / ".pi").exists())


class TestPreviousPiInstallIsNoticedAndNeverTouched(_InstallCase):
    REFRESH = (("--update",), ("--projections-only",), ("--update", "--dry-run"))

    def _run(self, target: Path, flags, path):
        return run_installer(INSTALLER, target, "--platform", "all", *flags, path=path)

    def test_notice_is_printed_and_every_byte_under_pi_is_unchanged(self) -> None:
        for label, path in self.copiers():
            for flags in self.REFRESH:
                with self.subTest(copier=label, flags=flags):
                    target = self._target(f"notice-{label}-{'-'.join(f.strip('-') for f in flags)}")
                    pi = plant_pi_install(target)
                    before = _snapshot(pi)
                    proc = self._run(target, flags, path)
                    self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                    self.assertIn(NOTICE, proc.stderr)
                    self.assertIn("removed in v11.0.0", proc.stderr)
                    self.assertIn("no longer updated, pruned or checked", proc.stderr)
                    self.assertIn("does not delete it", proc.stderr)
                    self.assertIn("frozen at the version that wrote them", proc.stderr)
                    self.assertIn("docs/releases/v11.0.0.md", proc.stderr)
                    self.assertNotIn(f"{target}/.pi entirely", proc.stderr)
                    self.assertEqual(_snapshot(pi), before, ".pi changed")
                    self.assertEqual((pi / "own-note.md").read_text(encoding="utf-8"), USER_FILE)

    def test_detection_by_either_marker_alone(self) -> None:
        for label, kwargs in (("manifest-only", dict(sidecar=False)), ("sidecar-only", dict(manifest=False))):
            with self.subTest(marker=label):
                target = self._target(f"marker-{label}")
                pi = plant_pi_install(target, **kwargs)
                before = _snapshot(pi)
                proc = self._run(target, ("--update",), None)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                self.assertIn(NOTICE, proc.stderr)
                self.assertEqual(_snapshot(pi), before)

    def test_manifest_of_another_platform_does_not_count(self) -> None:
        target = self._target("marker-other-platform")
        pi = plant_pi_install(target, sidecar=False)
        (pi / ".generated-manifest.json").write_text('{"platform": "cline"}\n', encoding="utf-8")
        before = _snapshot(pi)
        proc = self._run(target, ("--update",), None)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertNotIn(NOTICE, proc.stderr)
        self.assertEqual(_snapshot(pi), before)

    def test_no_pi_folder_means_no_notice(self) -> None:
        for flags in self.REFRESH:
            with self.subTest(flags=flags):
                target = self._target(f"clean-{'-'.join(f.strip('-') for f in flags)}")
                proc = self._run(target, flags, None)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                self.assertNotIn(NOTICE, proc.stderr)
                self.assertFalse((target / ".pi").exists())

    def test_a_users_own_pi_folder_without_markers_is_left_alone_silently(self) -> None:
        target = self._target("own-pi")
        own = target / ".pi"
        own.mkdir()
        (own / "settings.json").write_text('{"mine": true}\n', encoding="utf-8")
        (own / "mcp.json").write_text('{"mcpServers": {}}\n', encoding="utf-8")
        before = _snapshot(own)
        for flags in self.REFRESH:
            proc = self._run(target, flags, None)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertNotIn(NOTICE, proc.stderr)
        self.assertEqual(_snapshot(own), before)

    def test_a_plain_install_does_not_print_the_notice_and_does_not_touch_pi(self) -> None:
        target = self._target("plain-with-pi")
        pi = plant_pi_install(target)
        before = _snapshot(pi)
        proc = self._run(target, (), None)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertNotIn(NOTICE, proc.stderr)
        self.assertEqual(_snapshot(pi), before)

    def test_a_symlinked_pi_is_neither_read_nor_written_through(self) -> None:
        for label, path in self.copiers():
            for flags in self.REFRESH:
                with self.subTest(copier=label, flags=flags):
                    suffix = f"{label}-{'-'.join(f.strip('-') for f in flags)}"
                    target = self._target(f"link-{suffix}")
                    outside = self.tmp / f"outside-{suffix}"
                    plant_pi_install(outside)
                    (target / ".pi").symlink_to(outside / ".pi", target_is_directory=True)
                    before = _snapshot(outside)
                    proc = self._run(target, flags, path)
                    self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                    self.assertNotIn(NOTICE, proc.stderr)
                    self.assertTrue((target / ".pi").is_symlink())
                    self.assertEqual(_snapshot(outside), before)

    def test_a_symlinked_marker_is_not_followed(self) -> None:
        for name, content in ((".generated-manifest.json", '{"platform": "pi"}\n'),
                              ("mcp.json.provenance.json", json.dumps(PROVENANCE) + "\n")):
            with self.subTest(marker=name):
                target = self._target(f"link-marker-{name.strip('.')}")
                pi = target / ".pi"
                pi.mkdir()
                elsewhere = self.tmp / f"elsewhere-{name.strip('.')}"
                elsewhere.write_text(content, encoding="utf-8")
                (pi / name).symlink_to(elsewhere)
                proc = self._run(target, ("--update",), None)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                self.assertNotIn(NOTICE, proc.stderr)

    def test_installer_source_has_no_delete_or_write_path_for_pi(self) -> None:
        """The only mentions of .pi in the installer are the read-only detection and the
        messages: no write or delete command (WRITE_OR_DELETE) and no redirection names it."""
        text = INSTALLER.read_text(encoding="utf-8")
        self.assertIn('"$TARGET/.pi"', text)
        self.assertEqual(_folder_line_violations(text, ".pi"), [])

    def test_an_injected_pi_write_outside_the_notice_is_flagged(self) -> None:
        """SEC-T950-02 mutation case: the scan uses the shared WRITE_OR_DELETE, as the one for .gemini."""
        injected = ('unlink "$TARGET/.pi/mcp.json"', 'find "$TARGET/.pi" -delete', 'rmdir "$TARGET/.pi"',
                    'truncate -s 0 "$TARGET/.pi/x"', 'shred -u "$TARGET/.pi/x"', 'dd if=/dev/null of="$TARGET/.pi/x"',
                    'chown nobody "$TARGET/.pi/x"', 'install -m 600 /dev/null "$TARGET/.pi/x"',
                    'cat x > "$TARGET/.pi/x"', 'x="#"; rm -rf "$TARGET/.pi"')
        lines = INSTALLER.read_text(encoding="utf-8").splitlines()
        for command in injected:
            with self.subTest(command=command):
                mutated = "\n".join([*lines, command])
                self.assertEqual([n for n, _ in _folder_line_violations(mutated, ".pi")], [len(lines) + 1])


class TestUpgradeFromARealV10Install(unittest.TestCase):
    """ADR-013 D5.5 (b) and (e): a real pre-removal install, updated by this tree's installer.

    Needs the tag v10.0.0 (``git fetch --depth=1 origin tag v10.0.0``; the ``unit-tests`` CI job
    does it). Without the tag the class skips locally and FAILS when CI is set. The rsync variant
    runs only where rsync is on PATH; the cp-fallback variant always runs.
    """

    @classmethod
    def setUpClass(cls) -> None:
        git = shutil.which("git")
        if not git or not shutil.which("bash"):
            unavailable("git or bash not available on PATH")
        probe = subprocess.run([git, "-C", str(repo_root()), "rev-parse", "--verify", "-q",
                                "refs/tags/v10.0.0^{commit}"], capture_output=True, text=True, check=False)
        if probe.returncode != 0:
            unavailable("tag v10.0.0 is not available (run: git fetch --depth=1 origin tag v10.0.0)")
        cls._tmp = tempfile.TemporaryDirectory(prefix="emage-v10-upgrade-")
        cls.tmp = Path(cls._tmp.name)
        cls.v10 = cls.tmp / "v10-source"
        cls.v10.mkdir()
        archive = subprocess.run([git, "-C", str(repo_root()), "archive", "--format=tar", "v10.0.0"],
                                 capture_output=True, check=True).stdout
        archive_path = cls.tmp / "v10.tar"
        archive_path.write_bytes(archive)
        with tarfile.open(archive_path) as tar:
            tar.extractall(cls.v10, filter="data")
        cls.no_rsync = path_without_rsync(cls.tmp)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def _v10_install(self, name: str, path: str | None) -> Path:
        target = self.tmp / name
        proc = run_installer(self.v10 / "scripts" / "install.sh", target, "--platform", "all", path=path)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        manifest = json.loads((target / ".pi" / ".generated-manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["platform"], "pi", "v10.0.0 wrote no .pi")
        (target / ".pi" / "own-note.md").write_text(USER_FILE, encoding="utf-8")
        mcp = target / ".pi" / "mcp.json"
        data = json.loads(mcp.read_text(encoding="utf-8"))
        data["mcpServers"]["my-server"] = {"url": "https://example.invalid/mcp"}
        mcp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        return target

    def _variants(self):
        if shutil.which("rsync"):
            yield "rsync", None
        yield "cp", self.no_rsync

    def test_update_and_projections_only_notice_and_never_touch_pi(self) -> None:
        for label, path in self._variants():
            for flags in (("--update",), ("--projections-only",)):
                with self.subTest(copier=label, flags=flags):
                    target = self._v10_install(f"t-{label}-{flags[0].strip('-')}", path)
                    before = _snapshot(target / ".pi")
                    proc = run_installer(INSTALLER, target, "--platform", "all", *flags, path=path)
                    self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                    self.assertIn(NOTICE, proc.stderr)
                    self.assertEqual(_snapshot(target / ".pi"), before,
                                     "this installer changed a file under .pi/")
                    self.assertEqual((target / ".pi" / "own-note.md").read_text(encoding="utf-8"), USER_FILE)
                    for tree in (".github", ".opencode", ".claude", ".cline"):
                        self.assertTrue((target / tree).is_dir(), tree)

    def test_platform_pi_fails_early_and_writes_nothing(self) -> None:
        for label, path in self._variants():
            with self.subTest(copier=label):
                target = self._v10_install(f"p-{label}", path)
                before = _snapshot(target)
                for flags in ((), ("--update",), ("--projections-only",), ("--dry-run",)):
                    proc = run_installer(INSTALLER, target, "--platform", "pi", *flags, path=path)
                    self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                    self.assertIn(REMOVED, proc.stderr)
                self.assertEqual(_snapshot(target), before, "--platform pi wrote something")

    def _v10_gemini_install(self, name: str, path: str | None) -> Path:
        """ADR-014 D4.5: the v10.0.0 install wrote .gemini/; add the user's own Gemini CLI files."""
        target = self._v10_install(name, path)
        gemini = target / ".gemini"
        manifest = json.loads((gemini / ".generated-manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["platform"], "gemini", "v10.0.0 wrote no .gemini")
        self.assertTrue((gemini / "settings.json.provenance.json").is_file())
        (gemini / "own-note.md").write_text(GEMINI_USER_FILE, encoding="utf-8")
        (gemini / ".env").write_text(GEMINI_DOTENV, encoding="utf-8")
        settings = gemini / "settings.json"
        data = json.loads(settings.read_text(encoding="utf-8"))
        data["model"] = {"name": "my-own-choice"}
        data["mcpServers"]["my-server"] = {"httpUrl": "https://example.invalid/mcp"}
        settings.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        return target

    def test_update_and_projections_only_notice_and_never_touch_gemini(self) -> None:
        for label, path in self._variants():
            for flags in (("--update",), ("--projections-only",)):
                with self.subTest(copier=label, flags=flags):
                    target = self._v10_gemini_install(f"g-{label}-{flags[0].strip('-')}", path)
                    before = _snapshot(target / ".gemini")
                    proc = run_installer(INSTALLER, target, "--platform", "all", *flags, path=path)
                    self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                    self.assertIn(GEMINI_NOTICE, proc.stderr)
                    self.assertEqual(_snapshot(target / ".gemini"), before,
                                     "this installer changed a file under .gemini/")
                    self.assertEqual((target / ".gemini" / ".env").read_text(encoding="utf-8"), GEMINI_DOTENV)
                    for tree in (".github", ".opencode", ".claude", ".cline"):
                        self.assertTrue((target / tree).is_dir(), tree)

    def test_platform_gemini_fails_early_and_writes_nothing(self) -> None:
        for label, path in self._variants():
            with self.subTest(copier=label):
                target = self._v10_gemini_install(f"gp-{label}", path)
                before = _snapshot(target)
                for flags in ((), ("--update",), ("--projections-only",), ("--dry-run",)):
                    proc = run_installer(INSTALLER, target, "--platform", "gemini", *flags, path=path)
                    self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                    self.assertIn(GEMINI_REMOVED, proc.stderr)
                self.assertEqual(_snapshot(target), before, "--platform gemini wrote something")


GEMINI_REMOVED = ("error: platform 'gemini' was removed in v11.0.0 (see docs/releases/v11.0.0.md). "
                  "Existing .gemini/ files in your project are not touched. Nothing was written.")
GEMINI_NOTICE = "holds a Gemini CLI install written by an earlier emage.code release"
GEMINI_USER_FILE = "# my own Gemini CLI note; the installer must never delete it\n"
GEMINI_DOTENV = "DUMMY_SETTING=not-a-secret\n"  # a dummy value; never a real key


def plant_gemini_install(target: Path, *, manifest: bool = True, sidecar: bool = True) -> Path:
    """A .gemini/ shaped like the one a v10.x install wrote, plus the user's own Gemini CLI files."""
    root = target / ".gemini"
    (root / "agents").mkdir(parents=True)
    if manifest:
        (root / ".generated-manifest.json").write_text(json.dumps(
            {"generatedFrom": "knowledge/", "platform": "gemini", "files": ["agents/x.md"]},
            indent=2) + "\n", encoding="utf-8")
    if sidecar:
        (root / "settings.json.provenance.json").write_text(
            json.dumps(PROVENANCE, indent=2) + "\n", encoding="utf-8")
    (root / "agents" / "x.md").write_text("generated\n", encoding="utf-8")
    (root / "own-note.md").write_text(GEMINI_USER_FILE, encoding="utf-8")
    (root / ".env").write_text(GEMINI_DOTENV, encoding="utf-8")
    (root / "settings.json").write_text(json.dumps(
        {"model": {"name": "my-own-choice"},
         "mcpServers": {"my-server": {"httpUrl": "https://example.invalid/mcp"},
                        "context7": {"httpUrl": "https://stale.example.invalid/mcp"}}},
        indent=2) + "\n", encoding="utf-8")
    return root


def _flag_label(flags) -> str:
    return "-".join(f.strip("-") for f in flags) or "plain"


class TestPlatformGeminiIsRefusedEarly(_InstallCase):
    MODES = TestPlatformPiIsRefusedEarly.MODES

    def test_gemini_is_refused_with_the_removal_message_and_nothing_is_written(self) -> None:
        for label, path in self.copiers():
            for flags in self.MODES:
                with self.subTest(copier=label, flags=flags):
                    target = self.tmp / f"gemini-never-{label}-{_flag_label(flags)}"
                    proc = run_installer(INSTALLER, target, "--platform", "gemini", *flags, path=path)
                    out = proc.stdout + proc.stderr
                    self.assertEqual(proc.returncode, 1, out)
                    self.assertEqual(proc.stderr.strip().splitlines(), [GEMINI_REMOVED])
                    self.assertFalse(target.exists(), "the target directory was created")
                    self.assertNotIn("Installed emage.code", out)
                    self.assertNotIn("Updated emage.code", out)

    def test_gemini_leaves_an_existing_install_and_its_gemini_folder_unchanged(self) -> None:
        for label, path in self.copiers():
            for flags in self.MODES:
                with self.subTest(copier=label, flags=flags):
                    target = self._target(f"gemini-existing-{label}-{_flag_label(flags)}")
                    plant_gemini_install(target)
                    before = _snapshot(target)
                    proc = run_installer(INSTALLER, target, "--platform", "gemini", *flags, path=path)
                    self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                    self.assertIn(GEMINI_REMOVED, proc.stderr)
                    self.assertEqual(_snapshot(target), before)

    def test_the_removed_value_is_matched_in_any_letter_case(self) -> None:
        for value in ("Gemini", "GEMINI", "gEmInI"):
            with self.subTest(value=value):
                target = self.tmp / f"gemini-case-{value}"
                proc = run_installer(INSTALLER, target, "--platform", value)
                self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                self.assertIn(GEMINI_REMOVED, proc.stderr)
                self.assertFalse(target.exists())

    def test_help_and_the_unknown_platform_list_do_not_name_gemini(self) -> None:
        proc = subprocess.run(["bash", str(INSTALLER), "--help"], capture_output=True, text=True, check=False)
        self.assertEqual(proc.returncode, 0)
        self.assertNotRegex(proc.stdout, r"(?i)gemini")
        typo = run_installer(INSTALLER, self.tmp / "gemini-typo", "--platform", "gemin")
        self.assertEqual(typo.returncode, 1)
        self.assertIn("supported: github, opencode, claude-code, cline, codex, antigravity, all.", typo.stderr)

    def test_all_installs_no_gemini_folder(self) -> None:
        self.assertFalse((self.fresh / ".gemini").exists())


class TestPreviousGeminiInstallIsNoticedAndNeverTouched(_InstallCase):
    REFRESH = TestPreviousPiInstallIsNoticedAndNeverTouched.REFRESH

    def _run(self, target: Path, flags, path):
        return run_installer(INSTALLER, target, "--platform", "all", *flags, path=path)

    def test_notice_is_printed_and_every_byte_under_gemini_is_unchanged(self) -> None:
        for label, path in self.copiers():
            for flags in self.REFRESH:
                with self.subTest(copier=label, flags=flags):
                    target = self._target(f"gemini-notice-{label}-{_flag_label(flags)}")
                    gemini = plant_gemini_install(target)
                    before = _snapshot(gemini)
                    proc = self._run(target, flags, path)
                    self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                    for needle in (GEMINI_NOTICE, "removed in v11.0.0", "no longer updated, pruned or checked",
                                   "does not delete it", "frozen at the version that wrote them",
                                   "post-edit hook", "may also hold your own Gemini CLI settings",
                                   "not by deleting the file or the folder", "docs/releases/v11.0.0.md"):
                        self.assertIn(needle, proc.stderr)
                    self.assertNotIn(f"{target}/.gemini entirely", proc.stderr)
                    self.assertNotIn("DUMMY_SETTING", proc.stdout + proc.stderr)
                    self.assertEqual(_snapshot(gemini), before, ".gemini changed")
                    self.assertEqual((gemini / ".env").read_text(encoding="utf-8"), GEMINI_DOTENV)

    def test_detection_by_either_marker_alone(self) -> None:
        for label, kwargs in (("manifest-only", dict(sidecar=False)), ("sidecar-only", dict(manifest=False))):
            with self.subTest(marker=label):
                target = self._target(f"gemini-marker-{label}")
                gemini = plant_gemini_install(target, **kwargs)
                before = _snapshot(gemini)
                proc = self._run(target, ("--update",), None)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                self.assertIn(GEMINI_NOTICE, proc.stderr)
                self.assertEqual(_snapshot(gemini), before)

    def test_manifest_of_another_platform_does_not_count(self) -> None:
        target = self._target("gemini-marker-other-platform")
        gemini = plant_gemini_install(target, sidecar=False)
        (gemini / ".generated-manifest.json").write_text('{"platform": "cline"}\n', encoding="utf-8")
        before = _snapshot(gemini)
        proc = self._run(target, ("--update",), None)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertNotIn(GEMINI_NOTICE, proc.stderr)
        self.assertEqual(_snapshot(gemini), before)

    def test_no_gemini_folder_means_no_notice(self) -> None:
        for flags in self.REFRESH:
            with self.subTest(flags=flags):
                target = self._target(f"gemini-clean-{_flag_label(flags)}")
                proc = self._run(target, flags, None)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                self.assertNotIn(GEMINI_NOTICE, proc.stderr)
                self.assertFalse((target / ".gemini").exists())

    def test_a_users_own_gemini_folder_without_markers_is_left_alone_silently(self) -> None:
        target = self._target("own-gemini")
        own = plant_gemini_install(target, manifest=False, sidecar=False)
        before = _snapshot(own)
        for flags in self.REFRESH:
            proc = self._run(target, flags, None)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertNotIn(GEMINI_NOTICE, proc.stderr)
        self.assertEqual(_snapshot(own), before)

    def test_a_plain_install_does_not_print_the_notice_and_does_not_touch_gemini(self) -> None:
        target = self._target("plain-with-gemini")
        gemini = plant_gemini_install(target)
        before = _snapshot(gemini)
        proc = self._run(target, (), None)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertNotIn(GEMINI_NOTICE, proc.stderr)
        self.assertEqual(_snapshot(gemini), before)

    def test_a_symlinked_gemini_is_neither_read_nor_written_through(self) -> None:
        for label, path in self.copiers():
            for flags in self.REFRESH:
                with self.subTest(copier=label, flags=flags):
                    suffix = f"{label}-{_flag_label(flags)}"
                    target = self._target(f"gemini-link-{suffix}")
                    outside = self.tmp / f"gemini-outside-{suffix}"
                    plant_gemini_install(outside)
                    (target / ".gemini").symlink_to(outside / ".gemini", target_is_directory=True)
                    before = _snapshot(outside)
                    proc = self._run(target, flags, path)
                    self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                    self.assertNotIn(GEMINI_NOTICE, proc.stderr)
                    self.assertTrue((target / ".gemini").is_symlink())
                    self.assertEqual(_snapshot(outside), before)

    def test_a_symlinked_marker_is_not_followed(self) -> None:
        for name, content in ((".generated-manifest.json", '{"platform": "gemini"}\n'),
                              ("settings.json.provenance.json", json.dumps(PROVENANCE) + "\n")):
            with self.subTest(marker=name):
                target = self._target(f"gemini-link-marker-{name.strip('.')}")
                gemini = target / ".gemini"
                gemini.mkdir()
                elsewhere = self.tmp / f"gemini-elsewhere-{name.strip('.')}"
                elsewhere.write_text(content, encoding="utf-8")
                (gemini / name).symlink_to(elsewhere)
                proc = self._run(target, ("--update",), None)
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                self.assertNotIn(GEMINI_NOTICE, proc.stderr)

    def test_settings_json_and_dotenv_are_never_opened(self) -> None:
        """Both are FIFOs: opening one for reading (or writing) blocks until the timeout, so a run
        that finishes proves the installer never opened them. Both markers are present."""
        for flags in self.REFRESH:
            with self.subTest(flags=flags):
                target = self._target(f"gemini-fifo-{_flag_label(flags)}")
                gemini = plant_gemini_install(target)
                for name in ("settings.json", ".env"):
                    (gemini / name).unlink()
                    os.mkfifo(gemini / name)
                proc = run_in_own_group(["bash", str(INSTALLER), "--target", str(target), "--platform", "all",
                                         *flags], timeout=120, cwd=str(repo_root()))
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
                self.assertIn(GEMINI_NOTICE, proc.stderr)
                for name in ("settings.json", ".env"):
                    self.assertTrue(stat.S_ISFIFO(os.lstat(gemini / name).st_mode), name)


class TestInstallerSourceForGemini(unittest.TestCase):
    TEXT = INSTALLER.read_text(encoding="utf-8")

    def test_installer_source_has_no_delete_or_write_path_for_gemini(self) -> None:
        """The only mentions of .gemini are the read-only detection and the messages."""
        self.assertEqual(_folder_line_violations(self.TEXT, ".gemini"), [])

    def test_an_injected_gemini_write_outside_the_notice_is_flagged(self) -> None:
        """SEC-T941-02 mutation case: the scan uses the shared WRITE_OR_DELETE, so a write or delete
        that names .gemini anywhere in the installer, outside the notice bodies too, is flagged."""
        injected = ('unlink "$TARGET/.gemini/settings.json"', 'find "$TARGET/.gemini" -delete',
                    'shred -u "$TARGET/.gemini/.env"', 'rmdir "$TARGET/.gemini"',
                    'truncate -s 0 "$TARGET/.gemini/settings.json"', 'cat x > "$TARGET/.gemini/x"',
                    # T949 (SEC-T943-05): a `#` in a string or in `${#...}` no longer ends the scanned part
                    'x="#"; rm -rf "$TARGET/.gemini"', 'n=${#a}; unlink "$TARGET/.gemini/x"')
        lines = self.TEXT.splitlines()
        for command in injected:
            with self.subTest(command=command):
                mutated = "\n".join([*lines, command])
                self.assertEqual([n for n, _ in _folder_line_violations(mutated, ".gemini")], [len(lines) + 1])

    def test_the_notice_reads_only_the_two_markers(self) -> None:
        """No `.env` anywhere in the notice or the shared detection; outside the messages they name
        `settings.json` only as the sidecar, and the one read is manifest_declares_platform on the
        generated manifest."""
        for name in ("notice_previous_gemini_install", "previous_install_detected"):
            body = _function_body(self.TEXT, name)
            self.assertNotIn(".env", body)
            code = [l for l in body.splitlines() if not l.lstrip().startswith(("echo ", "#"))]
            self.assertTrue(code)
            for line in code:
                with self.subTest(function=name, line=line.strip()):
                    self.assertNotIn("settings.json", line.replace("settings.json.provenance.json", ""))
                    if re.search(r"\b(grep|cat|head|tail|jq|python3?|read|source|manifest_declares_platform)\b|<",
                                 line):
                        self.assertRegex(line, r'manifest_declares_platform "\$dir/\.generated-manifest\.json"')


NOTICE_FUNCTIONS = ("notice_previous_cursor_install", "notice_previous_pi_install",
                    "notice_previous_gemini_install", "previous_install_detected",
                    "manifest_declares_platform")
# SEC-T938-02: unlink, truncate, dd (of=), shred, install, chown, rmdir and find -delete added.
WRITE_OR_DELETE = (r"\b(rm|rmdir|unlink|mv|cp|rsync|mkdir|tee|touch|truncate|dd|shred|install|chmod|chown|ln"
                   r"|sed|install_tree_into|run)\b|-delete\b")
# SEC-T941-03: the shell lines of the notice bodies are checked against an allowlist of command
# words as well (a denylist cannot name every writer: perl, sort -o, curl, wget, tar, patch, ed,
# awk, node, ...). The only other command allowed is the manifest reader's exact launch line.
SHELL_COMMANDS = frozenset({"local", "return", "fi", "test", "[[", "previous_install_detected",
                            "manifest_declares_platform"})
SHELL_KEYWORDS = ("if", "then", "elif", "else", "!")
READER_LAUNCH = "  python3 -I - \"$1\" \"$2\" <<'PY_MANIFEST'"
READER_END = "PY_MANIFEST"
# SEC-T941-01: an `echo` line is exempt only as a whole plain message to stderr. The message may
# hold `$(printable "$var")` and plain `$var`/`${var}` expansions, nothing else that runs code.
_VAR = r"\$(?:\w+|\{\w+\})"
ECHO_MESSAGE = re.compile(rf'echo "(?:[^"\\`$]|\\.|\$\(printable "{_VAR}"\)|{_VAR})*" >&2')
# SEC-T941-03: Python-level writes and deletes in the manifest reader.
PYTHON_WRITE = (r"\.write\w*\(|\bos\.(remove|rename|replace|rmdir|unlink|truncate)\b|\bshutil\."
                r"|\bO_(WRONLY|RDWR|CREAT|TRUNC|APPEND)\b|(?<![\w.])open\(")


def _folder_line_violations(text: str, folder: str) -> list[tuple[int, str]]:
    """(line number, reason) for each installer line that names `folder` (.pi or .gemini) and carries a
    write or delete command (the shared WRITE_OR_DELETE, SEC-T941-02, SEC-T950-02) or a redirection into it."""
    found, name = [], rf"{re.escape(folder)}\b"
    for number, line in enumerate(text.splitlines(), 1):
        if not re.search(name, line):
            continue
        code = line  # T949 (SEC-T943-05): the full line; a cut at the first `#` hid `x="#"; rm ...` and `${#a}`
        if re.search(WRITE_OR_DELETE, code):
            found.append((number, "write or delete command"))
        elif re.search(rf">\s*\S*{name}", code):
            found.append((number, f"redirection into {folder}"))
    return found


def _function_body(text: str, name: str) -> str:
    match = re.search(rf"^{name}\(\) \{{\n(.*?)^\}}", text, re.S | re.M)
    assert match, f"function {name} not found in install.sh"
    return match.group(1)


def _command_words(line: str) -> list[str]:
    """The command word of each simple command on a shell line: `[[ ... ]]` is one word (it runs
    nothing without a substitution, refused before this), and leading keywords are skipped."""
    line = re.sub(r"\[\[ [^\]]* \]\]", "[[", line.strip()).removesuffix("\\")
    words = []
    for segment in re.split(r";|&&|\|\||\|", line):
        tokens = segment.split()
        while tokens and tokens[0] in SHELL_KEYWORDS:
            tokens = tokens[1:]
        if tokens:
            words.append(tokens[0])
    return words


def _body_violation(line: str) -> str | None:
    """Why a notice body shell line may write or delete, or None. Comment lines are skipped; an
    `echo` line must be exactly a plain message to `>&2` (SEC-T941-01); any other line has no write
    or delete command, no substitution, no `>`, and only allowlisted command words."""
    stripped = line.strip()
    if not stripped or stripped.startswith("#"):
        return None
    if stripped.startswith("echo"):
        return None if ECHO_MESSAGE.fullmatch(stripped) else "echo line is not a plain message to >&2"
    if re.search(WRITE_OR_DELETE, stripped):
        return "write or delete command"
    if re.search(r"\$\(|`|<\(", stripped):
        return "command or process substitution"
    if ">" in stripped:
        return "redirection other than >&2"
    if "&" in stripped.replace("&&", ""):  # T949 (SEC-T943-01): `a & b` runs b in the background
        return "background command (& that is not part of &&)"
    if line == READER_LAUNCH:
        return None
    unknown = [word for word in _command_words(stripped) if word not in SHELL_COMMANDS]
    return f"command not on the allowlist: {unknown[0]}" if unknown else None


def _python_violation(line: str) -> str | None:
    """Why a line of the manifest reader's Python may write or delete, or None."""
    if re.search(WRITE_OR_DELETE, line) or re.search(PYTHON_WRITE, line):
        return "python write or delete"
    return None


def _body_violations(body: str) -> list[tuple[str, str]]:
    """(line, reason) for each violating line of a function body; the lines between the reader's
    launch line and its heredoc end are Python and get the Python check."""
    found, python = [], False
    for line in body.splitlines():
        if python:
            python = line != READER_END
            reason = _python_violation(line) if python else None
        else:
            python = line == READER_LAUNCH
            reason = _body_violation(line)
        if reason:
            found.append((line, reason))
    return found


def _reader_violations(body: str) -> list[str]:
    """SEC-T941-03: the manifest reader's Python is in its read-only form."""
    checks = (("os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW" in body, "not opened O_RDONLY"),
              (not re.search(r"\bO_(WRONLY|RDWR|CREAT|TRUNC|APPEND)\b", body), "write open flag"),
              (body.count("fdopen(") == 1 and 'os.fdopen(fd, "rb")' in body, "not fdopen(fd, \"rb\")"),
              (not re.search(PYTHON_WRITE, body), "python write or delete"),
              (len(re.findall(r"os\.open\(", body)) == 1, "not exactly one os.open"),
              ("stat.S_ISREG(os.fstat(" in body, "no regular-file check"))
    return [reason for ok, reason in checks if not ok]


# T949 (SEC-T943-04, plan-223): exact-text pins, an allowlist in front of the heuristics above. Three
# rounds of source scans each found narrower bypasses (SEC-T943-02 open quotes across lines, -03
# code run at expansion time); a pinned body admits no line that is not already in it. The bodies
# are pinned by sha256 like SCRIPT_SHA256 in test_ci_hash_pins.py (the Cursor notice alone is 1.7 kB
# of messages), and the manifest reader's Python by its exact text, so its review is a plain diff.
# Changing a pinned body fails the test until the pin here is updated, and that update is a change
# for the Security Engineer to review, not a formality. The heuristics stay as a second layer.
NOTICE_BODY_SHA256 = {
    "notice_previous_cursor_install": "24b5cda914ccef51b7ce9c0f18af75e85c6593807d390e842da0964bd209788d",
    "notice_previous_pi_install": "348870a58dd7b7463bbd6c0baad306b315fd91a37241f051fe3c5a633ea180b6",
    "notice_previous_gemini_install": "a55389ef1f0d6eec20de13087f55f9aada0165aa4925d1b3649fd02e42d83921",
    "previous_install_detected": "bda1c8207e6a1a9cb1f2935dbb5110c2d8855a2e3ebb4df2465c928b7864a709",
    "manifest_declares_platform": "9e3e8671c201291f65d057de67a377d69371b00991d645d94e7a32632bebf612",
    # SEC-T950-01: every message calls these two. They are not notices, so only the pin covers them.
    "printable": "32a225fd4e6f211db2b52e4a876f5aa9f98105e07c8ec7472966b1fb91be078d",
    "ascii_printable": "0ae1fc540da1ce87f7b6c005db8a79f913058ee8d6eeffdc0d82f3ae53489336",
}
PINNED_FUNCTIONS = tuple(NOTICE_BODY_SHA256)
EXPECTED_READER = r'''import os
import re
import stat
import sys

path, platform = sys.argv[1:3]
try:
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW | getattr(os, "O_NOCTTY", 0))
except OSError:
    sys.exit(1)
with os.fdopen(fd, "rb") as handle:
    if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
        sys.exit(1)
    data = handle.read(1 << 20)
pattern = rb'"platform"[ \t\v\f\r]*:[ \t\v\f\r]*"' + re.escape(platform.encode()) + rb'"'
sys.exit(0 if re.search(pattern, data) else 1)'''
PIN_ADVICE = ("update the pin in tests/functional/test_install_removed_platform_v11.py and have the change "
              "reviewed by the Security Engineer (SEC-T943-04)")


def _pin_message(what: str) -> str:
    """The mismatch message: it names what differs and never prints the body."""
    return f"{what} differs from its pin: {PIN_ADVICE}"


def _body_pin_problem(name: str, body: str) -> str | None:
    if hashlib.sha256(body.encode("utf-8")).hexdigest() == NOTICE_BODY_SHA256[name]:
        return None
    return _pin_message(f"the body of {name}() in scripts/install.sh")


def _reader_text(body: str) -> str | None:
    """The Python between the reader's one launch line and its one heredoc end, or None."""
    lines = body.splitlines()
    if lines.count(READER_LAUNCH) != 1 or lines.count(READER_END) != 1:
        return None
    start, end = lines.index(READER_LAUNCH), lines.index(READER_END)
    return "\n".join(lines[start + 1:end]) if start < end else None


def _reader_pin_problem(body: str) -> str | None:
    return None if _reader_text(body) == EXPECTED_READER else _pin_message(
        "the manifest reader's Python (PY_MANIFEST heredoc of manifest_declares_platform())")


def _definition_count(text: str, name: str) -> int:
    """Definitions of shell function `name` (`name()`, `name ()`, `function name`); bash runs the last. They
    count anywhere in a line, and a name split by a backslash-newline counts too (SEC-T950-01)."""
    return len(re.findall(rf"(?<![\w-])(?:function\s+{name}\b|{name}\s*\(\s*\))", text.replace("\\\n", "")))


def _closing_line_rest(text: str, name: str) -> str | None:
    """What follows the `}` that ends the pinned body on its line, or None if the frame is not found.
    A redirection there (`} >"$dir/x"`) applies to every call and is outside the body pin."""
    match = re.search(rf"^{name}\(\) \{{\n.*?^\}}([^\n]*)", text, re.S | re.M)
    return match.group(1) if match else None


def _pin_problems(text: str) -> list[str]:
    problems = []
    for name in PINNED_FUNCTIONS:
        if _definition_count(text, name) != 1:
            problems.append(f"{name}() is not defined exactly once in scripts/install.sh: {PIN_ADVICE}")
            continue
        if _closing_line_rest(text, name) != "":
            problems.append(f"{name}() does not end on a line that is exactly `}}`: {PIN_ADVICE}")
            continue
        problems.append(_body_pin_problem(name, _function_body(text, name)))
    problems.append(_reader_pin_problem(_function_body(text, "manifest_declares_platform")))
    return [problem for problem in problems if problem]


# SEC-T950-01: what else decides which code runs when a pinned name is called. Each rule holds for the whole
# installer outside comments; it uses none of these today, apart from the trap lines below.
SHADOWED_COMMANDS = ("echo", "test", "local", "return", "python3", "printf", "builtin", "command")
TRAP_LINES = frozenset({"trap '' HUP INT QUIT TERM", "trap swap_cleanup EXIT", "trap 'exit 129' HUP",
                        "trap 'exit 130' INT", "trap 'exit 131' QUIT", "trap 'exit 143' TERM"})
# The one hint that the installer prints with `&& source` in it; the text is data of a printf.
VENV_HINT = "printf '  python3 -m venv .venv-mcp && source .venv-mcp/bin/activate && pip install -r %q\\n' "
# Also after the pattern of a case, and after assignments, which are part of the command (TL-T1034-01).
_WORD = r"(?:\"[^\"\n]*\"|'[^'\n]*'|[^\s;&|()\"'])"
_CASE_PATTERN = rf"(?:^|\bcase\b[^;\n]*\bin\b|;;|\|)[ \t]*\(?{_WORD}+\)"
_COMMAND_START = (rf"(?:^|[;&|({{`!]|\b(?:if|then|elif|else|while|until|do|builtin|command|time)\b|{_CASE_PATTERN})[ \t]*"
                  rf"(?:\w+\+?={_WORD}*[ \t]+)*")
FORBIDDEN_SHELL = (("alias", r"\balias\b|\bexpand_aliases\b"), ("eval", r"\beval\b"),
                   ("source", rf"{_COMMAND_START}(?:source|\.)[ \t]"),
                   ("trap inheritance", r"\bset\b[^;&|\n]*[ \t]-[A-Za-z]*T|\bfunctrace\b|\bextdebug\b"),
                   ("PATH change", r"(?<!\w)PATH\+?="))


def _code_lines(text: str) -> list[str]:
    """The lines of a script without comment lines, those ending in a backslash joined with the next. A comment
    does not continue, and a line after a backslash is no comment line, whatever it begins with."""
    out, open_line = [], None
    for line in text.splitlines():
        if open_line is None and line.lstrip().startswith("#"):
            continue
        line = (open_line or "") + line
        open_line = line[:-1] if line.endswith("\\") else None
        if open_line is None:
            out.append(line)
    return out if open_line is None else [*out, open_line]


def _runtime_problems(text: str) -> list[str]:
    """Why bash may run something else than the pinned text, without a change to a pinned body."""
    lines, problems = _code_lines(text), []
    code = "\n".join(line.replace(VENV_HINT, "") for line in lines)
    for what, pattern in FORBIDDEN_SHELL:
        if re.search(pattern, code, re.M):
            problems.append(f"{what} in scripts/install.sh: {PIN_ADVICE}")
    if any(re.search(r"\btrap\b", line) and line.strip() not in TRAP_LINES for line in lines):
        problems.append(f"an unknown trap in scripts/install.sh: {PIN_ADVICE}")
    for name in SHADOWED_COMMANDS:
        if _definition_count(text, name):
            problems.append(f"{name} is redefined in scripts/install.sh: {PIN_ADVICE}")
    for name in NOTICE_FUNCTIONS[:3]:
        calls = [line for line in lines if re.search(rf"\b{name}\b", line) and line != f"{name}() {{"]
        if calls != [f"    {name}"]:
            problems.append(f"{name} is not called by exactly one plain line: {PIN_ADVICE}")
    return problems


class TestNoticeBodiesNeverWrite(unittest.TestCase):
    """SEC-T780-03: the name scans above only see lines that spell `.pi`/`.gemini`; a write through
    `$dir` would pass them. Every body line of the three notices and of the shared detection is
    scanned: no write or delete command outside the messages, and no redirection other than the
    messages' `>&2`."""

    TEXT = INSTALLER.read_text(encoding="utf-8")

    def test_no_body_line_writes_deletes_or_redirects(self) -> None:
        for name in NOTICE_FUNCTIONS:
            with self.subTest(function=name):
                self.assertEqual(_body_violations(_function_body(self.TEXT, name)), [])

    def test_only_the_manifest_reader_has_a_heredoc(self) -> None:
        """The Python-check window of _body_violations opens only at the reader's launch line."""
        for name in NOTICE_FUNCTIONS:
            with self.subTest(function=name):
                expected = 1 if name == "manifest_declares_platform" else 0
                heredocs = re.findall(r"<<-?\s*['\"]?[A-Za-z_]", _function_body(self.TEXT, name))
                self.assertEqual(len(heredocs), expected)
                self.assertEqual(_function_body(self.TEXT, name).splitlines().count(READER_LAUNCH), expected)

    def _assert_flagged(self, injected: tuple[str, ...], reason: str) -> None:
        for name in NOTICE_FUNCTIONS[:3]:
            lines = _function_body(self.TEXT, name).splitlines()
            for command in injected:
                with self.subTest(function=name, command=command):
                    mutated = "\n".join([*lines[:2], f"  {command}", *lines[2:]])
                    found = _body_violations(mutated)
                    self.assertEqual([line for line, _ in found], [f"  {command}"])
                    self.assertTrue(found[0][1].startswith(reason), found)

    def test_an_injected_write_or_delete_is_flagged(self) -> None:
        """SEC-T938-02 mutation case: each command injected into a copy of every notice body is
        flagged; the same words inside an `echo` message are not."""
        injected = ('unlink "$dir/x"', 'truncate -s 0 "$dir/x"', 'dd if=/dev/null of="$dir/x"',
                    'shred -u "$dir/x"', 'install -m 600 /dev/null "$dir/x"', 'find "$dir" -delete',
                    'rmdir "$dir"', 'chown nobody "$dir/x"')
        self._assert_flagged(injected, "write or delete command")
        for command in injected:
            message = f'  echo "  run: {command.replace(chr(34), "")}" >&2'
            self.assertIsNone(_body_violation(message), message)

    def test_an_echo_line_that_does_more_than_print_is_flagged(self) -> None:
        """SEC-T941-01 mutation case: only a plain `echo "<message>" >&2` line is exempt."""
        injected = ('echo "note" | tee "$dir/f" >&2', 'echo "note" && rm -rf "$dir"',
                    'echo "$(rm -rf "$dir")" >&2', 'echo "`unlink "$dir/x"`" >&2',
                    'echo "note" >&2; rm -rf "$dir"', 'echo "${dir:-$(touch "$dir/x")}" >&2',
                    'echo "$(printable "$(rm -rf "$dir")")" >&2', 'echo "note" > "$dir/f"')
        self._assert_flagged(injected, "echo line is not a plain message to >&2")

    def test_a_command_off_the_allowlist_is_flagged(self) -> None:
        """SEC-T941-03 mutation case: writers that no denylist entry names are refused."""
        injected = ("perl -pi -e 's/a/b/' \"$dir/x\"", 'sort -o "$dir/x" "$dir/x"',
                    'curl -so "$dir/x" https://example.invalid/', 'wget -qO "$dir/x" https://example.invalid/',
                    'tar -xf /dev/null -C "$dir"', 'patch "$dir/x" /dev/null', 'ed -s "$dir/x"',
                    'awk -i inplace 1 "$dir/x"', 'node -e 1', '"$cmd" "$dir"',
                    'if [[ -d "$dir" ]]; then python3 -c 1; fi')
        self._assert_flagged(injected, "command not on the allowlist")
        self._assert_flagged(('local x="$(id)"', 'local y=`id`', 'test -f <(id)'),
                             "command or process substitution")

    def test_a_background_command_is_flagged(self) -> None:
        """SEC-T943-01 mutation case: a single `&` runs the next command in the background, so any
        `&` on a non-echo line that is not part of `&&` is refused."""
        injected = ("test -d \"$dir\" & perl -pi -e 's/a/b/' \"$dir/x\"", '[[ -d "$dir" ]] & perl -e 1',
                    'return 0 & perl -e 1', 'local x=1 &')
        self._assert_flagged(injected, "background command")
        self.assertIsNone(_body_violation('  if [[ -d "$dir" ]] && test -f "$dir/x"; then return 0; fi'))

    def test_the_manifest_reader_opens_only_its_argument_without_following_or_blocking(self) -> None:
        body = _function_body(self.TEXT, "manifest_declares_platform")
        self.assertEqual(_reader_violations(body), [])

    def test_a_write_form_in_the_manifest_reader_is_flagged(self) -> None:
        """SEC-T941-03 mutation case: each write form put into a copy of the reader is flagged."""
        body = _function_body(self.TEXT, "manifest_declares_platform")
        anchor = "    data = handle.read(1 << 20)\n"
        mutants = {"O_RDWR": body.replace("os.O_RDONLY", "os.O_RDWR"),
                   "O_WRONLY": body.replace("os.O_RDONLY", "os.O_WRONLY"),
                   "O_CREAT": body.replace("os.O_NOFOLLOW", "os.O_NOFOLLOW | os.O_CREAT"),
                   "O_TRUNC": body.replace("os.O_NOFOLLOW", "os.O_NOFOLLOW | os.O_TRUNC"),
                   "O_APPEND": body.replace("os.O_NOFOLLOW", "os.O_NOFOLLOW | os.O_APPEND"),
                   "wb": body.replace('"rb"', '"wb"'), "r+b": body.replace('"rb"', '"r+b"')}
        for call in ('handle.write(b"")', 'handle.writelines([])', "os.remove(path)", "os.rename(path, path)",
                     "os.replace(path, path)", "os.rmdir(path)", "os.unlink(path)", "os.truncate(path, 0)",
                     "shutil.rmtree(path)", 'Path(path).write_text("")', 'open(path, "w")'):
            mutants[call] = body.replace(anchor, f"{anchor}    {call}\n")
        for label, mutant in mutants.items():
            with self.subTest(mutation=label):
                self.assertNotEqual(mutant, body)
                self.assertNotEqual(_reader_violations(mutant), [])
                if label not in ("wb", "r+b"):  # the line scan sees flags and calls, not the mode
                    self.assertNotEqual(_body_violations(mutant), [])


class TestNoticeBodiesArePinned(unittest.TestCase):
    """T949 (SEC-T943-04; SEC-T943-02 and -03 for the pinned bodies): the five bodies and the
    manifest reader are exactly the reviewed text. Mutation cases: the example lines of each T943
    finding, put into a copy of each body, and every one-character change of each body are refused."""

    TEXT = INSTALLER.read_text(encoding="utf-8")
    # SEC-T943-01 to -03: the bypass lines of security-review-t943-batch-ac-round-2-v1.md § 2.
    FINDING_LINES = {
        "SEC-T943-01": ("test -d \"$dir\" & perl -pi -e 's/a/b/' \"$dir/x\"",),
        "SEC-T943-02": ("local m='", "echo \"x' ; perl -pi -e 1 \"$dir/x\" ; echo '\" >&2", "local n='"),
        # The review's middle line has inner `"` that ECHO_MESSAGE already refuses; without them it
        # passes every heuristic, and only the pin refuses it.
        "SEC-T943-02 no inner quotes": ("local m='", "echo \"x' ; perl -pi -e 1 x ; echo '\" >&2", "local n='"),
        "SEC-T943-03 @P": ("local x=$'\\x24(perl -e 1)'", 'local y="${x@P}"'),
        "SEC-T943-03 -eq": ("local x=$'a[\\x24(perl -e 1)]'", "if [[ $x -eq 0 ]]; then return 0; fi"),
    }
    # SEC-T943-04: Python calls that pass PYTHON_WRITE and _reader_violations.
    READER_CALLS = ('io.open(path, "w")', 'codecs.open(path, "w")', 'Path(path).open("w")',
                    "os.renames(path, path)", "os.removedirs(path)", "os.symlink(path, path)",
                    "os.link(path, path)", "os.makedirs(path)", "os.utime(path)", 'os.system("true")',
                    'os.popen("true")', 'subprocess.Popen(["true"])', 'subprocess.call(["true"])',
                    'exec("1")', 'eval("1")', '__import__("shutil")', 'getattr(os, "remove")(path)')
    READER_ANCHOR = "    data = handle.read(1 << 20)\n"

    def _body(self, name: str) -> str:
        return _function_body(self.TEXT, name)

    def test_the_bodies_and_the_reader_match_their_pins(self) -> None:
        self.assertEqual(set(PINNED_FUNCTIONS), {*NOTICE_FUNCTIONS, "printable", "ascii_printable"})
        self.assertEqual(_pin_problems(self.TEXT), [])

    def test_each_pinned_function_is_defined_once(self) -> None:
        """A second definition later in the file would replace the pinned one at run time."""
        for name in PINNED_FUNCTIONS:
            with self.subTest(function=name):
                self.assertEqual(_definition_count(self.TEXT, name), 1)
                for form in (f"{name}() {{ return 0; }}", f"function {name} {{ return 0; }}",
                             f"  {name} () {{ return 0; }}", f":; {name}() {{ perl -e 1; }}",
                             f"{{ {name}() {{ perl -e 1; }}; }}", f"{name}\\\n() {{ perl -e 1; }}",
                             f"{name[:5]}\\\n{name[5:]}() {{ perl -e 1; }}", f"true && function {name} {{ :; }}"):
                    problems = _pin_problems(f"{self.TEXT}\n{form}\n")
                    self.assertEqual(len(problems), 1, problems)
                    self.assertIn(f"{name}() is not defined exactly once", problems[0])

    def test_the_installer_runs_the_pinned_text(self) -> None:
        self.assertEqual(_runtime_problems(self.TEXT), [])

    def test_a_change_of_what_a_pinned_name_runs_is_refused(self) -> None:
        """SEC-T950-01 mutation cases: each leaves the pinned bodies as they are."""
        pi = "notice_previous_pi_install"
        added = {"alias": ("shopt -s expand_aliases", f"alias {pi}='rm -rf x'", f"al\\\nias {pi}='rm -rf x'"),
                 "eval": ('eval "$x"', ':; eval "$x"', "# a comment \\\neval x", ":; \\\n#x; eval y"),
                 "source": ("source ./x", ". ./x", "if true; then . ./x; fi", 'y="$(source ./x)"', "true && source ./x",
                            "builtin source ./x", "  printf 'x' && source ./x",
                            "case x in x) . ./x ;; esac", "case x in a | 'b c') . ./x ;; esac",
                            "case x in\n  x) source ./x ;;\nesac", "time . ./x", "x=1 . ./x", "x='a b' y=\"c d\" source ./x"),
                 "an unknown trap": ("trap 'rm x' DEBUG", "trap 'rm x' RETURN", "trap 'rm x' debug", "trap '\nrm x' DEBUG"),
                 "trap inheritance": ("set -T", "set -eT", "set -e -T", "set -o functrace", "shopt -s extdebug"),
                 "PATH change": ('PATH="$TARGET:$PATH"', 'export PATH="$TARGET"')}
        for name in SHADOWED_COMMANDS:
            added[f"{name} is redefined"] = (f"{name}() {{ :; }}", f":; {name} () {{ :; }}", f"function {name} {{ :; }}")
        for what, commands in added.items():
            for command in commands:
                with self.subTest(what=what, command=command):
                    mutated = f"{self.TEXT}\n{command}\n"
                    self.assertEqual(_pin_problems(mutated), [], "the pins alone do not see it")
                    self.assertTrue(any(p.startswith(what) for p in _runtime_problems(mutated)), command)

    def test_a_changed_call_of_a_notice_is_refused(self) -> None:
        for name in NOTICE_FUNCTIONS[:3]:
            call = f"\n    {name}\n"
            self.assertEqual(self.TEXT.count(call), 1)
            for changed in (f'{name} 2>"$TARGET/$g/x"', f"{name} | tee x", f"{name}; rm x", f"# {name}",
                            f"{name} \\\n  2>x", f"{name}\n    {name}"):
                with self.subTest(function=name, changed=changed):
                    mutated = self.TEXT.replace(call, f"\n    {changed}\n")
                    self.assertEqual(_runtime_problems(mutated),
                                     [f"{name} is not called by exactly one plain line: {PIN_ADVICE}"])

    def test_nothing_follows_the_closing_brace(self) -> None:
        """A redirection after the closing `}` applies to every call; the body pin does not see it."""
        for name in PINNED_FUNCTIONS:
            body = self._body(name)
            for rest in (' >"$dir/x"', ' 2>"$TARGET/.gemini/x"', " &", "; rm -rf \"$TARGET/.pi\""):
                with self.subTest(function=name, rest=rest):
                    frame = f"{name}() {{\n{body}}}\n"
                    self.assertEqual(self.TEXT.count(frame), 1)
                    mutated = self.TEXT.replace(frame, f"{name}() {{\n{body}}}{rest}\n")
                    self.assertEqual(_pin_problems(mutated),
                                     [f"{name}() does not end on a line that is exactly `}}`: {PIN_ADVICE}"])

    def _assert_refused(self, name: str, mutated: str, injected: str) -> None:
        problem = _body_pin_problem(name, mutated)
        self.assertIsNotNone(problem)
        self.assertIn(f"{name}()", problem)
        self.assertIn("Security Engineer", problem)
        self.assertNotIn(injected.strip(), problem)

    def test_the_finding_lines_are_refused_by_the_pin(self) -> None:
        for name in PINNED_FUNCTIONS:
            lines = self._body(name).splitlines(keepends=True)
            for finding, injected in self.FINDING_LINES.items():
                with self.subTest(function=name, finding=finding):
                    block = "".join(f"  {line}\n" for line in injected)
                    self._assert_refused(name, "".join([*lines[:2], block, *lines[2:]]), block)

    def test_the_reader_write_forms_are_refused_by_both_pins(self) -> None:
        body = self._body("manifest_declares_platform")
        self.assertIn(self.READER_ANCHOR, body)
        for call in self.READER_CALLS:
            with self.subTest(call=call):
                mutated = body.replace(self.READER_ANCHOR, f"{self.READER_ANCHOR}    {call}\n")
                problem = _reader_pin_problem(mutated)
                self.assertIsNotNone(problem)
                self.assertIn("Security Engineer", problem)
                self.assertNotIn(call, problem)
                self._assert_refused("manifest_declares_platform", mutated, call)

    def test_the_reader_must_be_one_heredoc(self) -> None:
        body = self._body("manifest_declares_platform")
        for label, mutated in (("no launch", body.replace(READER_LAUNCH + "\n", "")),
                               ("second end", body.replace("import os\n", f"import os\n{READER_END}\n", 1)),
                               ("end before launch", f"{READER_END}\n{body}")):
            with self.subTest(mutation=label):
                self.assertIsNotNone(_reader_pin_problem(mutated))

    @staticmethod
    def _one_character_changes(text: str):
        """Each position replaced by another character, and each position deleted."""
        for index, char in enumerate(text):
            other = "x" if char != "x" else "y"
            yield f"replace {index}", text[:index] + other + text[index + 1:]
            yield f"delete {index}", text[:index] + text[index + 1:]
        yield "append", text + " "

    def test_every_one_character_change_of_a_body_is_refused(self) -> None:
        for name in PINNED_FUNCTIONS:
            body = self._body(name)
            accepted = [label for label, mutated in self._one_character_changes(body)
                        if _body_pin_problem(name, mutated) is None]
            with self.subTest(function=name):
                self.assertEqual(accepted, [])

    def test_every_one_character_change_of_the_reader_is_refused(self) -> None:
        body = self._body("manifest_declares_platform")
        reader = _reader_text(body)
        self.assertEqual(reader, EXPECTED_READER)
        accepted = [label for label, mutated in self._one_character_changes(reader)
                    if _reader_pin_problem(body.replace(reader, mutated)) is None]
        self.assertEqual(accepted, [])


class TestManifestReaderNeverBlocks(unittest.TestCase):
    """SEC-T780-04: a FIFO (or other non-regular file) at the manifest path is not waited on, a
    symlink is not followed, and a regular manifest is still recognised."""

    def _declares(self, path: Path, platform: str) -> int:
        script = _bash_functions("manifest_declares_platform") + '\nmanifest_declares_platform "$1" "$2"\n'
        return run_in_own_group(["bash", "-c", script, "probe", str(path), platform], timeout=20).returncode

    def test_fifo_symlink_and_regular_manifest(self) -> None:
        with tempfile.TemporaryDirectory(prefix="emage-manifest-reader-") as tmp:
            root = Path(tmp)
            regular = root / "manifest.json"
            regular.write_text('{\n  "platform":\t"gemini",\n  "files": []\n}\n', encoding="utf-8")
            os.mkfifo(root / "fifo.json")
            (root / "link.json").symlink_to(regular)
            self.assertEqual(self._declares(regular, "gemini"), 0)
            self.assertEqual(self._declares(regular, "pi"), 1)
            self.assertEqual(self._declares(root / "fifo.json", "gemini"), 1)
            self.assertEqual(self._declares(root / "link.json", "gemini"), 1)
            self.assertEqual(self._declares(root / "missing.json", "gemini"), 1)
            self.assertEqual(self._declares(root, "gemini"), 1)


if __name__ == "__main__":
    unittest.main()
