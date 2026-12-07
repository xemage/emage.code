#!/usr/bin/env python3
"""Print the authoring-only paths of one generated platform tree (T725; SEC-T725-02, SEC-T762-05).

Called by scripts/install.sh (authoring_only_paths) as

    python3 -I scripts/authoring-only-paths.py MANIFEST PLATFORMS_DIR TREE [KEPT_NAME ...]

MANIFEST is the tree's generated ``.generated-manifest.json``, PLATFORMS_DIR is
``implementation/platforms``, TREE is the tree's directory name (``.claude``) and each
KEPT_NAME is a project-local name that the installer keeps in the target tree.

Fails closed (exit 1, one ``error:`` line on stderr, nothing on stdout): the list is only
printed when every check passes, so a bad list can never be read as a shorter one.

* The manifest must be a JSON object with an ``authoringOnly`` and a ``files`` key, each a
  list of strings (the generator always writes both), and a plain ``platform`` name.
* ``PLATFORMS_DIR/<platform>.json`` must name TREE as its ``outputDir``.
* Each entry must be a plain relative path (no ``.`` or ``..`` component), be listed in
  ``files``, lie directly in the platform's commands directory (``fileMap.commands.dir``; a
  platform without one may list nothing) and have no component that is a KEPT_NAME (the
  installer's rsync ``--exclude=<name>`` matches a kept name at any depth; SEC-T938-01).
"""
from __future__ import annotations

import json
import re
import sys

SAFE = re.compile(r"[A-Za-z0-9._-]+(/[A-Za-z0-9._-]+)*")
PLATFORM = re.compile(r"[a-z0-9-]+")


class ListError(Exception):
    """A check failed; the message names the manifest and the reason."""


def _load_object(path: str, manifest: str) -> dict:
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        raise ListError(f"cannot read the authoringOnly list of {manifest}: "
                        f"{path} is unreadable ({type(exc).__name__})") from None
    if not isinstance(data, dict):
        raise ListError(f"{manifest}: {path} is not a JSON object (authoringOnly check)")
    return data


def _string_list(data: dict, key: str, manifest: str) -> list[str]:
    if key not in data:
        raise ListError(f"{manifest}: the {key} key is missing; the generator always writes it "
                        "(authoringOnly check)")
    value = data[key]
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ListError(f"{manifest}: {key} is not a list of strings (authoringOnly check)")
    return value


def _commands_dir(data: dict, platforms_dir: str, tree: str, manifest: str) -> str | None:
    platform = data.get("platform")
    if not isinstance(platform, str) or not PLATFORM.fullmatch(platform):
        raise ListError(f"{manifest}: platform is not a plain platform name (authoringOnly check)")
    spec = _load_object(f"{platforms_dir}/{platform}.json", manifest)
    if spec.get("outputDir") != tree:
        raise ListError(f"{manifest}: platforms/{platform}.json does not name {tree} as its "
                        "outputDir (authoringOnly check)")
    file_map = spec.get("fileMap")
    commands = file_map.get("commands") if isinstance(file_map, dict) else None
    directory = commands.get("dir") if isinstance(commands, dict) else None
    return directory if isinstance(directory, str) and directory else None


def _check_entry(rel: str, files: set[str], commands_dir: str | None, kept: set[str]) -> str | None:
    """The reason entry ``rel`` is refused, or None."""
    parts = rel.split("/")
    if not SAFE.fullmatch(rel) or "." in parts or ".." in parts:
        return "is not a plain relative path"
    if rel not in files:
        return "is not listed in files"
    prefix = f"{commands_dir}/" if commands_dir else None
    if prefix is None or not rel.startswith(prefix) or "/" in rel[len(prefix):]:
        return "is not a file directly in the platform's commands directory"
    # install_tree_into passes each kept name as rsync --exclude=<name>, which matches the last
    # component at any depth, so every component is checked, not only the first (SEC-T938-01).
    if any(part in kept for part in parts):
        return "is under a project-local name that the installer keeps"
    return None


def authoring_only_paths(manifest: str, platforms_dir: str, tree: str, kept: set[str]) -> list[str]:
    data = _load_object(manifest, manifest)
    entries = _string_list(data, "authoringOnly", manifest)
    files = set(_string_list(data, "files", manifest))
    commands_dir = _commands_dir(data, platforms_dir, tree, manifest)
    for rel in entries:
        reason = _check_entry(rel, files, commands_dir, kept)
        if reason:
            raise ListError(f"{manifest}: authoringOnly entry {rel!r} {reason}")
    return entries


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print("usage: authoring-only-paths.py MANIFEST PLATFORMS_DIR TREE [KEPT_NAME ...]",
              file=sys.stderr)
        return 2
    manifest, platforms_dir, tree, *kept = argv
    try:
        entries = authoring_only_paths(manifest, platforms_dir, tree, set(kept))
    except ListError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    for rel in entries:
        print(rel)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
