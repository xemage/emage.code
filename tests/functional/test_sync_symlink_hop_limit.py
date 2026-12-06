"""T723 (SEC-T684-06), T937 (SEC-T722-02, SEC-T722-01): the hop bound of `physicalFolded` in
implementation/scripts/sync.mjs.

T723 reached the bound with links whose text goes through a missing directory (`nodir/../next`): realpath
stops at the missing `nodir` with ENOENT, and the loop used to resolve `..` lexically, one hand hop per link.
Since T937 (SEC-T722-01) a link's text is resolved one component at a time, and a `..` after a component that
does not exist is refused, as the kernel cannot resolve it either; that chain is refused at its first link.

MAX_LINK_HOPS now allows 40 hand hops (SEC-T722-02: the loop used to stop after 39). The effective limit on a
chain is the libc realpath's, which reports ELOOP and is refused fail-closed: glibc follows a plain dangling
chain of 40 links, while the CI musl image (unit-tests job 18698473117) refused it. So a 40-link chain is
either followed to its end or refused with ELOOP, writing nothing; one of 41 is refused on both. The hop bound
itself stays a defensive limit that realpath reaches first.
"""
from __future__ import annotations

import os
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.functional.test_sync_inline_array import _run_sync_with_manifests

DOTDOT_MESSAGE = "a symbolic link's text has '..' after"


def _chain(tmp: Path, length: int) -> None:
    """ln1 -> nodir/../ln2 -> ... -> ln<length> -> nodir/../end; nodir and end do not exist."""
    for i in range(1, length + 1):
        nxt = f"ln{i + 1}" if i < length else "end"
        os.symlink(f"nodir/../{nxt}", tmp / f"ln{i}")


def _plain_chain(tmp: Path, length: int) -> None:
    """ln1 -> ln2 -> ... -> ln<length> -> end; end does not exist."""
    for i in range(1, length + 1):
        os.symlink(f"ln{i + 1}" if i < length else "end", tmp / f"ln{i}")


class PhysicalFoldedHopLimitTests(unittest.TestCase):
    def _run(self, length: int, chain=_chain):
        proc, tmp = _run_sync_with_manifests({"aaa": lambda m: None, "zzz": lambda m: m.update(outputDir="ln1")},
                                             prepare=lambda root: chain(root, length))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        return proc, tmp

    def _assert_refused(self, proc, tmp, needle: str) -> None:
        self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn(needle, proc.stdout + proc.stderr)
        self.assertFalse((tmp / ".aaa").exists(), "a manifest was written before the refusal")
        self.assertTrue((tmp / "knowledge" / "mcp" / "servers.yaml").is_file(), "a generator input was deleted")

    def test_a_chain_of_40_links_is_followed_or_refused_by_realpath(self):
        """SEC-T722-02: never refused by the hand-hop bound (the old loop did, after 39 hops). Followed to its
        end where the libc realpath allows 40 links (glibc), else refused fail-closed with ELOOP (CI musl)."""
        proc, tmp = self._run(40, _plain_chain)
        output = proc.stdout + proc.stderr
        self.assertNotIn("symbolic links to follow", output)
        if proc.returncode == 0:
            self.assertTrue((tmp / ".aaa").is_dir())
        else:
            self._assert_refused(proc, tmp, "(ELOOP)")

    def test_a_chain_of_41_links_is_refused(self):
        proc, tmp = self._run(41, _plain_chain)
        self._assert_refused(proc, tmp, "Refusing ")
        self.assertIn("(ELOOP)", proc.stdout + proc.stderr)

    def test_a_link_through_a_missing_directory_and_dotdot_is_refused_at_the_first_link(self):
        """SEC-T722-01: `nodir/../ln2` cannot be resolved as the kernel would; the chain is refused at `ln1`."""
        for length in (1, 41):
            with self.subTest(length=length):
                proc, tmp = self._run(length)
                self._assert_refused(proc, tmp, DOTDOT_MESSAGE)
                self.assertIn(f"{tmp / 'ln1'}: ", proc.stdout + proc.stderr)

    def test_the_chain_is_not_refused_by_realpath_itself(self):
        """The input is not vacuous: resolving the first link fails with ENOENT, not ELOOP."""
        with tempfile.TemporaryDirectory() as raw:
            tmp = Path(raw)
            _chain(tmp, 41)
            with self.assertRaises(FileNotFoundError):
                os.stat(tmp / "ln1")
            self.assertEqual(os.readlink(tmp / "ln41"), "nodir/../end")


if __name__ == "__main__":
    unittest.main()
