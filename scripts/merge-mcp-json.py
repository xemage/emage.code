#!/usr/bin/env python3
"""Merge a generated MCP JSON config into an existing target MCP JSON config.

Used by `scripts/install.sh --update` for `.vscode/mcp.json` and `.mcp.json`,
which are single generated files (not directory trees) and therefore not
covered by `merge_tree_preserve_existing`/`sync_tree_into`. A plain overwrite
would silently drop any hand-added, non-generator content in the target file
(e.g. a locally-added MCP server entry or an `inputs` prompt block).

Merge algorithm (recursive, JSON-key-preserving):
  - Keys present in both `dest` and `source`, where both values are JSON
    objects: recurse.
  - Keys present in both, where at least one value is not an object (a
    scalar or array leaf, e.g. "url", "type", "args", "env"): `source` wins.
  - Keys present only in `dest`: preserved as-is.
  - Keys present only in `source`: added.

One server-level denial list is merged, not replaced (T658, SEC-T657-01), with or
without a provenance sidecar (the rule never reads one):
  - top-level `permission` (Opencode): a user string shorthand (`"allow"`) is
    kept as `{"*": "allow"}`; the user's other keys are kept in their order; each
    generated key is set to the generated value and moved to the end, because
    Opencode applies the LAST matching rule, so the generated `deny` entries must
    come after any user wildcard such as `"playwright_*": "allow"` in the same
    file. A user's own `deny`, `ask` or `allow` for other keys is untouched.

A second list is merged for the same reason (T1007): `disabledTools` of a server that both files hold
(Antigravity). The generated names come first and are always present; a tool that you denied as well stays
denied, with a note. A name that the generator retires therefore stays denied until you remove it.

One generated value yields to yours when yours is stricter (TL-T1014-01): `GITLAB_PERMISSION_MODE` of the
`gitlab` server. Your `readonly` stays, because an update must not give back a permission that you took away.
Any other value of yours (`full`, an empty one, a placeholder) is replaced by the generated one.

Notes on stderr (T672, SEC-T658-05 c, SEC-007; one line each, key names only, never a value).
Exactly these are noted; every other generator-owned value (`command`, `args`, `url`, `type` ...)
is refreshed silently, because refreshing them is what an update is for:
  - a permission key of yours that the generator owns was replaced (the generated `deny`
    entries win over a user `allow`), or your `GITLAB_PERMISSION_MODE` was;
  - your stricter `GITLAB_PERMISSION_MODE` was kept;
  - a key of yours inside a generator-owned server's `env`, `environment` or `headers` was kept, or a tool
    of yours in its `disabledTools`;
  - the top level of your file is not a JSON object, so the whole file was replaced;
  - there is no provenance sidecar, so no retired generator entry could be pruned: your servers
    that the generated config lacks are named, with a pointer to `--force-prune-keys`;
  - a retired generator server was pruned through the provenance sidecar (names only);
  - WARNING (T680, SEC-T680-01): a key of yours kept inside a generator-owned `env`, `environment` or
    `headers` block has a credential-like name (TOKEN, KEY, SECRET, PASSWORD, AUTHORIZATION) and holds a
    literal value, not a `${...}` / `$VAR` / `{env:...}` placeholder or a `!command`. The value stays in
    the file (the merge never deletes your key); the line names the key, never the value.

Writes are atomic (SEC-006): the merged file is written next to the destination and moved over
it with os.replace, so an interrupt leaves the old file or the new one, never a half-written
one. The provenance sidecar is replaced after the destination (a crash in between is repaired
by the next run, which prunes again from the older sidecar). `--validate-only` checks that the
destination (and its sidecar) parse as JSON and writes nothing; install.sh runs it before the
first write so a broken config is refused up front instead of after the platform tree was
replaced.

This script never reads or interpolates real environment variable values —
it only moves JSON data between the two files. Placeholder strings such as
`${env:VAR}` / `${input:...}` are left untouched.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path
from typing import Any

# The `env` / `headers` objects of a server entry: user-added keys inside them are kept, which is
# the documented merge design, but the user is told their names (SEC-007).
KEPT_KEY_PARENTS = frozenset({"env", "environment", "headers"})
# The per-server list of denied tools (Antigravity); see merge_denied_tools.
DENIED_TOOLS = "disabledTools"
# (server, key in its env block) -> the values its server accepts, strictest first; see merge_ordered_setting.
STRICTEST_FIRST = {("gitlab", "GITLAB_PERMISSION_MODE"): ("readonly", "modify", "full")}
# T680 (SEC-T680-01, -07, -08): a kept key with a credential-like name and a literal value is warned about.
CREDENTIAL_NAME = re.compile(r"token|key|secret|password|passwd|authorization|auth|cookie|bearer|credential",
                             re.IGNORECASE)
# A value is a placeholder only when the WHOLE value is one: an optional single-word prefix (`Bearer `) and a
# `${NAME}`, `$NAME` or `{env:NAME}` reference. No `:-default` text, no text around it: `${VAR:-glpat-xxx}`,
# `pa$word` and `ab$cd` are literals. A bare `$NAME`-shaped secret cannot be told from a reference.
PLACEHOLDER = re.compile(r"(?:[A-Za-z]+ )?(?:\$\{[A-Za-z_][A-Za-z0-9_]*\}|\$[A-Za-z_][A-Za-z0-9_]*"
                         r"|\{env:[A-Za-z_][A-Za-z0-9_]*\})")
# Only the first CLASSIFY_LIMIT characters are classified; a longer value is a literal (SEC-T680-08).
CLASSIFY_LIMIT = 4096
# A name whose last segment is FILE or PATH holds a path, not a secret (`GITLAB_PERSONAL_ACCESS_TOKEN_FILE`).
PATH_NAME = re.compile(r"(?:^|[_.-])(?:file|path)$", re.IGNORECASE)


def holds_literal_credential(key: str, value: Any) -> bool:
    """True for a credential-named key whose value is a non-empty string that is neither one placeholder
    reference nor a `!command` (a value that starts with `!`)."""
    if not (CREDENTIAL_NAME.search(key) and isinstance(value, str) and value != "" and not value.startswith("!")):
        return False
    return len(value) > CLASSIFY_LIMIT or PLACEHOLDER.fullmatch(value) is None


def format_names(names: Any) -> str:
    """The ONE place that turns key and server names into the text of a note (T680, SEC-T680-05).
    Names only, never values; sorted and de-duplicated; every name goes through printable() (T682 N-1), so
    an ESC, a newline or a bidi control in a name from the user's file never reaches the terminal."""
    return ", ".join(printable(name) for name in sorted(set(names)))


# The reference forms the generator writes (sync.mjs `emitMcp*`), per wrapper key (SEC-T724-01): an
# entry that holds another form, such as `{env:X}` in a client that does not expand it, reads as edited.
# An optional one-word prefix comes from a `wrap` (`Bearer {VAR}`). `mcpServers` is shared by Claude Code
# (`${NAME}`, and `${NAME:-}` for an optional variable) and Cline (`${env:NAME}`); `_ref_for` picks one
# of the two from the generated source and accepts either only when the source shows neither.
_NAME = r"[A-Za-z_][A-Za-z0-9_]*"
_PREFIX = r"(?:[A-Za-z]+ )?"
CLAUDE_CODE_REF = re.compile(_PREFIX + r"\$\{" + _NAME + r"(?::-)?\}")
ENV_COLON_REF = re.compile(_PREFIX + r"\$\{env:" + _NAME + r"\}")  # VS Code (`servers`) and Cline
OPENCODE_REF = re.compile(_PREFIX + r"\{env:" + _NAME + r"\}")  # QA-T707-01: no `$`
EITHER_MCPSERVERS_REF = re.compile(f"(?:{CLAUDE_CODE_REF.pattern})|(?:{ENV_COLON_REF.pattern})")
GENERATED_REF_BY_WRAPPER = {"servers": ENV_COLON_REF, "mcp": OPENCODE_REF}
# TD-T724-01: the literal values the generator has written into a server entry (servers.yaml plain values),
# keyed by server, then by `url` or by the key inside `env` / `environment` / `headers`. Kept after a server
# is retired from servers.yaml, so its unedited old entry is pruned without the "differs" note.
# test_merge_mcp_json_guards checks that every literal in the shipped generated configs is listed here.
GENERATED_LITERALS: dict[str, dict[str, str]] = {
    "gitlab": {"GITLAB_PERMISSION_MODE": "modify"},
    "context7": {"url": "https://mcp.context7.com/mcp"},
    "hf-mcp-server": {"url": "https://huggingface.co/mcp?login"},
}


def _ref_for(wrapper: str, source_data: Any) -> re.Pattern:
    """The reference form the generator writes under `wrapper`, judged for `mcpServers` from the generated
    source: a `${env:` reference there means Cline, any other `${` reference means Claude Code."""
    if wrapper in GENERATED_REF_BY_WRAPPER:
        return GENERATED_REF_BY_WRAPPER[wrapper]
    servers = source_data.get(wrapper) if isinstance(source_data, dict) else None
    text = json.dumps(servers) if isinstance(servers, dict) else ""
    cline, claude_code = "${env:" in text, re.search(r"\$\{(?!env:)", text) is not None
    if cline != claude_code:
        return ENV_COLON_REF if cline else CLAUDE_CODE_REF
    return EITHER_MCPSERVERS_REF


def _entry_values(entry: dict) -> list[tuple[str, Any]] | None:
    """(`url` or the key inside a kept-key block, value) for each value judged; None for a block that is
    not an object."""
    # `serverUrl` is Antigravity's name for the same field; it is judged as `url`.
    values = [("url", entry[key]) for key in ("url", "serverUrl") if key in entry]
    for parent in sorted(KEPT_KEY_PARENTS):
        block = entry.get(parent)
        if isinstance(block, dict):
            values.extend(block.items())
        elif parent in entry:
            return None
    return values


def differs_from_generated(name: str, entry: Any, ref: re.Pattern = EITHER_MCPSERVERS_REF) -> bool:
    """Whether a retired server entry looks hand-edited (SEC-T680-09). The old generated entry is not
    available, so this judges by what a generated entry never holds: a `url`, header or env value that is
    neither one reference of the form `ref` (optionally after a one-word prefix) nor the literal the generator
    wrote for that server and key (`GENERATED_LITERALS`), or a non-object entry or block."""
    values = _entry_values(entry) if isinstance(entry, dict) else None
    if values is None:
        return True
    literals = GENERATED_LITERALS.get(name, {})
    return any(not isinstance(v, str) or (ref.fullmatch(v) is None and literals.get(k) != v) for k, v in values)


def merge_permission(dest_value: Any, source_value: Any, notes: list[tuple[str, str]] | None = None) -> Any:
    """Opencode top-level `permission`: keep the user's rules, put generated rules last.

    A user rule for a generator-owned key with a different value is replaced; its key is
    appended to `notes` (SEC-T658-05 c)."""
    if not isinstance(source_value, dict):
        return source_value
    if isinstance(dest_value, str):
        dest_value = {"*": dest_value}
    if not isinstance(dest_value, dict):
        return source_value
    if notes is not None:
        notes.extend(
            ("replaced", f"permission.{key}") for key, value in source_value.items()
            if key in dest_value and dest_value[key] != value
        )
    merged = {key: value for key, value in dest_value.items() if key not in source_value}
    merged.update(source_value)
    return merged


def merge_denied_tools(path: tuple[str, ...], dest: list, source: list, notes: list[tuple[str, str]] | None) -> list:
    """`disabledTools` of a server: the generated names, then the user's own. Letting the source win, as for
    every other list, would silently allow a tool again that the user had denied."""
    own = [tool for tool in dest if tool not in source]
    if notes is not None:
        notes.extend(("kept", f"{'.'.join(path)}.{tool}") for tool in own if isinstance(tool, str))
    return source + own


def is_ordered_setting(path: tuple[str, ...]) -> bool:
    return len(path) == 4 and path[2] in KEPT_KEY_PARENTS and (path[1], path[3]) in STRICTEST_FIRST


def merge_ordered_setting(path: tuple[str, ...], dest: Any, source: Any, notes: list[tuple[str, str]] | None) -> Any:
    """A setting of STRICTEST_FIRST: your value when it is stricter than the generated one, else the generated one.
    A value that is not in the list, spelled differently included, is not known to be stricter and is replaced."""
    order = STRICTEST_FIRST[(path[1], path[3])]
    stricter = dest in order and source in order and order.index(dest) < order.index(source)
    if notes is not None and dest != source:
        notes.append(("stricter" if stricter else "replaced", ".".join(path)))
    return dest if stricter else source


def _note_kept_keys(path: tuple[str, ...], dest: dict, source: dict, notes: list[tuple[str, str]] | None) -> None:
    """SEC-007: a user key kept inside a generator-owned server's env/headers goes into `notes`."""
    if notes is None or not path or path[-1] not in KEPT_KEY_PARENTS or len(path) < 3:
        return
    for key, value in dest.items():
        if key in source:
            continue
        notes.append(("kept", f"{'.'.join(path)}.{key}"))
        if holds_literal_credential(key, value):
            kind = "literal_path" if PATH_NAME.search(key) else "literal"
            notes.append((kind, f"{'.'.join(path)}.{key}"))


def merge_json(dest: Any, source: Any, notes: list[tuple[str, str]] | None = None,
               _path: tuple[str, ...] = ()) -> Any:
    """Recursively merge `source` into `dest`, per the module-level algorithm.

    `notes` (optional) collects (kind, name) pairs, kind "replaced", "kept" or "stricter", for user content
    the merge replaced or kept in a generator-owned place; it never holds a value, only names.
    `_path` is the recursion's key path; the top level is the empty path (T677: it replaces `_top`)."""
    if not isinstance(dest, dict) or not isinstance(source, dict):
        return source

    merged: dict[str, Any] = dict(dest)
    for key, source_value in source.items():
        if key == "permission" and not _path and key in merged:
            merged[key] = merge_permission(merged[key], source_value, notes)
        elif key in merged and isinstance(merged[key], dict) and isinstance(source_value, dict):
            _note_kept_keys(_path + (key,), merged[key], source_value, notes)
            merged[key] = merge_json(merged[key], source_value, notes=notes, _path=_path + (key,))
        elif (key == DENIED_TOOLS and len(_path) == 2 and isinstance(merged.get(key), list)
              and isinstance(source_value, list)):
            merged[key] = merge_denied_tools(_path + (key,), merged[key], source_value, notes)
        elif key in merged and is_ordered_setting(_path + (key,)):
            merged[key] = merge_ordered_setting(_path + (key,), merged[key], source_value, notes)
        else:
            merged[key] = source_value
    return merged


def prune_names_recursive(merged_node: Any, source_node: Any, names: set[str]) -> None:
    """Recursively prune `names` from `merged_node` wherever they are dest-only.

    Walks `merged_node`/`source_node` in parallel at every dict level (not
    only the top level), since every platform nests server names one level
    inside a per-format wrapper key (`servers`/`mcpServers`/`mcp`). A key is
    pruned at a given path only if it is present in `merged_node` at that
    path and absent from `source_node` at that same path.
    """
    if not isinstance(merged_node, dict):
        return

    source_dict = source_node if isinstance(source_node, dict) else {}

    for name in names:
        if name in merged_node and name not in source_dict:
            del merged_node[name]

    for key, value in list(merged_node.items()):
        if isinstance(value, dict):
            prune_names_recursive(value, source_dict.get(key), names)


def check_prune_names_recursive(merged_node: Any, source_node: Any, names: set[str], found: set[str]) -> None:
    """Check-only counterpart to `prune_names_recursive`.

    Populates `found` with every name in `names` that matches at least one
    path anywhere in `merged_node` where it would actually be pruned (present
    in `merged_node` at that path, absent from `source_node` at that same
    path). Performs no deletion.
    """
    if not isinstance(merged_node, dict):
        return

    source_dict = source_node if isinstance(source_node, dict) else {}

    for name in names:
        if name in merged_node and name not in source_dict:
            found.add(name)

    for key, value in merged_node.items():
        if isinstance(value, dict):
            check_prune_names_recursive(value, source_dict.get(key), names, found)


class InvalidJson(Exception):
    """A config file that cannot be read as JSON; the message names the file (one line)."""


def _reject_constant(name: str) -> Any:
    """json.load accepts NaN, Infinity and -Infinity by default; no config file may hold them."""
    raise ValueError(f"the constant {name} is not valid JSON")


def load_json(path: Path) -> Any:
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f, parse_constant=_reject_constant)
    # JSONDecodeError and UnicodeDecodeError are ValueErrors; a deeply nested file is a RecursionError
    except (ValueError, OSError, RecursionError) as exc:
        reason = " ".join(str(exc).split())
        raise InvalidJson(
            f"merge-mcp-json: {path} is not valid JSON ({reason}); nothing was written. "
            f"Fix or remove the file and re-run."
        ) from exc


def load_sidecar_keys(path: Path) -> set[str]:
    """The `generatorOwnedKeys` of a provenance sidecar; a sidecar of another shape is refused."""
    data = load_json(path)
    keys = data.get("generatorOwnedKeys", []) if isinstance(data, dict) else None
    if not isinstance(keys, list) or not all(isinstance(key, str) for key in keys):
        raise InvalidJson(
            f"merge-mcp-json: {path} is not a provenance sidecar (a JSON object whose "
            f"generatorOwnedKeys is a list of names); nothing was written. Fix or remove the file and re-run."
        )
    return set(keys)


def atomic_write_text(path: Path, text: str) -> None:
    """Write `text` to `path` through a random-named temp file in the same directory and os.replace.

    The temp file is created 0600 by mkstemp and given the mode of the file it replaces (0666 minus
    the umask for a new file) BEFORE any content is written, so the content is never readable by
    anyone who could not read the old file (SEC-T672-01). The temp file is removed on any failure."""
    try:
        mode = stat.S_IMODE(path.stat().st_mode)
    except FileNotFoundError:
        umask = os.umask(0)
        os.umask(umask)
        mode = 0o666 & ~umask
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            os.fchmod(handle.fileno(), mode)
            handle.write(text)
        os.replace(tmp_name, path)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise


def printable(name: str) -> str:
    """`name` for a terminal: as is when every character is printable, else its ascii() escape.

    The names come from the user's own file (or from --force-prune-keys), which may be a third-party
    project file: an ESC, a newline or a bidi control in a key must not reach the terminal (T682 N-1)."""
    return name if name.isprintable() else ascii(name)


def print_notes(dest: Path, notes: list[tuple[str, str]]) -> None:
    """One stderr line per kind: which user content was replaced / kept (names, never values)."""
    if ("top", "level") in notes:
        print(f"merge-mcp-json: note: {dest}: the top level of your file is not a JSON object, so the whole "
              f"file was replaced by the generated config", file=sys.stderr)
    for kind, text in (("replaced", "replaced your value for"), ("kept", "kept your key"),
                       ("stricter", "kept your stricter value for"),
                       ("pruned", "pruned the retired generator server")):
        names = [name for note_kind, name in notes if note_kind == kind]
        if names:
            print(f"merge-mcp-json: note: {dest}: {text} {format_names(names)}", file=sys.stderr)
    differing = [name for note_kind, name in notes if note_kind == "pruned_differs"]
    if differing:
        print(f"merge-mcp-json: note: {dest}: {format_names(differing)} differs from the generated entry; its old "
              f"content is not kept (copy the entry to another name and re-add it)", file=sys.stderr)
    for name in sorted({name for note_kind, name in notes if note_kind == "literal"}):
        print(f"merge-mcp-json: WARNING: {dest}: {format_names([name])} holds a literal value; remove it from "
              f"the file and revoke the token", file=sys.stderr)
    for name in sorted({name for note_kind, name in notes if note_kind == "literal_path"}):
        print(f"merge-mcp-json: note: {dest}: {format_names([name])} holds a literal path; fine, but it is read "
              f"by the server only if the token variable is empty", file=sys.stderr)


def render_json(data: Any) -> str:
    return json.dumps(data, indent=2) + "\n"


# The keys under which every platform lists its servers (`servers`, `mcpServers`, `mcp`).
SERVER_WRAPPERS = ("mcpServers", "servers", "mcp")


def server_names(data: Any) -> set[str]:
    """Names of the servers a config lists under any of the wrapper keys."""
    names: set[str] = set()
    if isinstance(data, dict):
        for wrapper in SERVER_WRAPPERS:
            if isinstance(data.get(wrapper), dict):
                names.update(data[wrapper])
    return names


def dest_only_servers(dest_data: Any, source_data: Any) -> list[str]:
    """Names of the servers `dest_data` lists that the generated `source_data` does not (sorted)."""
    names: set[str] = set()
    if isinstance(dest_data, dict) and isinstance(source_data, dict):
        for wrapper in SERVER_WRAPPERS:
            dest_servers, source_servers = dest_data.get(wrapper), source_data.get(wrapper)
            if isinstance(dest_servers, dict) and isinstance(source_servers, dict):
                names.update(name for name in dest_servers if name not in source_servers)
    return sorted(names)


def main() -> int:
    """Run the merge; an I/O or recursion failure is one line, never a traceback (SEC-T672-07)."""
    try:
        return _main()
    except (OSError, RecursionError) as exc:
        reason = " ".join(f"{type(exc).__name__}: {exc}".split())
        print(f"merge-mcp-json: failed ({reason}); every file is either unchanged or fully replaced, "
              f"never partly written.", file=sys.stderr)
        return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=None, help="Generated JSON file (wins on conflict)")
    parser.add_argument("--dest", type=Path, required=True, help="Existing target JSON file to merge into")
    parser.add_argument("-n", "--dry-run", action="store_true")
    parser.add_argument("--old-sidecar", type=Path, default=None,
                         help="Dest-side provenance sidecar (read before merge; missing = bootstrap)")
    parser.add_argument("--new-sidecar", type=Path, default=None,
                         help="Source-side provenance sidecar (must be paired with --old-sidecar)")
    parser.add_argument("--validate-only", action="store_true",
                         help="Only check that --dest (and --old-sidecar, if it exists) parse as JSON; write nothing")
    parser.add_argument("--force-prune-keys", type=str, default=None,
                         help="Comma-separated dest-only key names to prune exactly once, explicitly")
    return parser


def refuse_bad_paths(args: argparse.Namespace) -> int | None:
    """The pre-merge path checks; returns 1 after printing the refusal, None when every check passes."""
    # SEC-001 (T636): never write through a symlink, whatever it points at. The
    # sidecar is written too, so it is held to the same rule.
    for written in (args.dest, args.old_sidecar):
        if written is not None and written.is_symlink():
            print(f"merge-mcp-json: refusing to write through a symlink: {written}", file=sys.stderr)
            return 1
    if not args.dest.is_file():
        print(f"merge-mcp-json: dest does not exist, nothing to merge: {args.dest}", file=sys.stderr)
        return 1
    if not args.source.is_file():
        print(f"merge-mcp-json: missing source file {args.source}", file=sys.stderr)
        return 1
    if bool(args.old_sidecar) != bool(args.new_sidecar):
        print("merge-mcp-json: --old-sidecar and --new-sidecar must be given together", file=sys.stderr)
        return 1
    return None


def prune_retired_servers(merged: Any, source_data: Any, retired: set[str], notes: list[tuple[str, str]]) -> None:
    """Prune the servers a previous release generated and this one retired; note each, and each that differs."""
    before = server_names(merged)
    old_entries = [(wrapper, name, entry) for wrapper in SERVER_WRAPPERS if isinstance(merged.get(wrapper), dict)
                   for name, entry in merged[wrapper].items() if name in retired]
    prune_names_recursive(merged, source_data, retired)
    pruned = sorted(before - server_names(merged))
    notes.extend(("pruned", name) for name in pruned)
    differing = {name for wrapper, name, entry in old_entries
                 if name in pruned and differs_from_generated(name, entry, _ref_for(wrapper, source_data))}
    notes.extend(("pruned_differs", name) for name in sorted(differing))


def force_prune(merged: Any, source_data: Any, force_prune_keys: str) -> int | None:
    """--force-prune-keys: prune the named dest-only keys; returns 1 when one is not dest-only, else None."""
    force_prune_names = {n.strip() for n in force_prune_keys.split(",") if n.strip()}

    found: set[str] = set()
    check_prune_names_recursive(merged, source_data, force_prune_names, found)
    missing = force_prune_names - found
    if missing:
        offenders = format_names(missing)
        print(f"merge-mcp-json: --force-prune-keys named '{offenders}', which is not a dest-only key "
              f"(missing, or still present in source) — refusing to proceed", file=sys.stderr)
        return 1

    prune_names_recursive(merged, source_data, force_prune_names)
    return None


def report_and_write(args: argparse.Namespace, rendered: str, notes: list[tuple[str, str]],
                     bootstrap_kept: list[str]) -> None:
    """Print the merge line and the notes, then (unless --dry-run) write the destination, then the sidecar."""
    prefix = "DRY-RUN: " if args.dry_run else ""
    print(f"{prefix}merge {args.source} -> {args.dest}")
    print_notes(args.dest, notes)
    if bootstrap_kept:
        print(f"merge-mcp-json: note: {args.dest}: there is no provenance sidecar at {args.old_sidecar}, so no "
              f"retired generator entry could be pruned; kept your server(s) {format_names(bootstrap_kept)}, which "
              f"the generated config does not contain. If one is a retired generator entry, remove it by hand "
              f"or run scripts/merge-mcp-json.py with --force-prune-keys <name>.", file=sys.stderr)
    if not args.dry_run:
        # Sidecar text is read before the first write; destination first, sidecar second (SEC-006).
        sidecar_text = (args.new_sidecar.read_text(encoding="utf-8")
                        if args.new_sidecar and args.old_sidecar else None)
        atomic_write_text(args.dest, rendered)
        if sidecar_text is not None:
            atomic_write_text(args.old_sidecar, sidecar_text)


def _main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.validate_only:
        return validate_only(args)
    if args.source is None:
        parser.error("--source is required unless --validate-only is given")

    refused = refuse_bad_paths(args)
    if refused is not None:
        return refused

    notes: list[tuple[str, str]] = []
    try:
        dest_data = load_json(args.dest)
        source_data = load_json(args.source)
        if not isinstance(dest_data, dict):
            notes.append(("top", "level"))
        merged = merge_json(dest_data, source_data, notes=notes)
        use_sidecars = bool(args.old_sidecar and args.new_sidecar and args.old_sidecar.is_file())
        old_keys = load_sidecar_keys(args.old_sidecar) if use_sidecars else set()
        new_keys = load_sidecar_keys(args.new_sidecar) if use_sidecars else set()
    except InvalidJson as exc:
        print(exc, file=sys.stderr)
        return 1

    if use_sidecars:
        prune_retired_servers(merged, source_data, old_keys - new_keys, notes)

    if args.force_prune_keys:
        refused = force_prune(merged, source_data, args.force_prune_keys)
        if refused is not None:
            return refused

    rendered = render_json(merged)

    bootstrap_kept = (dest_only_servers(dest_data, source_data)
                      if args.old_sidecar and not args.old_sidecar.is_file() else [])
    report_and_write(args, rendered, notes, bootstrap_kept)
    return 0


def validate_only(args: argparse.Namespace) -> int:
    """--validate-only: exit 1 with one line naming the file when --dest or --old-sidecar is not JSON
    or cannot be replaced (file or directory not writable)."""
    try:
        load_json(args.dest)
        if args.old_sidecar is not None and args.old_sidecar.is_file():
            load_sidecar_keys(args.old_sidecar)
    except InvalidJson as exc:
        print(exc, file=sys.stderr)
        return 1
    # The merge replaces files through a temp file in their directory: it needs the directory and the
    # files to be writable. Better a one-line refusal now than a failure after the tree was replaced.
    for path in (args.dest, args.old_sidecar):
        if path is None or not path.exists():
            continue
        if not os.access(path, os.W_OK) or not os.access(path.parent, os.W_OK | os.X_OK):
            print(f"merge-mcp-json: {path} or its directory is not writable; nothing was written. "
                  f"Fix the permissions and re-run.", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
