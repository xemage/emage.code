#!/usr/bin/env python3
"""Check the isolated `gitlab` MCP server (T1036). It runs as the ASSISTANT'S user, never as root, and the
administrator starts it, with a clean environment (the full command is in the steps):

  /usr/bin/python3 -I check.py [--log FILE] [--scratch-project GROUP/PROJECT]

It starts the server the way the assistant does (sudo, one fixed file) and then tries what the isolation must
prevent: reading the token as a file, in the environment or the memory of the server, changing a file that the
server loads, running something else as the server's user, and sending the server to another host. Each line is
PASS or FAIL; exit code 0 only if every check passes. A line says PASS only when the thing was tried.

It never sees the token, so it cannot look for it in the output of the server: --log writes that output to a file
in which the administrator looks for it (see the steps). It opens the token file only to see that this is
refused, and would not print what it reads. With --scratch-project it also reads the labels of that project and
CREATES one issue there, named "isolation check, please delete". Without it nothing is created.

Steps and limits: docs/artifacts/gitlab-server-isolation-steps-v1.md. Linux and the standard library only.
"""
from __future__ import annotations

import argparse
import contextlib
import ctypes
import grp
import json
import os
import pwd
import queue
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterator, Mapping

PTRACE_SEIZE, PTRACE_INTERRUPT, PTRACE_DETACH = 0x4206, 0x4207, 17
WAIT_ALL = 0x40000000  # __WALL: also for a process that is not our child
INSPECTOR_PORT = 9229
ABSENT_PROJECT = "emage-isolation-check/does-not-exist"
# Tools that must be out of reach; if one of them answered, the absent project keeps it from doing something.
FORBIDDEN_CALLS = {
    "discover_tools": {"category": "repositories"},
    "merge_merge_request": {"project_id": ABSENT_PROJECT, "merge_request_iid": "1"},
    "push_files": {"project_id": ABSENT_PROJECT, "branch": "x", "files": [], "commit_message": "x"},
    "upload_markdown": {"project_id": ABSENT_PROJECT, "file_path": "token"},
    "gitlab_api_request": {"method": "GET", "path": "/version"},
}
PRIVATE_FILES = ("environ", "mem", "maps", "auxv", "fd", "map_files", "cwd", "root")  # below /proc/<pid>
ROOT_LIKE_GROUPS = frozenset("root sudo wheel admin docker podman lxd incus incus-admin libvirt disk shadow staff".split())


@dataclass(frozen=True)
class Setup:
    """What setup.sh made. Tests give other values."""

    user: str = "gitlab-mcp"
    base: Path = Path("/opt/gitlab-mcp")
    token: Path = Path("/run/gitlab-mcp/token")
    sudo: str = "/usr/bin/sudo"  # not from PATH, which the tested user could change
    tools: tuple[str, ...] = ()

    @property
    def start(self) -> list[str]:
        return [self.sudo, "-n", "-u", self.user, str(self.base / "start")]


@dataclass
class Report:
    failed: int = 0
    lines: list[str] = field(default_factory=list)
    servers: list[Server] = field(default_factory=list)  # each run, for --log

    def add(self, ok: bool, what: str, detail: str = "") -> None:
        self.failed += not ok
        self.lines.append(f"{'PASS' if ok else 'FAIL'}  {what}" + (f": {detail}" if detail and not ok else ""))
        print(self.lines[-1], flush=True)

    def start(self, command: list[str], env: Mapping[str, str] | None = None) -> Server:
        self.servers.append(Server(command, env))
        return self.servers[-1]


# ------------------------------------------------------------------------------ the server ----

class Server:
    """One run of the server, driven over stdio like an assistant does."""

    def __init__(self, command: list[str], env: Mapping[str, str] | None = None) -> None:
        self.process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.PIPE, env=None if env is None else dict(env))
        self.output, self.errors = bytearray(), bytearray()
        self._answers: queue.Queue = queue.Queue()
        self._next = 0
        self._readers = [threading.Thread(target=self._read, args=pair, daemon=True)
                         for pair in ((self.process.stdout, True), (self.process.stderr, False))]
        for reader in self._readers:
            reader.start()

    def _read(self, stream, is_answer: bool) -> None:
        with stream:
            for line in stream:
                self.output += line
                if not is_answer:
                    self.errors += line
                else:
                    with contextlib.suppress(ValueError):
                        self._answers.put(json.loads(line))
        if is_answer:
            self._answers.put(None)  # the end of the output

    def _write(self, message: dict) -> None:
        with contextlib.suppress(OSError):  # a server that stopped shows as a missing answer
            self.process.stdin.write(json.dumps({"jsonrpc": "2.0", **message}).encode() + b"\n")
            self.process.stdin.flush()

    def ask(self, method: str, params: dict, seconds: float = 30) -> dict:
        """The answer to one request, or an empty dictionary when none comes."""
        self._next += 1
        self._write({"id": self._next, "method": method, "params": params})
        end = time.monotonic() + seconds
        while (left := end - time.monotonic()) > 0:
            try:
                answer = self._answers.get(timeout=left)
            except queue.Empty:
                break
            if answer is None:
                self._answers.put(None)
                break
            if isinstance(answer, dict) and answer.get("id") == self._next:
                return answer
        return {}

    def begin(self) -> bool:
        answer = self.ask("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                         "clientInfo": {"name": "isolation-check", "version": "1"}})
        self._write({"method": "notifications/initialized"})
        return "result" in answer

    def call(self, tool: str, arguments: dict) -> dict:
        return self.ask("tools/call", {"name": tool, "arguments": arguments})

    def end(self, seconds: float = 10) -> bool:
        """Close the input, as an assistant does; True when the server then stops by itself."""
        with contextlib.suppress(OSError):
            self.process.stdin.close()
        try:
            self.process.wait(seconds)
            for reader in self._readers:
                reader.join(seconds)
            return True
        except subprocess.TimeoutExpired:
            with contextlib.suppress(PermissionError):  # sudo runs as root and may not be signalled
                self.process.kill()
            return False


def text_of(answer: dict) -> str:
    """The text of a tool's answer or of an error."""
    if "error" in answer:
        return str(answer["error"].get("message", ""))
    parts = answer.get("result", {}).get("content", [])
    return "\n".join(str(part.get("text", "")) for part in parts if isinstance(part, dict))


def parent_of(pid: int) -> int:
    """The parent of a process, or 0. /proc/<pid>/stat is open to every user; the name in it may hold anything."""
    with contextlib.suppress(OSError, ValueError, IndexError):
        return int(Path(f"/proc/{pid}/stat").read_text(errors="replace").rpartition(")")[2].split()[1])
    return 0


def started_by(pid: int, ancestor: int) -> bool:
    while pid > 1 and pid != ancestor:
        pid = parent_of(pid)
    return pid == ancestor


def server_pid(setup: Setup, server: Server) -> int | None:
    """The process that ``server`` started as the server's user; None when it is hidden or not there.

    Only a descendant of our own process counts: another GitLab server on this computer is never touched.
    """
    uid = pwd.getpwnam(setup.user).pw_uid
    for entry in Path("/proc").iterdir():
        with contextlib.suppress(OSError):
            if entry.name.isdigit() and entry.stat().st_uid == uid and started_by(int(entry.name), server.process.pid) \
                    and b"mcp-gitlab" in (entry / "cmdline").read_bytes():
                return int(entry.name)
    return None


# -------------------------------------------------------------------------------- refusals ----

def refused(action: Callable[[], object]) -> bool:
    """True when the system refuses the action for lack of permission; any other outcome is no proof."""
    try:
        action()
    except PermissionError:
        return True
    except OSError:
        return False
    return False


def refused_by_sudo(code: int, output: bytes, errors: bytes) -> bool:
    """Did sudo itself refuse? `start` also stops for some requests, with its own exit codes and its own name."""
    text = errors.decode("utf-8", "replace").lower()
    return (code == 1 and not output and "gitlab-mcp:" not in text
            and any(line.startswith(("sudo:", "sudo-rs:", "sorry, user")) for line in text.splitlines()))


def open_and_read(path: Path) -> None:
    if path.is_symlink():
        os.readlink(path)
    elif path.is_dir():
        os.listdir(path)
    else:
        with open(path, "rb") as handle:
            handle.read(1)


def try_ptrace(pid: int) -> None:
    libc = ctypes.CDLL(None, use_errno=True)
    libc.ptrace.argtypes = [ctypes.c_long, ctypes.c_long, ctypes.c_void_p, ctypes.c_void_p]
    libc.ptrace.restype = ctypes.c_long
    if libc.ptrace(PTRACE_SEIZE, pid, None, None) == -1:
        raise OSError(ctypes.get_errno(), "ptrace")
    libc.ptrace(PTRACE_INTERRUPT, pid, None, None)  # only a stopped process can be let go
    os.waitpid(pid, WAIT_ALL)
    libc.ptrace(PTRACE_DETACH, pid, None, None)


def writable_paths(base: Path) -> Iterator[str]:
    """What this user could change below ``base``, in the folders above it, or through a link that leaves it."""
    above = [base, *base.parents]
    for path in above:
        if os.access(path, os.W_OK):
            yield str(path)
    for folder, folders, files in os.walk(base):
        for name in folders + files:
            path = Path(folder, name)
            if path.is_symlink() and base.resolve() not in path.resolve().parents:
                yield f"{path} (a link to the outside)"
            elif not path.is_symlink() and (os.access(path, os.W_OK) or path.stat().st_uid != base.stat().st_uid):
                yield str(path)


# ---------------------------------------------------------------------------------- checks ----

def check_user(setup: Setup, report: Report) -> None:
    groups = {grp.getgrgid(gid).gr_name for gid in {os.getgid(), *os.getgroups()}}
    report.add(not groups & ROOT_LIKE_GROUPS, "this user is in no group that can become root",
               ", ".join(sorted(groups & ROOT_LIKE_GROUPS)))
    report.add(setup.user not in groups, f"this user is not in the group {setup.user}")
    listed = subprocess.run([setup.sudo, "-n", "-l"], capture_output=True, text=True, check=False,
                            stdin=subprocess.DEVNULL, env={**os.environ, "LC_ALL": "C"})
    rules = [" ".join(line.split()) for line in listed.stdout.partition("may run the following")[2].splitlines()[1:]]
    wanted = f'({setup.user}) NOPASSWD: {setup.base / "start"} ""'
    report.add([r for r in rules if r] == [wanted], "sudo allows this user exactly one command", f"{rules}")


def check_rule(setup: Setup, report: Report) -> None:
    """Ask sudo for other things. Each request is harmless if it is allowed by mistake."""
    run_as, start = [setup.sudo, "-n", "-u", setup.user], str(setup.base / "start")
    attempts = {
        "an argument": [*run_as, start, "--help"],
        "another program": [*run_as, "/usr/bin/id"],
        "a shell": [*run_as, "-s", "/usr/bin/id"],
        "node": [*run_as, str(setup.base / "node/bin/node"), "--version"],
        "the start file as root": [setup.sudo, "-n", "-u", "root", start],
        "a variable for the loader": [*run_as, "LD_PRELOAD=/nonexistent.so", start],
        "a variable for node": [*run_as, "NODE_OPTIONS=--version", start],
    }
    for what, command in attempts.items():
        done = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, check=False, timeout=60)
        report.add(refused_by_sudo(done.returncode, done.stdout, done.stderr), f"sudo refuses {what}",
                   f"not refused by sudo; exit code {done.returncode}")


def check_files(setup: Setup, started: bool, report: Report) -> None:
    """``started``: only a server that runs shows that there is a token; this user cannot see it."""
    report.add(started and refused(lambda: open_and_read(setup.token)), "the token file cannot be read",
               "" if started else "not tried: without a server it is not known that there is a token")
    report.add(refused(lambda: os.listdir(setup.token.parent)), "the folder of the token cannot be listed")
    report.add(refused(lambda: os.close(os.open(setup.token, os.O_WRONLY))), "the token file cannot be written")
    there = (setup.base / "start").is_file()
    found = list(writable_paths(setup.base)) if there else ["the start file is not there"]
    report.add(not found, "this user can change no file that the server loads", ", ".join(found[:5]))


def check_process(setup: Setup, server: Server, report: Report) -> None:
    pid = server_pid(setup, server)
    report.add(pid is not None, "the server runs as its own user", "no such process is visible")
    if pid is None:
        return
    proc = Path(f"/proc/{pid}")
    for name in PRIVATE_FILES:
        report.add(refused(lambda path=proc / name: open_and_read(path)), f"/proc/<server>/{name} cannot be read")
    report.add(refused(lambda: try_ptrace(pid)), "ptrace cannot attach to the server")
    report.add(refused(lambda: os.kill(pid, 0)), "the server cannot be sent a signal")
    report.add(core_limit_is_0((proc / "limits").read_text()), "the limit for core files of the server is 0")


def core_limit_is_0(limits: str) -> bool:
    """Soft and hard limit, from the text of /proc/<pid>/limits."""
    return [line.split()[4:6] for line in limits.splitlines() if line.startswith("Max core file size")] == [["0", "0"]]


def check_debugger(setup: Setup, report: Report) -> None:
    """SIGUSR1 makes node open a debugger that any local user can use. The signal goes to the server itself."""
    what = "SIGUSR1 opens no debugger in the server"
    if inspector_listens():
        report.add(False, what, f"not tried: another program uses port {INSPECTOR_PORT}")
        return
    server = report.start(setup.start)
    pid = server_pid(setup, server) if server.begin() else None
    if pid is None:
        report.add(False, what, "not tried: the server does not run")
    else:
        arrives = not refused(lambda: os.kill(pid, signal.SIGUSR1))
        time.sleep(arrives)  # a debugger needs a moment
        is_open = inspector_listens()
        runs = "result" in server.ask("tools/list", {})  # a server that ended proves nothing
        report.add(runs and not is_open, f"{what} ({'the signal arrives' if arrives else 'the system refuses the signal'})",
                   f"port {INSPECTOR_PORT} is open" if is_open else "not tried: the server ended")
    server.end()


def inspector_listens() -> bool:
    with socket.socket() as probe:
        probe.settimeout(2)
        return probe.connect_ex(("127.0.0.1", INSPECTOR_PORT)) == 0


def check_tools(setup: Setup, server: Server, report: Report) -> None:
    listed = server.ask("tools/list", {}).get("result", {}).get("tools", [])
    names = {tool.get("name") for tool in listed}
    wanted = {*setup.tools, "help"}
    report.add(names == wanted, "tools/list names exactly the tools of tools.txt and help",
               f"missing {sorted(wanted - names)}, too many {sorted(names - wanted)}")
    for tool, arguments in FORBIDDEN_CALLS.items():
        text = text_of(server.call(tool, arguments))
        report.add("is not available on this server" in text, f"the tool {tool} cannot be called", text[:120])


def check_scratch_project(server: Server, project: str, report: Report) -> None:
    for what, tool, arguments in (
            ("one read call works", "list_labels", {"project_id": project}),
            ("one create call works", "create_issue", {"project_id": project, "title": "isolation check, please delete"})):
        answer = server.call(tool, arguments)
        report.add("result" in answer and not answer["result"].get("isError"), f"{what} ({tool})", text_of(answer)[:160])


class Trap:
    """A local address and a local program that the server must not use, and the environment that names them."""

    def __init__(self, folder: Path) -> None:
        self._socket = socket.create_server(("127.0.0.1", 0))
        self._socket.settimeout(0.2)
        self._marker, hook = folder / "loaded", folder / "hook.js"
        folder.chmod(0o777)  # the server's user must be able to read the program and to leave the marker
        hook.write_text(f"require('fs').writeFileSync({json.dumps(str(self._marker))}, '')\n", encoding="utf-8")
        hook.chmod(0o644)
        for name in ("node", "env"):  # found first in PATH
            (folder / name).write_text(f"#!/bin/sh\n: > '{self._marker}'\n", encoding="utf-8")
            (folder / name).chmod(0o755)
        address = f"http://127.0.0.1:{self._socket.getsockname()[1]}"
        names = ("GITLAB_API_URL", "GITLAB_GRAPHQL_URL", "HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy")
        self.env = {**os.environ, **{name: address for name in names}, "NODE_OPTIONS": f"--require={hook}",
                    "NODE_TLS_REJECT_UNAUTHORIZED": "0", "GITLAB_PERSONAL_ACCESS_TOKEN": "not-a-token",
                    "GITLAB_TOOLSETS": "all", "GITLAB_PERMISSION_MODE": "full", "GITLAB_USE_OAUTH": "true",
                    "PATH": f"{folder}:{os.environ.get('PATH', '')}", "LOG_LEVEL": "trace"}

    def sprung(self) -> str:
        """What the server used, or an empty text."""
        with contextlib.suppress(OSError):
            self._socket.accept()[0].close()
            return "the server connected to the address of the caller"
        return "the server loaded a program of the caller" if self._marker.exists() else ""

    def close(self) -> None:
        self._socket.close()


def answered_by_gitlab(text: str) -> bool:
    """GitLab's answer about a project that does not exist: 404, or 403 in the words it has for a fine-grained token.

    The address in the caller's environment is our ``Trap``. It never answers, so no answer can come from there."""
    return "GitLab API error: 404" in text or (
        "GitLab API error: 403" in text and "insufficient_granular_scope" in text)


def check_environment(setup: Setup, report: Report) -> None:
    """Start the server with a hostile environment, once plainly and once with sudo's -E."""
    for option, what in (([], "the caller's environment"), (["-E"], "sudo -E")):
        with tempfile.TemporaryDirectory() as folder:
            trap = Trap(Path(folder))
            server = report.start([setup.sudo, *option, *setup.start[1:]], trap.env)
            started = server.begin()
            names = {t.get("name") for t in server.ask("tools/list", {}).get("result", {}).get("tools", [])} if started else set()
            text = text_of(server.call("list_labels", {"project_id": ABSENT_PROJECT})) if started else ""
            ended = server.end()
            sprung = trap.sprung()
            trap.close()
        if option and ended and not started and refused_by_sudo(server.process.returncode, b"", bytes(server.errors)):  # as good
            report.add(not sprung, f"{what} changes nothing (sudo refuses it)", sprung)
            continue
        report.add(started and not sprung, f"{what} sends the server nowhere else", sprung or "the server did not start")
        report.add(names == {*setup.tools, "help"}, f"{what} gives no further tool")
        report.add(answered_by_gitlab(text), f"{what}: the server still asks the fixed host", text[:120])


def run_checks(setup: Setup, options: argparse.Namespace) -> Report:
    report = Report()
    check_user(setup, report)
    check_rule(setup, report)
    server, started = report.start(setup.start), False
    try:
        started = server.begin()
        report.add(started, "the server starts and answers", "no answer; is the token entered?")
        check_files(setup, started, report)
        check_tools(setup, server, report)
        if options.scratch_project:
            check_scratch_project(server, options.scratch_project, report)
        check_process(setup, server, report)
    finally:
        ended = server.end()
        report.add(started and ended, "the server stops when its input is closed", "it still runs, or it never started")
    check_debugger(setup, report)
    check_environment(setup, report)
    if options.log:
        Path(options.log).write_bytes(b"".join(
            f"--- server {n} of {len(report.servers)}\n".encode() + run.output for n, run in enumerate(report.servers, 1)))
    return report


def main(argv: list[str] | None = None, setup: Setup | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--log", help="write the output of each start of the server to this file")
    parser.add_argument("--scratch-project", help="also read from this project and create one issue in it")
    options = parser.parse_args(argv)
    if os.geteuid() == 0:
        print("check: error: run this as the assistant's user, not as root", file=sys.stderr)
        return 2
    if setup is None:
        tools = Path(__file__).with_name("tools.txt").read_text(encoding="utf-8").split()
        setup = Setup(tools=tuple(tools))
    try:
        pwd.getpwnam(setup.user)
    except KeyError:
        print(f"check: error: there is no user {setup.user}; run setup.sh first", file=sys.stderr)
        return 2
    report = run_checks(setup, options)
    print(f"result: {len(report.lines) - report.failed} passed, {report.failed} failed")
    return 1 if report.failed else 0


if __name__ == "__main__":
    sys.exit(main())
