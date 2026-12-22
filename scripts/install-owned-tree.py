#!/usr/bin/env python3
"""Install emage.code files into a folder that belongs to the client, not to emage.code (T1007, ADR-019 D6).

``.agents/`` (Antigravity; Codex reads its skills there) and ``.codex/`` (Codex) hold the user's own skills,
agents and settings beside ours. ``rsync --delete`` and the tree swap that install.sh uses for the other
platforms would delete those, so this script copies exactly the files that the generated manifests list and
records them in ``<tree>/.emage-code-files.json``: the platforms installed into the tree and path -> sha256.

    python3 -I scripts/install-owned-tree.py --implementation DIR --target DIR --platform NAME [--platform NAME]
        [--authoring] [--check | --dry-run]

* Wanted are the files of every platform in (named now + recorded before), so installing Codex after
  Antigravity, or the reverse, never shrinks the other one.
* Only a recorded file is ever removed, and only when it is no longer wanted and unchanged since it was
  written. A changed one stays, with a note, and is the user's from then on.
* A wanted path that exists, is not recorded and has other content is the user's own: every such path is named
  and nothing is written. An identical file is adopted. A recorded file that the user changed is replaced, with
  a note.
* The record lies in the target project, so it is untrusted input: size limit, fixed shape, plain relative
  paths below the folders that emage.code generates. A broken one stops the run; it is never read as "no
  record", because that would turn our own files into collisions or orphans.
* The record is written last. An interrupted run leaves files that are either complete and identical to the
  source (the next run adopts them) or still in the old record.

``--check`` plans every tree and prints refusals only; install.sh runs it before the first write of a run.
``--dry-run`` prints what a run would do. Exit 0 ok, 1 refused or failed (one ``error:`` message).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, NamedTuple

RECORD_NAME = ".emage-code-files.json"
RECORD_SCHEMA = 1
MAX_RECORD_BYTES = 1 << 20
# The manifest does not list itself, but the context-retriever server reads its platform name from it
# (`--platform-root .codex`), so the platform that owns the tree installs it too.
MARKER = ".generated-manifest.json"
# The folders emage.code has ever generated in each tree. Not derived from the current manifests: a record of
# an older release may name a folder that a newer one retired. Add to it, never remove from it.
OWNED_DIRS = {".agents": ("agents", "rules", "skills"), ".codex": ("agents", "instructions", "rules")}
# No component starts with a dot, which excludes `.`, `..` and every hidden file.
SAFE_PATH = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._-]*(?:/[A-Za-z0-9_][A-Za-z0-9._-]*)+")
SHA256 = re.compile(r"[0-9a-f]{64}")
GROUP_WORLD_WRITE = 0o022


class Refused(Exception):
    """The run must stop; the message is complete and safe to print."""


def printable(value: object) -> str:
    """`value` for a message, by the rule of ascii_printable in install.sh: every byte outside printable ASCII
    becomes `?`, so a hostile file name cannot reach the terminal."""
    return "".join(chr(b) if 0x20 <= b <= 0x7E else "?" for b in os.fsencode(str(value)))


@dataclass
class Tree:
    """One tree of the target and what a run would do to it."""
    name: str
    root: Path
    wanted: dict[str, Path] = field(default_factory=dict)  # relative path -> source file
    platforms: set[str] = field(default_factory=set)
    recorded: dict[str, str] = field(default_factory=dict)
    record_text: str | None = None
    digests: dict[str, str] = field(default_factory=dict)  # sha256 of every wanted file
    writes: list[str] = field(default_factory=list)
    chmods: list[str] = field(default_factory=list)
    prunes: list[str] = field(default_factory=list)
    foreign: list[Path] = field(default_factory=list)  # the user's own, in the way
    replaced: list[str] = field(default_factory=list)  # recorded, wanted, changed by the user
    kept: list[str] = field(default_factory=list)  # recorded, retired, changed by the user


# --- The source: platform files and generated manifests ------------------------------------------------------

def load_object(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError) as exc:
        raise Refused(f"cannot read {printable(path)} ({type(exc).__name__})") from None
    if not isinstance(data, dict):
        raise Refused(f"{printable(path)} is not a JSON object")
    return data


class Source:
    """The generated trees below implementation/ and which part of them each platform installs."""

    def __init__(self, implementation: Path, authoring: bool) -> None:
        self.implementation = implementation
        self.authoring = authoring

    def platform(self, name: str) -> dict[str, Any]:
        return load_object(self.implementation / "platforms" / f"{name}.json")

    def files(self, tree: str) -> list[str]:
        """The manifest's files, without the authoring-only ones unless the target is an authoring checkout.
        install.sh has checked the authoringOnly list (scripts/authoring-only-paths.py) before it calls."""
        manifest = load_object(self.implementation / tree / MARKER)
        files, withheld = manifest.get("files"), manifest.get("authoringOnly")
        if not isinstance(files, list) or not isinstance(withheld, list):
            raise Refused(f"{printable(self.implementation / tree / MARKER)} has no files or authoringOnly list")
        return [rel for rel in files if self.authoring or rel not in withheld]

    def merged(self, name: str) -> tuple[str, list[str]]:
        """The tree of platform `name` and its merged configuration files, which other scripts write."""
        spec = self.platform(name)
        config = spec["mcp"]["outputFile"]
        return spec["outputDir"], [config, f"{config}.provenance.json"]

    def parts(self, name: str) -> dict[str, list[str]]:
        """tree -> the paths that platform `name` installs there."""
        spec = self.platform(name)
        tree, merged = self.merged(name)
        parts = {tree: [MARKER] + [rel for rel in self.files(tree) if rel not in merged]}
        shared = spec["fileMap"].get("skills", {}).get("sharedWith")
        if shared:
            owner = self.platform(shared)
            prefix = owner["fileMap"]["skills"]["dir"] + "/"
            parts[owner["outputDir"]] = [rel for rel in self.files(owner["outputDir"]) if rel.startswith(prefix)]
        for part_tree, rels in parts.items():
            for rel in rels:
                if not may_own(part_tree, rel):
                    raise Refused(f"internal: the generated manifest of {part_tree} lists {printable(rel)}, "
                                  "which this script does not accept")
        return parts


def may_own(tree: str, rel: object) -> bool:
    """Whether emage.code can have generated `rel` in `tree`: the one test for our manifests and the record."""
    if rel == MARKER:
        return True
    return (isinstance(rel, str) and SAFE_PATH.fullmatch(rel) is not None
            and rel.split("/", 1)[0] in OWNED_DIRS.get(tree, ()))


# --- The target: what is there, never following a link --------------------------------------------------------

class Found(NamedTuple):
    """What is at a path of a tree. `info` is set for a regular file only. `path` is the path itself or, when a
    parent of it is not a directory, that parent."""
    present: bool
    info: os.stat_result | None
    path: Path


def inspect(tree: Tree, rel: str) -> Found:
    """Looks at `rel` without following a link: a symlink on the way is refused, because a write or a removal
    would follow it out of the target."""
    path = tree.root
    info = None
    for part in ("", *rel.split("/")):
        path = path / part if part else path
        if info is not None and not stat.S_ISDIR(info.st_mode):
            return Found(True, None, path.parent)
        try:
            info = os.lstat(path)
        except FileNotFoundError:
            return Found(False, None, path)
        if stat.S_ISLNK(info.st_mode):
            raise Refused(f"refusing to write through a symlink: {printable(path)}\n"
                          "  It is a path of the emage.code install, or a parent directory of one. Replace the link "
                          "with a real\n  directory or file and re-run.")
    return Found(True, info if stat.S_ISREG(info.st_mode) else None, path)


def read_regular(path: Path) -> bytes:
    """The bytes of a regular file. O_NONBLOCK and O_NOFOLLOW: something else put there after the check must
    neither block the run nor redirect it."""
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as handle:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise Refused(f"not a regular file: {printable(path)}")
        return handle.read()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def unchanged(data: bytes, digest: str) -> bool:
    """Git can write CRLF line ends on checkout (core.autocrlf); that is no change of the user's (TL-T1010-09)."""
    return digest in (sha256(data), sha256(data.replace(b"\r\n", b"\n")))


# --- The record -----------------------------------------------------------------------------------------------

def _no_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("duplicate key")
    return data


def record_problem(data: Any, tree: str, known: set[str]) -> str | None:
    """Why the parsed record `data` cannot be used, or None."""
    if not isinstance(data, dict) or set(data) != {"schemaVersion", "platforms", "files"}:
        return "it is not an object with exactly schemaVersion, platforms and files"
    if type(data["schemaVersion"]) is not int or data["schemaVersion"] != RECORD_SCHEMA:
        return f"its schemaVersion is not {RECORD_SCHEMA}; a newer emage.code release may have written it"
    platforms, files = data["platforms"], data["files"]
    if not isinstance(platforms, list) or not all(isinstance(p, str) and p in known for p in platforms):
        return f"platforms names something other than {', '.join(sorted(known))}"
    if not isinstance(files, dict):
        return "files is not an object"
    for rel, digest in files.items():
        if not may_own(tree, rel):
            return f"it names {printable(rel)[:200]!r}, which emage.code never writes in {tree}"
        if not isinstance(digest, str) or SHA256.fullmatch(digest) is None:
            return f"the entry {printable(rel)[:200]!r} has no sha256"
    return None


def load_record(tree: Tree, known: set[str]) -> None:
    """Fills platforms, recorded and record_text of `tree` from its record file, if there is one."""
    path = tree.root / RECORD_NAME
    found = inspect(tree, RECORD_NAME)
    if not found.present or found.path != path:
        return
    if found.info is None:
        problem = "it is not a regular file"
    elif found.info.st_size > MAX_RECORD_BYTES:
        problem = f"it is larger than {MAX_RECORD_BYTES} bytes"
    else:
        try:
            text = read_regular(path).decode("utf-8")
            data = json.loads(text, object_pairs_hook=_no_duplicates)
            problem = record_problem(data, tree.name, known)
        except (ValueError, RecursionError) as exc:
            problem = f"it is not valid JSON ({type(exc).__name__})"
    if problem:
        raise Refused(f"cannot use the record of installed files {printable(path)}:\n  {problem}.\n"
                      "  Restore it from version control, or move the folder aside and install again: without the "
                      "record\n  emage.code cannot tell its files from yours.")
    tree.platforms |= set(data["platforms"])
    tree.recorded = data["files"]
    tree.record_text = text


def render_record(tree: Tree) -> str:
    data = {"schemaVersion": RECORD_SCHEMA, "platforms": sorted(tree.platforms),
            "files": dict(sorted(tree.digests.items()))}
    return json.dumps(data, indent=2) + "\n"


# --- The plan ------------------------------------------------------------------------------------------------

def plan_wanted(tree: Tree) -> None:
    """Sorts every wanted path into writes, chmods, foreign and replaced (or nothing: already as wanted)."""
    for rel, source in sorted(tree.wanted.items()):
        new = tree.digests[rel] = sha256(source.read_bytes())
        found = inspect(tree, rel)
        if not found.present:
            tree.writes.append(rel)
            continue
        if found.info is None:
            tree.foreign.append(found.path)
            continue
        data = read_regular(found.path)
        if sha256(data) == new:
            if found.info.st_mode & GROUP_WORLD_WRITE:
                tree.chmods.append(rel)
        elif rel not in tree.recorded:
            tree.foreign.append(found.path)
        else:
            tree.writes.append(rel)
            if not unchanged(data, tree.recorded[rel]):
                tree.replaced.append(rel)


def plan_retired(tree: Tree) -> None:
    """Sorts every recorded path that is no longer wanted into prunes and kept (or nothing: already gone)."""
    for rel, digest in sorted(tree.recorded.items()):
        if rel in tree.wanted:
            continue
        found = inspect(tree, rel)
        if not found.present or found.path != tree.root / rel:
            continue
        if found.info is not None and unchanged(read_regular(found.path), digest):
            tree.prunes.append(rel)
        else:
            tree.kept.append(rel)


def plan_tree(source: Source, tree: Tree, parts: dict[str, dict[str, list[str]]]) -> None:
    """`parts` holds Source.parts() of every platform that this script serves."""
    selected = set(tree.platforms)
    load_record(tree, {name for name, trees in parts.items() if tree.name in trees})
    for name in sorted(tree.platforms):
        for rel in parts[name][tree.name]:
            tree.wanted[rel] = source.implementation / tree.name / rel
    for name in sorted(selected):
        merged_tree, merged = source.merged(name)
        if merged_tree == tree.name:
            looks = [inspect(tree, rel) for rel in merged]
            tree.foreign.extend(found.path for found in looks if found.present and found.info is None)
    plan_wanted(tree)
    plan_retired(tree)


def plan(source: Source, target: Path, names: list[str]) -> list[Tree]:
    known = sorted(p.stem for p in (source.implementation / "platforms").glob("*.json")
                   if not p.name.startswith("_") and source.platform(p.stem)["outputDir"] in OWNED_DIRS)
    unknown = sorted(set(names) - set(known))
    if unknown:
        raise Refused(f"internal: {printable(', '.join(unknown))} has no owned tree")
    parts = {name: source.parts(name) for name in known}
    trees: dict[str, Tree] = {}
    for name in names:
        for tree_name in parts[name]:
            tree = trees.setdefault(tree_name, Tree(tree_name, target / tree_name))
            tree.platforms.add(name)
    planned = []
    for tree in trees.values():
        # The source itself (a bind mount): it already holds the files, and a record does not belong there.
        if tree.root.is_dir() and os.path.samefile(tree.root, source.implementation / tree.name):
            print(f"note: {printable(tree.root)} is the source tree itself; nothing to copy.", file=sys.stderr)
            continue
        plan_tree(source, tree, parts)
        planned.append(tree)
    return planned


def unwritable(tree: Tree) -> list[str]:
    """The existing directories that the plan has to write in but may not. Found here, they are a refusal
    before the first write instead of a failure half-way through."""
    changed = tree.writes + tree.prunes
    if changed or render_record(tree) != tree.record_text:
        changed = changed + [RECORD_NAME]
    found = set()
    for rel in changed:
        parent = (tree.root / rel).parent
        while not parent.exists():
            parent = parent.parent
        if not os.access(parent, os.W_OK | os.X_OK):
            found.add(printable(parent))
    return sorted(found)


def refuse_conflicts(trees: list[Tree]) -> None:
    foreign = sorted({path for tree in trees for path in tree.foreign})
    if foreign:
        records = " or ".join(f"{tree.name}/{RECORD_NAME}" for tree in trees if tree.foreign)
        raise Refused(
            "files of your own are in the way of the emage.code install:\n"
            + "".join(f"    {printable(path)}\n" for path in foreign)
            + f"  They are not listed in {records} and differ from what would be written there.\n"
            "  Move or rename them and re-run. If an earlier emage.code install wrote them, restore that file.")
    blocked = sorted({path for tree in trees for path in unwritable(tree)})
    if blocked:
        raise Refused("no permission to write in:\n" + "\n".join(f"    {path}" for path in blocked))


# --- Writing -------------------------------------------------------------------------------------------------

def atomic_write(path: Path, data: bytes, mode: int) -> None:
    """Through a temporary file in the same directory and os.replace: a reader or an interrupt sees the old file
    or the new one, and a link planted at `path` is replaced, not followed."""
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            os.fchmod(fd, mode)
            handle.write(data)
        os.replace(tmp_name, path)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise


def remove_empty_parents(tree: Tree, rel: str) -> None:
    """Removes the directories above `rel` that are empty now, never the tree itself."""
    parent = (tree.root / rel).parent
    while parent != tree.root:
        try:
            parent.rmdir()
        except OSError:  # not empty: it holds something of the user's or another file of ours
            return
        parent = parent.parent


def apply(tree: Tree, umask: int) -> None:
    for rel in tree.writes:
        inspect(tree, rel)  # again: refuses a link that appeared after the plan
        path = tree.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        source = tree.wanted[rel]
        atomic_write(path, source.read_bytes(), stat.S_IMODE(source.stat().st_mode) & 0o777 & ~umask)
    for rel in tree.chmods:
        inspect(tree, rel)
        path = tree.root / rel
        path.chmod(stat.S_IMODE(path.stat().st_mode) & ~GROUP_WORLD_WRITE)
    for rel in tree.prunes:
        inspect(tree, rel)
        (tree.root / rel).unlink()
        remove_empty_parents(tree, rel)
    text = render_record(tree)
    if text != tree.record_text:
        atomic_write(tree.root / RECORD_NAME, text.encode("utf-8"), 0o666 & ~umask)


def report(tree: Tree, dry_run: bool) -> None:
    prefix = "DRY-RUN: " if dry_run else ""
    print(f"{prefix}{printable(tree.root)} ({', '.join(sorted(tree.platforms))}): {len(tree.writes)} file(s) written, "
          f"{len(tree.prunes)} removed, {len(tree.wanted) - len(tree.writes)} already up to date")
    for rel in tree.prunes:
        print(f"{prefix}removed {tree.name}/{rel}, which emage.code no longer ships")
    for rel in tree.replaced:
        print(f"note: replacing your changed {tree.name}/{rel}, a file of emage.code; your changes are not kept.",
              file=sys.stderr)
    for rel in tree.kept:
        print(f"note: emage.code no longer ships {tree.name}/{rel}, but you changed it; it stays and is yours now.",
              file=sys.stderr)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Install emage.code files into .agents/ and .codex/.")
    parser.add_argument("--implementation", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--platform", action="append", required=True, dest="platforms")
    parser.add_argument("--authoring", action="store_true", help="the target keeps the authoring-only commands")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="only report refusals; write nothing")
    mode.add_argument("--dry-run", action="store_true", help="print what would be done; write nothing")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    umask = os.umask(GROUP_WORLD_WRITE) | GROUP_WORLD_WRITE  # stricter than the caller's, never looser
    os.umask(umask)
    writing = not (args.check or args.dry_run)
    try:
        trees = plan(Source(args.implementation, args.authoring), args.target, args.platforms)
        refuse_conflicts(trees)
    except (Refused, OSError) as exc:
        reason = str(exc) if isinstance(exc, Refused) else printable(f"{type(exc).__name__}: {exc}")
        print(f"error: {reason}\n  Nothing was written.", file=sys.stderr)
        return 1
    try:
        for tree in trees:
            if writing:
                apply(tree, umask)
            if not args.check:
                report(tree, args.dry_run)
    except (Refused, OSError) as exc:
        reason = str(exc) if isinstance(exc, Refused) else printable(f"{type(exc).__name__}: {exc}")
        print(f"error: {reason}\n  The install stopped part-way. Every file is complete, old or new; fix the cause "
              "and run the same command again.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
