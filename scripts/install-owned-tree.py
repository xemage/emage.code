#!/usr/bin/env python3
"""Install the files of emage.code into the assistant folders of a project (T1007, T1032; ADR-019 D6, ADR-020).

The folders (``.github/``, ``.claude/``, ``.codex/`` ...) belong to the project and hold the user's own agents,
rules and settings beside ours. This script copies exactly the files that the generated manifests list and
records them in ``<folder>/.emage-code-files.json``: the platforms installed there and path -> sha256. With
``--instructions`` it also writes ``AGENTS.md`` and ``CLAUDE.md``, with a record in the project's root folder.

    python3 -I scripts/install-owned-tree.py --implementation DIR --target DIR --platform NAME [--platform NAME]
        [--instructions NAME|all] [--authoring] [--check | --dry-run]

* Wanted are the files of every platform in (named now + recorded before), so installing Codex after
  Antigravity, or the reverse, never shrinks the other one.
* A file is ours and unchanged when its content is the recorded one, or when ``shipped-files-v5-v14.json`` holds
  it for this folder and path: the versions that v5.0.0 to v14.0.0, which wrote no record, have shipped. Such a
  file is replaced, or removed when it is no longer wanted. If the record says otherwise, a note names it: an
  older installer, or the user, put an old version back.
* A recorded file that the user changed is replaced with a note; one that is no longer wanted stays, with a note.
* A wanted path with other content that is not recorded is the user's own: every such path is named and nothing
  is written. Only in a folder without a record, at a path of that list, it may also be our file with changes:
  it is saved below ``.emage-code-saved/``, named and replaced, or stays, with a note, when it is not wanted.
* ``AGENTS.md`` and ``CLAUDE.md`` are always replaced; one that is not as recorded is saved beside itself first.
* No other file is touched, recorded or named.
* The record lies in the target project, so it is untrusted input: size limit, fixed shape, plain relative
  paths below the folders that emage.code generates. A broken one stops the run; it is never read as "no
  record", and the list does not replace it.
* All copies are complete before the first file is replaced, and the record is written last. An interrupted run
  leaves files that are either complete and identical to the source (the next run adopts them) or still known.

``--check`` plans everything and prints refusals only; install.sh runs it before the first write of a run.
``--dry-run`` prints what a run would do. Exit 0 ok, 1 refused or failed (one ``error:`` message).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import stat
import sys
import tempfile
from contextlib import suppress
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
# an older release may name a folder that a newer one retired. Add to it, never remove from it. Settings,
# workflows, CODEOWNERS and MCP configurations are never below one of them.
OWNED_DIRS = {".github": ("agents", "hooks", "instructions", "prompts", "skills"),
              ".opencode": ("agents", "commands", "instructions", "skills"),
              ".claude": ("agents", "commands", "rules", "skills"),
              ".cline": ("skills",),
              ".agents": ("agents", "rules", "skills"), ".codex": ("agents", "instructions", "rules")}
# Cline's rules lie directly in a tree of their own; the manifest of .cline lists them with this prefix.
RULES_TREE, RULES_OWNER, RULES_PREFIX = ".clinerules", ".cline", "../.clinerules/"
RULES_PATH = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._-]*\.md")
# The project's root folder as a "tree" with two files, and the files themselves.
ROOT_TREE, ROOT_FILES = "", ("AGENTS.md", "CLAUDE.md")
SHIPPED_LIST = "shipped-files-v5-v14.json"
SAVED_DIR, SAVED_SUFFIX = ".emage-code-saved", ".before-emage-code"
ACL = "system.posix_acl_access"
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


class Wanted(NamedTuple):
    data: bytes
    mode: int


@dataclass
class Tree:
    """One tree of the target and what a run would do to it."""
    name: str
    root: Path
    shipped: dict[str, list[str]] = field(default_factory=dict)  # path -> sha256 of v5.0.0 to v14.0.0
    wanted: dict[str, Wanted] = field(default_factory=dict)
    platforms: set[str] = field(default_factory=set)
    recorded: dict[str, str] = field(default_factory=dict)
    record_text: str | None = None
    digests: dict[str, str] = field(default_factory=dict)  # what the new record holds
    writes: list[str] = field(default_factory=list)
    chmods: list[str] = field(default_factory=list)
    prunes: list[str] = field(default_factory=list)
    foreign: list[Path] = field(default_factory=list)  # the user's own, in the way
    saves: list[str] = field(default_factory=list)  # in writes too: saved before it is replaced
    replaced: list[str] = field(default_factory=list)  # recorded, wanted, changed by the user
    older: list[str] = field(default_factory=list)  # a shipped version, but not the recorded one
    kept: list[str] = field(default_factory=list)  # retired, not as we wrote it
    copies: dict[str, str] = field(default_factory=dict)  # of saves: path -> name of the copy in the project
    configs: list[str] = field(default_factory=list)  # root only: merged configurations that do not exist yet

    def label(self, rel: str) -> str:
        return f"{self.name}/{rel}" if self.name else rel

    def is_shipped(self, rel: str, data: bytes) -> bool:
        return any(unchanged(data, digest) for digest in self.shipped.get(rel, ()))

    def is_recorded(self, rel: str, data: bytes) -> bool:
        return rel in self.recorded and unchanged(data, self.recorded[rel])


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
        files = [rel for rel in self.files(tree) if rel not in merged]
        rules = [rel for rel in files if tree == RULES_OWNER and rel.startswith(RULES_PREFIX)]
        parts = {tree: [MARKER] + [rel for rel in files if rel not in rules]}
        if rules:
            parts[RULES_TREE] = [rel.removeprefix(RULES_PREFIX) for rel in rules]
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

    def read(self, tree: str, rel: str) -> Wanted:
        path = self.implementation / tree / rel
        return Wanted(path.read_bytes(), stat.S_IMODE(path.stat().st_mode) & 0o777)

    def instructions(self, platform: str, names: list[str]) -> dict[str, Wanted]:
        """AGENTS.md as `platform` (or all) reads it and, for Claude Code, CLAUDE.md."""
        spec = importlib.util.spec_from_file_location("render", Path(__file__).with_name("render_installed_agents.py"))
        module = importlib.util.module_from_spec(spec)
        sys.dont_write_bytecode = True
        spec.loader.exec_module(module)
        source = self.read(".", "AGENTS.md")
        try:
            text = module.render(source.data.decode("utf-8"), platform)
        except ValueError as exc:
            raise Refused(f"internal: cannot write AGENTS.md: {printable(exc)}") from None
        wanted = {"AGENTS.md": Wanted(text.encode("utf-8"), source.mode)}
        if "claude-code" in names:
            wanted["CLAUDE.md"] = self.read(".", "CLAUDE.md")
        return wanted


def load_shipped() -> dict[str, dict[str, list[str]]]:
    """The list of ADR-020 D3: tree -> path -> checksums. It lies beside this script, never in the project."""
    files = load_object(Path(__file__).with_name(SHIPPED_LIST)).get("files")
    if not isinstance(files, dict):
        raise Refused(f"internal: {SHIPPED_LIST} has no files")
    for tree, paths in files.items():
        for rel in paths:
            if not may_own(tree, rel):
                raise Refused(f"internal: {SHIPPED_LIST} names {printable(tree)}/{printable(rel)}")
    return files


def may_own(tree: str, rel: object) -> bool:
    """Whether emage.code can have generated `rel` in `tree`: the one test for our manifests and the record."""
    if tree == ROOT_TREE:
        return rel in ROOT_FILES
    if tree == RULES_TREE:
        return isinstance(rel, str) and RULES_PATH.fullmatch(rel) is not None
    if rel == MARKER:
        return tree in OWNED_DIRS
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
            # The project folder itself may be a link: the user named it.
            info = os.lstat(path) if part or tree.name != ROOT_TREE else os.stat(path)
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
        return f"platforms names something other than {', '.join(sorted(known)) or 'nothing'}"
    if not isinstance(files, dict):
        return "files is not an object"
    for rel, digest in files.items():
        if not may_own(tree, rel):
            return f"it names {printable(rel)[:200]!r}, which emage.code never writes in {tree or 'the root folder'}"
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
                      "  Restore it from version control: without the record emage.code cannot tell its files from "
                      "yours.")
    tree.platforms |= set(data["platforms"])
    tree.recorded = data["files"]
    tree.record_text = text


def needs_record(tree: Tree) -> bool:
    """Not for the root folder when a run does not write AGENTS.md."""
    return (tree.name != ROOT_TREE or bool(tree.wanted)) and render_record(tree) != tree.record_text


def render_record(tree: Tree) -> str:
    data = {"schemaVersion": RECORD_SCHEMA, "platforms": sorted(tree.platforms),
            "files": dict(sorted(tree.digests.items()))}
    return json.dumps(data, indent=2) + "\n"


# --- The plan ------------------------------------------------------------------------------------------------

def plan_wanted(tree: Tree) -> None:
    """Sorts every wanted path into writes, chmods and foreign (or nothing: already as wanted)."""
    for rel, wanted in sorted(tree.wanted.items()):
        new = tree.digests[rel] = sha256(wanted.data)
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
        elif plan_replacement(tree, rel, data):
            tree.writes.append(rel)
        else:
            tree.foreign.append(found.path)


def plan_replacement(tree: Tree, rel: str, data: bytes) -> bool:
    """Whether the wanted `rel`, which now holds the other content `data`, is replaced, and with which note."""
    if tree.is_recorded(rel, data):
        return True
    if tree.name == ROOT_TREE:
        tree.saves.append(rel)
    elif tree.is_shipped(rel, data):
        if rel in tree.recorded:
            tree.older.append(rel)
    elif rel in tree.recorded:
        tree.replaced.append(rel)
    elif tree.record_text is None and rel in tree.shipped:
        tree.saves.append(rel)
    else:
        return False
    return True


def look_at_retired(tree: Tree, rel: str) -> Found | None:
    """What is at the retired path `rel`, or None when it is nothing of ours: gone, or, for a path that only the
    list names, a link or something else of the user's."""
    try:
        found = inspect(tree, rel)
    except Refused:
        if rel in tree.recorded:
            raise
        return None
    if not found.present or found.path != tree.root / rel or (found.info is None and rel not in tree.recorded):
        return None
    return found


def plan_retired(tree: Tree) -> None:
    """Sorts every recorded or once shipped path that is not wanted into prunes and kept (or nothing)."""
    for rel in sorted({*tree.recorded, *tree.shipped} - set(tree.wanted)):
        found = look_at_retired(tree, rel)
        if found is None:
            continue
        data = read_regular(found.path) if found.info is not None else None
        if data is not None and tree.is_recorded(rel, data):
            tree.prunes.append(rel)
        elif data is not None and tree.is_shipped(rel, data):
            tree.prunes.append(rel)
            if rel in tree.recorded:
                tree.older.append(rel)
        elif rel in tree.recorded or tree.record_text is None:
            tree.kept.append(rel)


def same_folder(one: Path, other: Path) -> bool:
    return other.parent.is_dir() and os.path.samefile(one.parent, other.parent)


def plan_tree(source: Source, tree: Tree, parts: dict[str, dict[str, list[str]]]) -> None:
    """`parts` holds Source.parts() of every platform."""
    load_record(tree, {name for name, trees in parts.items() if tree.name in trees})
    for name in sorted(tree.platforms):
        for rel in parts[name][tree.name]:
            tree.wanted[rel] = source.read(tree.name, rel)
    plan_wanted(tree)
    plan_retired(tree)
    # A folder of the tree can be the source's own (a bind mount): nothing is removed from it (SEC-T725-01).
    tree.prunes = [rel for rel in tree.prunes if not same_folder(tree.root / rel, source.implementation / tree.name / rel)]


def plan_root(source: Source, root: Tree, args: argparse.Namespace) -> None:
    """AGENTS.md and CLAUDE.md, and whether the merged configurations of the selected platforms can be written.
    Nothing is retired here: a run for another assistant leaves CLAUDE.md, and its entry, as they are."""
    for name in args.platforms:
        tree, merged = source.merged(name)
        for rel in (os.path.normpath(f"{tree}/{rel}") for rel in merged):
            found = inspect(root, rel)
            if found.present and found.info is None:
                root.foreign.append(found.path)
            elif not found.present:
                root.configs.append(rel)
    if args.instructions:
        load_record(root, set())
        root.digests.update(root.recorded)
        root.wanted = source.instructions(args.instructions, args.platforms)
        plan_wanted(root)


def plan(source: Source, args: argparse.Namespace) -> list[Tree]:
    """The root folder first, then every tree of the selected platforms."""
    known = sorted(p.stem for p in (source.implementation / "platforms").glob("*.json") if not p.name.startswith("_"))
    unknown = sorted(set(args.platforms) - set(known))
    if unknown:
        raise Refused(f"internal: unknown platform {printable(', '.join(unknown))}")
    parts, shipped = {name: source.parts(name) for name in known}, load_shipped()
    trees: dict[str, Tree] = {}
    for name in args.platforms:
        for tree_name in parts[name]:
            tree = trees.setdefault(tree_name, Tree(tree_name, args.target / tree_name, shipped.get(tree_name, {})))
            tree.platforms.add(name)
    root = Tree(ROOT_TREE, args.target)
    plan_root(source, root, args)
    planned = [root]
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
    if changed or needs_record(tree):
        changed = changed + [RECORD_NAME]
    paths = [tree.root / rel for rel in changed + tree.configs]
    paths += [tree.root.parent / copy if tree.name else tree.root / copy for copy in tree.copies.values()]
    found = set()
    for path in paths:
        parent = path.parent
        while not parent.exists():
            parent = parent.parent
        if not os.access(parent, os.W_OK | os.X_OK):
            found.add(printable(parent))
    return sorted(found)


def refuse_conflicts(trees: list[Tree]) -> None:
    foreign = sorted({path for tree in trees for path in tree.foreign})
    if foreign:
        records = " or ".join(tree.label(RECORD_NAME) for tree in trees if tree.foreign)
        raise Refused(
            "files of your own are in the way of the emage.code install:\n"
            + "".join(f"    {printable(path)}\n" for path in foreign)
            + f"  They are not listed in {records} and differ from what would be written there.\n"
            "  Move or rename them and re-run. If an earlier emage.code install wrote them, restore that file\n"
            "  from version control.")
    blocked = sorted({path for tree in trees for path in unwritable(tree)})
    if blocked:
        raise Refused("no permission to write in:\n" + "\n".join(f"    {path}" for path in blocked))


# --- Writing -------------------------------------------------------------------------------------------------

class Access(NamedTuple):
    """Who may read a file: what its replacement and its copy must not exceed."""
    info: os.stat_result
    acl: bytes | None


def read_acl(fd: int) -> bytes | None:
    """The access list of an open file on Linux, or None. Other systems keep theirs elsewhere (not handled)."""
    try:
        return os.getxattr(fd, ACL)
    except (AttributeError, OSError):
        return None


def read_with_access(path: Path) -> tuple[bytes, Access]:
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as handle:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise Refused(f"not a regular file: {printable(path)}")
        return handle.read(), Access(info, read_acl(fd))


def set_access(fd: int, mode: int, old: Access | None) -> None:
    """Gives the new file `mode`, less every permission for group and others that `old` does not have: a file
    that the user closed stays closed (ADR-020 D6)."""
    if old is None:
        os.fchmod(fd, mode)
        return
    for owner in (-1, old.info.st_uid):  # the group alone first: only root can also give the owner
        with suppress(OSError):
            os.fchown(fd, owner, old.info.st_gid)
    for shift in (3, 0):
        if not old.info.st_mode >> shift & 4:
            mode &= ~(7 << shift)
    if os.fstat(fd).st_gid != old.info.st_gid and old.info.st_mode & 0o044 != 0o044:
        mode &= 0o700  # the group could not be kept, and not everyone could read the old file
    if read_acl(fd) != old.acl:
        try:
            os.setxattr(fd, ACL, old.acl) if old.acl else os.removexattr(fd, ACL)
        except OSError:
            mode &= 0o700
    os.fchmod(fd, mode)


def atomic_write(path: Path, data: bytes, mode: int, old: Access | None = None, new: bool = False) -> None:
    """Through a temporary file in the same directory and os.replace: a reader or an interrupt sees the old file
    or the new one, and a link planted at `path` is replaced, not followed. The temporary file is 0600 until it
    is complete. `new`: the name must be free (FileExistsError). O_EXCL takes it in one step, for a link too."""
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}."[:100], suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            set_access(fd, mode, old)
            if new and old:
                os.utime(fd, ns=(old.info.st_atime_ns, old.info.st_mtime_ns))
                os.fsync(fd)  # the original is replaced next
        if new:
            os.close(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600))
        os.replace(tmp_name, path)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise


# --- Saved copies (ADR-020 D4, D5) ---------------------------------------------------------------------------

def find_copy_name(target: Path, tree: Tree, rel: str) -> tuple[str, bool]:
    """The name for a copy of `rel`, relative to the project, and whether an equal copy is there already. Not
    below the tree: an assistant could load it there. A taken name is never used again: the next number is."""
    base = f"{SAVED_DIR}/{tree.name}/{rel}{SAVED_SUFFIX}" if tree.name else f"{rel}{SAVED_SUFFIX}"
    root, data = Tree(ROOT_TREE, target), read_regular(tree.root / rel)
    folder = os.path.dirname(base)
    if folder:
        found = inspect(root, folder)
        if found.present and not stat.S_ISDIR(os.lstat(found.path).st_mode):
            raise Refused(f"{printable(found.path)} is not a folder, but emage.code saves your files below it.\n"
                          "  Move or rename it and re-run.")
    name, number = base, 1
    while os.path.lexists(target / name):
        info = os.lstat(target / name)
        if stat.S_ISREG(info.st_mode) and os.access(target / name, os.R_OK) and read_regular(target / name) == data:
            return name, True
        number += 1
        name = f"{base}.{number}"
    return name, False


def plan_copies(target: Path, trees: list[Tree]) -> None:
    for tree in trees:
        for rel in tree.saves:
            tree.copies[rel] = find_copy_name(target, tree, rel)[0]


def make_private_dirs(target: Path, folder: str) -> None:
    """The folders for the copies are open to the owner only: the folder of the original may have been closed."""
    path = target
    for part in Path(folder).parts:
        path = path / part
        with suppress(FileExistsError):
            path.mkdir(mode=0o700)


def sync_folders(target: Path, folder: str) -> None:
    """Writes the names in `folder` and in every folder above it, up to the project, to disk. Best effort: some
    file systems refuse it."""
    for path in (target / folder, *list((target / folder).parents)[:len(Path(folder).parts)]):
        with suppress(OSError):
            fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)


def save_copy(target: Path, tree: Tree, rel: str) -> None:
    """Saves `rel` and names it. Nothing has been replaced yet: a copy that fails stops the run."""
    while True:
        name, present = find_copy_name(target, tree, rel)
        if present:
            break
        data, access = read_with_access(tree.root / rel)
        make_private_dirs(target, os.path.dirname(name))
        try:
            atomic_write(target / name, data, access.info.st_mode & 0o755, access, new=True)
            sync_folders(target, os.path.dirname(name))
            break
        except FileExistsError:  # taken since the look: the next number
            continue
    tree.copies[rel] = name
    print(saved_note(target, tree, rel), file=sys.stderr)


def saved_note(target: Path, tree: Tree, rel: str) -> str:
    return (f"note: replacing the existing {printable(tree.root / rel)} with the generated one; its content is saved "
            f"as {printable(target / tree.copies[rel])}.")


def remove_empty_parents(tree: Tree, rel: str) -> None:
    """Removes the directories above `rel` that are empty now, never the tree itself."""
    parent = (tree.root / rel).parent
    while parent != tree.root:
        try:
            parent.rmdir()
        except OSError:  # not empty: it holds something of the user's or another file of ours
            return
        parent = parent.parent


def replace_file(path: Path, data: bytes, mode: int) -> None:
    """Writes `path`, not more readable than the file that is there now."""
    try:
        access = read_with_access(path)[1]
    except FileNotFoundError:
        access = None
    atomic_write(path, data, mode, access)


def apply(tree: Tree, umask: int) -> None:
    for rel in tree.writes:
        inspect(tree, rel)  # again: refuses a link that appeared after the plan
        path = tree.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        replace_file(path, tree.wanted[rel].data, tree.wanted[rel].mode & ~umask)
    for rel in tree.chmods:
        inspect(tree, rel)
        path = tree.root / rel
        path.chmod(stat.S_IMODE(path.stat().st_mode) & ~GROUP_WORLD_WRITE)
    for rel in tree.prunes:
        inspect(tree, rel)
        (tree.root / rel).unlink()
        remove_empty_parents(tree, rel)
    if needs_record(tree):
        replace_file(tree.root / RECORD_NAME, render_record(tree).encode("utf-8"), 0o666 & ~umask)


def announce(tree: Tree) -> None:
    """Names the files that go without a copy. Before the first write: when the run stops after it has replaced
    one, the next run finds our text there and cannot name it. So the text is true for a run that stops, too."""
    for rel in tree.replaced:
        print(f"note: you changed {tree.label(rel)}, a file of emage.code; the install replaces it and does not keep "
              "your changes.", file=sys.stderr)
    for rel in tree.older:
        print(f"note: {tree.label(rel)} is an older version of emage.code than {tree.label(RECORD_NAME)} says, from an "
              f"older installer or put back by you; the install {'replaces' if rel in tree.wanted else 'removes'} it.",
              file=sys.stderr)


def report(tree: Tree, dry_run: bool) -> None:
    prefix = "DRY-RUN: " if dry_run else ""
    if tree.wanted:
        names = f" ({', '.join(sorted(tree.platforms))})" if tree.platforms else f" ({', '.join(tree.wanted)})"
        print(f"{prefix}{printable(tree.root)}{names}: {len(tree.writes)} file(s) written, "
              f"{len(tree.prunes)} removed, {len(tree.wanted) - len(tree.writes)} already up to date")
    for rel in tree.prunes:
        print(f"{prefix}removed {tree.label(rel)}, which emage.code no longer ships")
    for rel in tree.kept:
        print(f"note: emage.code no longer ships {tree.label(rel)}, and it is not as emage.code wrote it; it stays, and "
              "your assistant still reads it. Remove it if you do not need it.", file=sys.stderr)
    if tree.name and tree.record_text is None and (tree.saves or tree.kept):
        print(f"note: there was no {tree.label(RECORD_NAME)}. That is normal at the first run of this installer. If you "
              "had one, restore the record from version control and run again.", file=sys.stderr)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Install emage.code files into the assistant folders.")
    parser.add_argument("--implementation", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--platform", action="append", required=True, dest="platforms")
    parser.add_argument("--instructions", metavar="NAME", help="also write AGENTS.md for this platform or all, and "
                        "CLAUDE.md if claude-code is selected")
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
        trees = plan(Source(args.implementation, args.authoring), args)
        plan_copies(args.target, trees)
        refuse_conflicts(trees)
    except (Refused, OSError) as exc:
        reason = str(exc) if isinstance(exc, Refused) else printable(f"{type(exc).__name__}: {exc}")
        print(f"error: {reason}\n  Nothing was written.", file=sys.stderr)
        return 1
    try:
        for tree in trees if not args.check else ():
            announce(tree)
        for tree in trees:
            for rel in tree.saves if not args.check else ():
                if writing:
                    save_copy(args.target, tree, rel)
                else:
                    print(saved_note(args.target, tree, rel), file=sys.stderr)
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
