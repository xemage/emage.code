"""Root self-install parity gate (T543).

The repo-root harness -- the platform trees, ``AGENTS.md``, ``CLAUDE.md``
and the MCP configs -- is ``scripts/install.sh`` output, not ``sync.mjs``
output (``AGENTS.md`` § Knowledge Base). ``sync.mjs --check`` and
``generate-registry.py --check`` inspect only ``implementation/``, so until this
test nothing noticed when the root fell behind (see
``docs/artifacts/root-projection-resolution-v1.md``).

The installer itself is the oracle. This test runs a *fresh* install (never
``--update``) into a temporary directory and compares its output with the repo
root under the installer's own ownership rules:

* every shipped file must be byte-identical at the root;
* a merge-owned MCP config (one shipped with a ``<file>.provenance.json``
  sidecar, ADR-002) must be a fixed point of ``merge-mcp-json.py``'s
  ``merge_json`` and carry a byte-identical sidecar -- i.e. ``--update`` would
  change nothing, and hand-added servers/``inputs`` stay legal;
* the records of installed files (``.emage-code-files.json``, ADR-020) are shipped files like the others;
* a root-only file in an assistant folder is drift unless ``PROJECT_LOCAL`` names it: a refresh may leave it, but
  an assistant would load it.

Drift that is known and not yet refreshed is *declared* in
``tests/_baselines/root-install-drift.json``. The gate is bidirectional: an
undeclared divergence fails, and a declared path that no longer diverges fails
too, so the declaration can neither hide new drift nor outlive a refresh.

Print the current divergence set (for updating the declaration in the same MR
that causes or cures it) with::

    python3 -m tests.functional.test_root_install_parity --print-drift
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests._helpers.repo import repo_root
from tests.functional.test_install_owned_tree import RECORD

BASELINE = repo_root() / "tests" / "_baselines" / "root-install-drift.json"
INSTALLER = repo_root() / "scripts" / "install.sh"
MERGER = repo_root() / "scripts" / "merge-mcp-json.py"
# Top-level fresh-install output that is NOT a root-tracking artifact:
# docs/ is merge-preserve-existing (project-owned once installed) and
# implementation/ at the repo root *is* the source the installer reads.
NOT_ROOT_OWNED = {"docs", "implementation"}
TREES = (".github", ".opencode", ".claude", ".cline", ".clinerules", ".agents", ".codex")
# What may lie in our own root beside the files that we generate.
PROJECT_LOCAL = {
    ".claude": ("settings.json", "settings.local.json"),
    ".github": ("workflows", "ISSUE_TEMPLATE", "PULL_REQUEST_TEMPLATE.md", "PULL_REQUEST_TEMPLATE", "CODEOWNERS",
                "dependabot.yml", "dependabot.yaml", "FUNDING.yml", "copilot-instructions.md"),
}
SIDECAR_SUFFIX = ".provenance.json"

def _load_merge_json():
    spec = importlib.util.spec_from_file_location("merge_mcp_json", MERGER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.merge_json


# The file by which install.sh recognises an authoring checkout (T725): the
# rule /discover-skills uses. The repository root is one, so its oracle is a
# fresh install into a directory that holds this file -- an install that keeps
# the authoring-only commands a target project never receives.
AUTHORING_MARKER = Path("implementation") / "registry" / "index.json"


def run_fresh_install(target: Path, authoring: bool = False) -> None:
    if authoring:
        marker = target / AUTHORING_MARKER
        marker.parent.mkdir(parents=True)
        marker.write_text("{}\n", encoding="utf-8")
    subprocess.run(
        ["bash", str(INSTALLER), "--target", str(target), "--platform", "all"],
        check=True, capture_output=True, text=True, timeout=300,
        cwd=str(repo_root()),
    )


def _files_under(base: Path) -> set[str]:
    """Links too: rglob does not enter a linked folder, but an assistant does."""
    return {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file() or p.is_symlink()}


def _mcp_config_current(rel: str, fresh: Path, root: Path, merge_json) -> bool:
    shipped = json.loads((fresh / rel).read_text(encoding="utf-8"))
    installed = json.loads((root / rel).read_text(encoding="utf-8"))
    sidecar = rel + SIDECAR_SUFFIX
    same_sidecar = (root / sidecar).is_file() and (
        (root / sidecar).read_bytes() == (fresh / sidecar).read_bytes()
    )
    return same_sidecar and merge_json(installed, shipped) == installed


def _shipped_file_drifts(rel: str, fresh: Path, root: Path, merge_json) -> bool:
    if not (root / rel).is_file():
        return True
    if (fresh / (rel + SIDECAR_SUFFIX)).is_file():
        return not _mcp_config_current(rel, fresh, root, merge_json)
    return (root / rel).read_bytes() != (fresh / rel).read_bytes()


def _root_only_drift(fresh: Path, root: Path) -> set[str]:
    """Files in the assistant folders of our root that a fresh install does not have. The installer leaves a
    file that it does not know (ADR-020), but every assistant that works on this repository would load an extra
    agent, rule or plugin, so it fails here until it is removed or declared (SEC-T1032-02)."""
    drift: set[str] = set()
    for tree in TREES:
        for rel in _files_under(root / tree) - _files_under(fresh / tree):
            if rel.split("/", 1)[0] not in PROJECT_LOCAL.get(tree, ()):
                drift.add(f"{tree}/{rel}")
    return drift


def compute_drift(fresh: Path, root: Path) -> set[str]:
    """Root paths that a refresh would add, change or delete, and files there that emage.code did not generate."""
    merge_json = _load_merge_json()
    shipped = {
        rel for rel in _files_under(fresh)
        if rel.split("/", 1)[0] not in NOT_ROOT_OWNED
    }
    drift = {r for r in shipped if _shipped_file_drifts(r, fresh, root, merge_json)}
    return drift | _root_only_drift(fresh, root)


def current_drift() -> set[str]:
    with tempfile.TemporaryDirectory(prefix="emage-root-parity-") as tmp:
        fresh = Path(tmp) / "fresh"
        run_fresh_install(fresh, authoring=True)
        return compute_drift(fresh, repo_root())


def load_declared() -> set[str]:
    return set(json.loads(BASELINE.read_text(encoding="utf-8"))["drift"])


class TestRootInstallParity(unittest.TestCase):
    def test_root_matches_fresh_install_modulo_declared_drift(self) -> None:
        actual, declared = current_drift(), load_declared()
        undeclared = sorted(actual - declared)
        cured = sorted(declared - actual)
        self.assertFalse(
            undeclared or cured,
            "Root harness diverges from a fresh `install.sh --platform all` of "
            "implementation/ in ways tests/_baselines/root-install-drift.json "
            "does not declare.\n"
            f"  Undeclared drift (refresh the root, or declare it): {undeclared}\n"
            f"  Declared but no longer drifting (remove): {cured}\n"
            "Regenerate the list with: python3 -m "
            "tests.functional.test_root_install_parity --print-drift",
        )


class TestRootInstallParityDetector(unittest.TestCase):
    """The detector itself, against a synthetic root -- proves it is load-bearing."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory(prefix="emage-root-parity-self-")
        cls.fresh = Path(cls._tmp.name) / "fresh"
        run_fresh_install(cls.fresh)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def setUp(self) -> None:
        import shutil
        self.root = Path(self._tmp.name) / f"root-{self._testMethodName}"
        shutil.copytree(self.fresh, self.root)

    def _write(self, rel: str, text: str) -> None:
        (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
        (self.root / rel).write_text(text, encoding="utf-8")

    def _edit_json(self, rel: str, mutate) -> None:
        data = json.loads((self.root / rel).read_text(encoding="utf-8"))
        mutate(data)
        self._write(rel, json.dumps(data, indent=4, sort_keys=True))

    def test_fresh_install_has_no_drift(self) -> None:
        self.assertEqual(compute_drift(self.fresh, self.root), set())

    def test_edited_projection_and_agents_md_are_drift(self) -> None:
        self._write(".claude/rules/git-workflow.md", "stale\n")
        self._write("AGENTS.md", "stale\n")
        self.assertEqual(compute_drift(self.fresh, self.root),
                         {".claude/rules/git-workflow.md", "AGENTS.md"})

    def test_missing_and_retired_files_are_drift(self) -> None:
        (self.root / ".opencode/agents/orchestrator.md").unlink()
        self._write(".clinerules/retired.md", "x\n")
        record = json.loads((self.root / ".clinerules" / RECORD).read_text(encoding="utf-8"))
        record["files"]["retired.md"] = hashlib.sha256(b"x\n").hexdigest()
        self._write(f".clinerules/{RECORD}", json.dumps(record))
        self._write(".clinerules/hand-written.md", "x\n")
        self.assertEqual(compute_drift(self.fresh, self.root),
                         {".opencode/agents/orchestrator.md", ".clinerules/retired.md", f".clinerules/{RECORD}",
                          ".clinerules/hand-written.md"})

    def test_an_extra_file_in_any_assistant_folder_is_named(self) -> None:
        """SEC-T1032-02: an assistant would load it."""
        extra = {f"{tree}/agents/extra.md" for tree in TREES} | {
            ".opencode/plugin/x.js", ".claude/hooks/settings.json", ".github/agents/CODEOWNERS"}
        for rel in extra:
            self._write(rel, "x\n")
        for rel in (".agents/skills/linked", ".codex/rules/dangling.md"):
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.root / rel).symlink_to(self.fresh if rel.endswith("linked") else "nowhere")
            extra.add(rel)
        self.assertEqual(compute_drift(self.fresh, self.root), extra)

    def test_a_root_without_records_lacks_each_of_them(self) -> None:
        records = {f"{tree}/{RECORD}" for tree in TREES} | {RECORD}
        for rel in records:
            (self.root / rel).unlink()
        self.assertEqual(compute_drift(self.fresh, self.root), records)

    def test_project_local_paths_are_not_drift(self) -> None:
        self._write(".claude/settings.json", "{}\n")
        self._write(".claude/settings.local.json", "{}\n")
        self._write(".github/workflows/ci.yml", "on: push\n")
        self._write(".vscode/settings.json", "{}\n")
        self.assertEqual(compute_drift(self.fresh, self.root), set())

    def test_mcp_config_follows_merge_semantics(self) -> None:
        def add_local(d):
            d["mcpServers"]["local-only"] = {"command": "x"}
            d["inputs"] = []
        self._edit_json(".mcp.json", add_local)  # reordered + hand-added: legal
        self.assertEqual(compute_drift(self.fresh, self.root), set())

        def stale_value(d):  # an existing leaf the source would overwrite
            d["mcp"]["gitlab"]["command"] = ["stale"]
        self._edit_json(".opencode/opencode.json", stale_value)
        (self.root / ".cline/mcp.json.provenance.json").unlink()
        self.assertEqual(compute_drift(self.fresh, self.root),
                         {".opencode/opencode.json", ".cline/mcp.json",
                          ".cline/mcp.json.provenance.json"})


def _main(argv: list[str]) -> int:
    if argv != ["--print-drift"]:
        print(__doc__)
        return 2
    print(json.dumps(sorted(current_drift()), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
