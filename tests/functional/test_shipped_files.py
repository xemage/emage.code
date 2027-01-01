"""scripts/shipped-files-v5-v14.json, the list of ADR-020 D3: pinned, closed, and equal to the release tags."""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import unittest

from tests._helpers.repo import repo_root
from tests.functional.test_install_owned_tree import load_helper

LIST = repo_root() / "scripts" / "shipped-files-v5-v14.json"
BUILDER = repo_root() / "scripts" / "build-shipped-files.py"
# The list is closed: v14.0.0 is the last release that wrote no record. A change here means that an update takes
# another file of a user's project for ours, so it needs a run of the builder with --check and a review.
PIN = "77732e7ecb94d26ceb3ec3d3890c4e9d3e767a1e52ef970b0238c659ffe951f6"


class ShippedFiles(unittest.TestCase):
    def setUp(self) -> None:
        self.data = json.loads(LIST.read_text(encoding="utf-8"))

    def test_the_list_is_the_reviewed_one(self) -> None:
        self.assertEqual(hashlib.sha256(LIST.read_bytes()).hexdigest(), PIN)
        self.assertEqual((self.data["releases"][0], self.data["releases"][-1]), ("v5.0.0", "v14.0.0"))

    def test_it_names_only_files_that_an_installer_wrote(self) -> None:
        """No configuration, no settings, nothing of .agents/ or .codex/, whose installs always had a record."""
        helper = load_helper()
        self.assertEqual(set(self.data["files"]), {".github", ".opencode", ".claude", ".cline", ".clinerules"})
        for tree, paths in self.data["files"].items():
            self.assertTrue(paths)
            for rel, digests in paths.items():
                self.assertTrue(helper.may_own(tree, rel), f"{tree}/{rel}")
                self.assertNotRegex(rel, r"settings|workflows|CODEOWNERS|mcp\.json|opencode\.json|provenance")
                self.assertTrue(digests and all(re.fullmatch("[0-9a-f]{64}", digest) for digest in digests))

    def test_it_equals_the_release_tags(self) -> None:
        tags = subprocess.run(["git", "-C", str(repo_root()), "tag", "--list"], capture_output=True, text=True,
                              check=True).stdout.split()
        missing = sorted(set(self.data["releases"]) - set(tags))
        if missing:  # the CI job fetches four tags only; the pin above holds there
            self.skipTest(f"{len(missing)} of the {len(self.data['releases'])} release tags are not here")
        proc = subprocess.run([sys.executable, str(BUILDER), "--check"], capture_output=True, text=True, check=False,
                              env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("equal to the release tags", proc.stdout)


if __name__ == "__main__":
    unittest.main()
