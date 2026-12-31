#!/usr/bin/env python3
"""Merge the generated Codex MCP servers into a project's .codex/config.toml (T1007, ADR-019 D6).

    python3 -I scripts/merge-codex-toml.py --source GENERATED --dest FILE [--validate-only | --dry-run]

The file is the user's. emage.code owns one block in it, between two marker comment lines:

    # >>> emage.code MCP servers >>>
    ...
    # <<< emage.code MCP servers <<<

* No file: the block becomes the file. A file without the block: the block is appended, which is valid TOML also
  after a user's last table, because the block holds tables only. A file with the block: the block is replaced.
* Every byte outside the block stays as it is: line endings, a byte order mark, comments. The standard library
  reads TOML but does not write it, so the text is edited, not rendered from data.
* A server that the user defines outside the block, in any TOML notation, wins: our table of that name is left
  out, with a note.
* The result is parsed again and compared with what it must be: the user's own data plus our tables, nothing
  else. Invalid TOML, a broken, nested or repeated marker, or a key behind the block (TOML would add it to our
  last table) stops the run with nothing written.

``--validate-only`` does all of it except the write; install.sh runs it before the first write of a run.
Needs Python 3.11 (tomllib). Exit 0 ok, 1 refused (one ``error:`` message that names the file).
"""
from __future__ import annotations

import argparse
import os
import re
import stat
import sys
import tempfile
from pathlib import Path
from typing import Any, NamedTuple

try:
    import tomllib
except ModuleNotFoundError:
    print("error: installing for Codex needs Python 3.11 or newer (tomllib). Nothing was written.\n"
          "  Use a newer python3, or name platforms other than codex with --platform.", file=sys.stderr)
    sys.exit(1)

START = "# >>> emage.code MCP servers >>>"
END = "# <<< emage.code MCP servers <<<"
HINT = ("# The installer replaces this block. To set up one of these servers yourself, move its table out of the\n"
        "# block: a server defined outside of it is yours and is left out here.\n")
MAX_BYTES = 1 << 20
BOM = "\ufeff"
# Strings and comments of a valid TOML text, in order: the strings are matched so that a `#` inside one, a
# multi-line one above all, is not taken for a comment.
TOKENS = re.compile(r'"""(?:\\.|[^\\])*?"{3,5}'
                    r"|'''.*?'{3,5}"
                    r'|"(?:\\.|[^"\\\n])*"'
                    r"|'[^'\n]*'"
                    r"|(?P<comment>#[^\n]*)", re.S)
# Any comment line that looks like one of the markers. One that is not exactly a marker is a damaged marker:
# taking it for no marker would append a second block.
MARKER_LIKE = re.compile(r"#\s*(?:>>>|<<<)\s*emage\.code", re.I)
# The names that merge-mcp-json.py judges as well (T680); a path to a secret is not a secret.
CREDENTIAL_NAME = re.compile(r"token|key|secret|password|passwd|authorization|auth|cookie|bearer|credential", re.I)
PATH_NAME = re.compile(r"(?:^|[_.-])(?:file|path)$", re.I)


class Refused(Exception):
    """The run must stop with nothing written; the message is complete and safe to print."""


class Config(NamedTuple):
    """An existing config.toml: `before` + `block` + `after` is its text. `block` is None without markers."""
    before: str
    block: str | None
    after: str


def printable(value: object) -> str:
    """`value` for a message, by the rule of ascii_printable in install.sh: every byte outside printable ASCII
    becomes `?`, so a hostile name in the user's file cannot reach the terminal."""
    return "".join(chr(b) if 0x20 <= b <= 0x7E else "?" for b in os.fsencode(str(value)))


def parse(text: str, what: str) -> dict[str, Any]:
    """The data of `text`. Floats stay text: `nan` is not equal to itself and would fail the comparison."""
    try:
        return tomllib.loads(text.removeprefix(BOM), parse_float=str)
    except (ValueError, RecursionError) as exc:
        # The parser quotes characters and key names of the file, so its reason is untrusted too.
        raise Refused(f"{what} is not valid TOML ({printable(exc)[:300]})") from None


# --- The generated tables --------------------------------------------------------------------------------------

def generated_tables(source: Path) -> tuple[str, dict[str, str]]:
    """The generated file as (leading comments, server name -> text of its tables). Anything but
    [mcp_servers.<name>] tables is an error: only tables can be appended to a user's file, and a root key would
    become part of the user's last table."""
    text = source.read_text(encoding="utf-8")
    whole = parse(text, printable(source))
    preamble, *chunks = re.split(r"(?m)^(?=\[)", text)
    tables: dict[str, str] = {}
    for chunk in chunks:
        servers = parse(chunk, printable(source)).get("mcp_servers")
        if not isinstance(servers, dict) or [type(entry) for entry in servers.values()] != [dict]:
            raise Refused(f"internal: {printable(source)} holds something other than [mcp_servers.<name>] tables")
        name = next(iter(servers))
        tables[name] = tables.get(name, "") + chunk
    if parse(preamble, printable(source)) or set(whole) != {"mcp_servers"} or set(whole["mcp_servers"]) != set(tables):
        raise Refused(f"internal: {printable(source)} holds something other than [mcp_servers.<name>] tables")
    return preamble, tables


def render_block(preamble: str, tables: list[str], newline: str) -> str:
    body = "".join([preamble, *tables]).rstrip("\n")
    return f"{START}\n{HINT}{body}\n{END}\n".replace("\n", newline)


# --- The user's file -------------------------------------------------------------------------------------------

def read_config(dest: Path) -> str | None:
    """The text of `dest`, or None when it does not exist. The newlines are not translated."""
    try:
        info = os.lstat(dest)
    except FileNotFoundError:
        return None
    if stat.S_ISLNK(info.st_mode):
        raise Refused(f"refusing to write through a symlink: {printable(dest)}")
    if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES:
        raise Refused(f"{printable(dest)} is not a regular file of at most {MAX_BYTES} bytes")
    if not os.access(dest, os.W_OK) or not os.access(dest.parent, os.W_OK | os.X_OK):
        raise Refused(f"{printable(dest)} or its directory is not writable")
    try:
        return dest.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        raise Refused(f"{printable(dest)} is not valid TOML (not UTF-8)") from None


def find_markers(text: str, dest: Path) -> list[tuple[int, int]]:
    """(start, end) of the two marker lines, or [] when the file has none. Everything else is refused."""
    found: list[tuple[str, int, int]] = []
    for match in TOKENS.finditer(text):
        comment = match.group("comment")
        if comment is None or not MARKER_LIKE.match(comment):
            continue
        line_start = text.rfind("\n", 0, match.start()) + 1
        if text[line_start:match.start()].strip(" \t" + BOM):
            continue  # a comment behind a value, never a marker line
        line = text[line_start:match.end()].removeprefix(BOM).removesuffix("\r")
        begin = match.start() if line_start == 0 else line_start  # a byte order mark stays outside the block
        found.append((line, begin, min(match.end() + 1, len(text))))
    if not found:
        return []
    if [line for line, _, _ in found] != [START, END]:
        numbers = ", ".join(str(text.count("\n", 0, begin) + 1) for _, begin, _ in found)
        raise Refused(f"the emage.code markers in {printable(dest)} (line {numbers}) are not one pair of these lines:\n"
                      f"    {START}\n    {END}\n"
                      "  Restore the two lines, or remove the whole block, and re-run")
    return [(begin, end) for _, begin, end in found]


def split_config(text: str, dest: Path) -> Config:
    parse(text, printable(dest))
    markers = find_markers(text, dest)
    if not markers:
        return Config(text, None, "")
    (start, _), (_, end) = markers
    after = text[end:]
    # split, not splitlines: TOML ends a line at a line feed only, and a comment may hold a U+2028.
    lines = [line.strip() for line in after.split("\n")]
    first = next((line for line in lines if line and not line.startswith("#")), "[")
    if not first.startswith("["):
        raise Refused(f"{printable(dest)} has keys directly behind the emage.code block. TOML reads them as part of the "
                      "last table\n  in the block. Move them above the block and re-run")
    return Config(text[:start], text[start:end], after)


# --- The merge ------------------------------------------------------------------------------------------------

def user_servers(user: dict[str, Any], dest: Path) -> dict[str, Any]:
    servers = user.get("mcp_servers", {})
    if not isinstance(servers, dict):
        raise Refused(f"mcp_servers in {printable(dest)} is not a table")
    return servers


def join(config: Config, block: str, newline: str) -> str:
    """The new text. A new block goes to the end, behind an empty line; a missing final newline is added."""
    before = config.before
    if config.block is None and before.removeprefix(BOM):
        before += newline if before.endswith("\n") else newline * 2
    return before + block + config.after


def verify(text: str, user: dict[str, Any], ours: dict[str, Any], dest: Path) -> None:
    """`text` must hold the user's data and our tables and nothing else."""
    try:
        merged = parse(text, "the result")
    except Refused as exc:
        raise Refused(f"cannot add the emage.code servers to {printable(dest)}: {exc}.\n"
                      "  If mcp_servers is an inline table there (mcp_servers = {...}), write your servers as\n"
                      "  [mcp_servers.<name>] tables and re-run") from None
    expected = dict(user)
    if ours:
        expected["mcp_servers"] = {**user.get("mcp_servers", {}), **ours}
    if merged != expected:
        raise Refused(f"internal: the merge would change your own settings in {printable(dest)}")


def literal_credentials(servers: dict[str, Any]) -> list[str]:
    """`server.block.key` of every literal value with a credential-like name. Names only, never a value."""
    return sorted(f"{name}.{block}.{key}" for name, entry in servers.items() if isinstance(entry, dict)
                  for block in ("env", "http_headers") if isinstance(entry.get(block), dict)
                  for key, value in entry[block].items()
                  if isinstance(value, str) and value and CREDENTIAL_NAME.search(key) and not PATH_NAME.search(key))


def notes(config: Config, left_out: list[str], tables: dict[str, str], dest: Path) -> list[str]:
    lines = []
    if left_out:
        lines.append(f"{printable(dest)}: you define {printable(', '.join(left_out))} yourself; the emage.code entry of "
                     "that name is left out, and with it its pinned version, its approval mode and its tool limits; "
                     "check the command if you did not write it")
    if config.block is not None:
        old = parse(config.block, "the block")
        gone = sorted(set(old.get("mcp_servers", {})) - set(tables)) + sorted(set(old) - {"mcp_servers"})
        if gone:
            lines.append(f"{printable(dest)}: removed {printable(', '.join(gone))} from the emage.code block; emage.code "
                         "does not ship it. Your own settings belong outside the block")
    return lines


def merge(source: Path, dest: Path) -> tuple[str | None, str, list[str]]:
    """(old text or None, new text, notes)."""
    preamble, tables = generated_tables(source)
    old = read_config(dest)
    config = split_config(old, dest) if old is not None else Config("", None, "")
    user = parse(config.before + config.after, f"{printable(dest)} without the emage.code block")
    left_out = sorted(set(user_servers(user, dest)) & set(tables))
    kept = [text for name, text in tables.items() if name not in left_out]
    newline = "\r\n" if re.match(r"[^\n]*\r\n", old or "") else "\n"
    text = join(config, render_block(preamble, kept, newline), newline)
    verify(text, user, parse("".join(kept), "the block").get("mcp_servers", {}), dest)
    lines = notes(config, left_out, tables, dest)
    literal = literal_credentials(user_servers(user, dest))
    if literal:
        lines.append(f"WARNING: {printable(dest)}: {printable(', '.join(literal))} holds a literal value. If it is a "
                     "secret, remove it from the file, revoke it and name the variable in `env_vars` instead (for a header: "
                     "`env_http_headers` or `bearer_token_env_var`)")
    return old, text, lines


def is_source(source: Path, dest: Path) -> bool:
    """Whether the target's file is the generated one, reached through a bind mount. A merge would take our own
    tables for the user's and leave the source without them. A symlink is not this case: it is refused."""
    return dest.is_file() and not dest.is_symlink() and os.path.samefile(source, dest)


def atomic_write(path: Path, text: str) -> None:
    """Through a temporary file in the same directory and os.replace, with the mode of the file it replaces:
    the file may hold the user's own settings, which must never be readable by more people than before."""
    umask = os.umask(0o022) | 0o022
    os.umask(umask)
    mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else 0o666 & ~umask
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            os.fchmod(fd, mode)
            handle.write(text.encode("utf-8"))
        os.replace(tmp_name, path)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Merge the generated Codex MCP servers into .codex/config.toml.")
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--dest", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--validate-only", action="store_true", help="only report refusals; write nothing")
    mode.add_argument("--dry-run", action="store_true", help="print what would be done; write nothing")
    args = parser.parse_args(argv)
    try:
        if is_source(args.source, args.dest):
            print(f"note: {printable(args.dest)} is the generated file itself; nothing to merge.", file=sys.stderr)
            return 0
        old, text, lines = merge(args.source, args.dest)
        if args.validate_only:
            return 0
        if text != old and not args.dry_run:
            atomic_write(args.dest, text)
    except (Refused, OSError) as exc:
        reason = str(exc) if isinstance(exc, Refused) else printable(f"{type(exc).__name__}: {exc}")
        outcome = "Nothing was written" if args.validate_only else f"{printable(args.dest)} was not changed"
        print(f"error: {reason}.\n  {outcome}.", file=sys.stderr)
        return 1
    state = "already up to date" if text == old else "emage.code block written"
    print(f"{'DRY-RUN: ' if args.dry_run else ''}merge {printable(args.source)} -> {printable(args.dest)}: {state}")
    for line in lines:
        print(f"note: {line}.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
