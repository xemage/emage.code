#!/usr/bin/env python3
"""Build or check scripts/shipped-files-v5-v14.json, the list of ADR-020 D3 (T1032).

The releases v5.0.0 to v14.0.0 wrote no record into the older assistant folders. The list holds the sha256 of
every version of every file that one of them installed there, so that install-owned-tree.py can tell a file of
ours from one of the user. It is closed: later releases write the record.

    python3 scripts/build-shipped-files.py --write | --check

Reads the release tags of this repository with git and runs nothing from them. Every installer of these releases
copied its whole folder below implementation/. Left out are the paths that install-owned-tree.py may not own (the
MCP configurations and the provenance files) and, where the manifest of the release has an ``authoringOnly`` list,
the files on it: the installer removed them again. ``--check`` needs every tag from v5.0.0 to v14.0.0 that the list
names and no other. Exit 0 ok, 1 different or a tag is missing.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST = ROOT / "scripts" / "shipped-files-v5-v14.json"
TREES = (".github", ".opencode", ".claude", ".cline", ".clinerules")
FIRST, LAST = (5, 0, 0), (14, 0, 0)
RELEASE = re.compile(r"v(\d+)\.(\d+)\.(\d+)")


def load_helper():
    spec = importlib.util.spec_from_file_location("install_owned_tree", ROOT / "scripts" / "install-owned-tree.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look their module up
    spec.loader.exec_module(module)
    return module


def git(*args: str) -> bytes:
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True).stdout


def release_tags() -> list[str]:
    versions = []
    for tag in git("tag", "--list", "v*").decode().split():
        match = RELEASE.fullmatch(tag)
        if match and FIRST <= tuple(map(int, match.groups())) <= LAST:
            versions.append((tuple(map(int, match.groups())), tag))
    return [tag for _, tag in sorted(versions)]


def installed_files(tag: str, may_own) -> dict[tuple[str, str], str]:
    """(tree, path) -> git blob of every file that the installer of `tag` put into a project."""
    blobs = {}
    for line in git("ls-tree", "-r", "-z", tag, "--", *(f"implementation/{tree}" for tree in TREES)).decode().split("\0"):
        if line:
            (_mode, _kind, blob), path = line.split("\t")[0].split(), line.split("\t")[1]
            _, tree, rel = path.split("/", 2)
            blobs[tree, rel] = blob
    for tree in TREES:
        marker = blobs.get((tree, ".generated-manifest.json"))
        withheld = json.loads(git("cat-file", "blob", marker)).get("authoringOnly", []) if marker else []
        for rel in withheld:
            blobs.pop((tree, rel), None)
    return {key: blob for key, blob in blobs.items() if may_own(*key)}


def build() -> str:
    may_own = load_helper().may_own
    digests: dict[str, str] = {}
    files: dict[str, dict[str, set[str]]] = {tree: {} for tree in TREES}
    tags = release_tags()
    for tag in tags:
        for (tree, rel), blob in installed_files(tag, may_own).items():
            if blob not in digests:
                digests[blob] = hashlib.sha256(git("cat-file", "blob", blob)).hexdigest()
            files[tree].setdefault(rel, set()).add(digests[blob])
    data = {"releases": tags,
            "files": {tree: {rel: sorted(found) for rel, found in sorted(paths.items())} for tree, paths in files.items()}}
    return json.dumps(data, indent=1) + "\n"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Build or check the list of files that v5.0.0 to v14.0.0 shipped.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    text = build()
    data = json.loads(text)
    paths = [found for tree in data["files"].values() for found in tree.values()]
    summary = f"{len(data['releases'])} releases, {len(paths)} files, {sum(map(len, paths))} versions"
    if args.write:
        LIST.write_text(text, encoding="utf-8")
    elif LIST.read_text(encoding="utf-8") != text:
        missing = sorted(set(json.loads(LIST.read_text(encoding="utf-8"))["releases"]) ^ set(data["releases"]))
        print(f"error: {LIST.name} differs from the release tags ({summary}); tags on one side only: {missing}", file=sys.stderr)
        return 1
    print(f"{LIST.name}: {'written' if args.write else 'equal to the release tags'}: {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
