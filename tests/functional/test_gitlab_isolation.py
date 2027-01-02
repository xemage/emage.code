"""T1036 (plan-243) -- scripts/gitlab-isolation: the `gitlab` MCP server as its own OS user.

No root, no second user, no real token, no GitLab and no real server here. setup.sh is sourced: its functions and
its whole main run on temporary folders, with stand-ins for what needs root (``AS_ROOT_FUNCTIONS``) and for the
download. set-token runs as a program with the same stand-ins. The start file is rendered by setup.sh and run with a
stand-in for node; the check runs with a stand-in for sudo that knows the one rule, starts the server as a child like
sudo does, and keeps the caller's environment, which is worse than the real one. Without a second user the isolation
cannot hold, and the check must say so: that is tested. A refusal is tested with a process of our own that hides its
/proc files. No test looks at a process that it did not start.

No test is skipped for root, because CI runs as root. What only a machine with two users can show is listed in
docs/artifacts/gitlab-server-isolation-steps-v2.md.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import re
import shlex
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests._helpers.repo import repo_root

ROOT = repo_root()
FOLDER = ROOT / "scripts" / "gitlab-isolation"
STEPS = ROOT / "docs" / "artifacts" / "gitlab-server-isolation-steps-v2.md"
TOOLS = (FOLDER / "tools.txt").read_text(encoding="utf-8").split()
FAKE_TOKEN = "FAKE-test-token-value-0123456789"  # synthetic: not shaped like a GitLab token
ME = "stand-in-user"  # the server's user in the tests; it has our own id, and another name than root also in CI
AS_ROOT = os.geteuid() == 0

FAKE_NODE = '''#!{python}
import json, os, re, signal, socket, sys, urllib.parse
def on_signal(number, frame):
    global debugger
    debugger = socket.create_server(("127.0.0.1", PORT))
PORT = 0  # a port here: the stand-in opens a debugger on SIGUSR1, like node without --disable-sigusr1
signal.signal(signal.SIGUSR1, on_signal if PORT else signal.SIG_IGN)
if os.environ.get("SHOW"):  # never set by the start file
    sys.exit("the environment of the caller arrived")
hook = re.search(r"--require=(\\S+)", os.environ.get("NODE_OPTIONS", ""))
if hook:
    open(os.path.join(os.path.dirname(hook[1]), "loaded"), "w").close()
url = urllib.parse.urlsplit(os.environ["GITLAB_API_URL"])
if url.hostname != "gitlab.com":
    with socket.create_connection((url.hostname, url.port)): pass
denied = re.compile(os.environ.get("GITLAB_DENIED_TOOLS_REGEX", "^$"))
names = [n for n in [*os.environ.get("GITLAB_TOOLS", "push_files").split(","), "help", "discover_tools"] if not denied.search(n)]
for line in sys.stdin:
    ask = json.loads(line)
    if "id" not in ask: continue
    answer = {{"result": {{}}}}
    if ask["method"] == "tools/list": answer = {{"result": {{"tools": [{{"name": n}} for n in names]}}}}
    if ask["method"] == "tools/call":
        name = ask["params"]["name"]
        answer = ({{"result": {{"isError": True, "content": [{{"type": "text", "text": "GitLab API error: 404 Not Found"}}]}}}}
                  if name in names else {{"error": {{"message": f'Tool "{{name}}" is not available on this server'}}}})
    print(json.dumps({{"jsonrpc": "2.0", "id": ask["id"], **answer}}), flush=True)
'''
FAKE_SUDO = '''#!{python}
import os, subprocess, sys
args, start = sys.argv[1:], {start!r}
if args == ["-n", "-l"]:
    print("User x may run the following commands on y:\\n    ({user}) NOPASSWD: " + start + ' ""'); sys.exit()
if args in (["-n", "-u", {user!r}, start], ["-E", "-n", "-u", {user!r}, start]):
    sys.exit(subprocess.call([start]))  # a child, as with the real sudo
sys.exit("sudo: a password is required")
'''


def load_check():
    spec = importlib.util.spec_from_file_location("gitlab_isolation_check", FOLDER / "check.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses looks the defining module up by name
    spec.loader.exec_module(module)
    return module


C = load_check()


# What needs root, for setup.sh and set-token. Each event also says whether the sudo rule is there already.
AS_ROOT_FUNCTIONS = '''
log() { echo "$* [rule: $([ -e "${SUDOERS:-/nonexistent}" ] && echo yes || echo no)]" >> "$EVENTS"; }
id() { case "$*" in -u) echo "${WHO:-0}" ;; "-u "*) echo 1000 ;; *) echo users ;; esac; }
chown() { log "chown $*"; }
useradd() { log "useradd $*"; }
visudo() { log "visudo $1"; [ "$1" != "${VISUDO_REFUSES:-none}" ]; }
sudo() { echo "User assistant is not allowed to run sudo on host."; }
stat() { if [ "$1" = -f ]; then echo "${FILE_SYSTEM:-tmpfs}"; else echo "0 755"; fi; }
uname() { echo x86_64; }
install() {
  local args=()
  while [ "$#" -gt 0 ]; do case "$1" in -o | -g) log "install $1 $2"; shift 2 ;; *) args+=("$1"); shift ;; esac; done
  command install "${args[@]}"
}
'''


def bash(code: str, **names: str) -> subprocess.CompletedProcess:
    """Source setup.sh (its main does not run) and run ``code``; ``names`` replace its fixed values."""
    values = "".join(f"{key}={shlex.quote(value)}\n" for key, value in names.items())
    return subprocess.run(["bash", "-c", f'. "{FOLDER}/setup.sh"\n{values}{code}'],
                          capture_output=True, text=True, check=False, stdin=subprocess.DEVNULL)


class TempCase(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.tmp = Path(holder.name).resolve()
        self.base, self.run_dir = self.tmp / "opt", self.tmp / "run"
        known = mock.patch.object(C.pwd, "getpwnam", side_effect=lambda name: mock.Mock(pw_uid=os.getuid()))
        known.start()
        self.addCleanup(known.stop)

    def install(self, *changes: tuple[str, str]) -> "C.Setup":
        """What setup.sh and set-token make, with stand-ins for node and sudo; ``changes`` break the start file."""
        for folder in (self.base / "empty", self.base / "node" / "bin", self.run_dir):
            folder.mkdir(parents=True)
        done = bash('render start.in "$BASE/start"', BASE=str(self.base), RUN_DIR=str(self.run_dir))
        self.assertEqual(done.returncode, 0, done.stderr)
        text = (self.base / "start").read_text(encoding="utf-8")
        for old, new in changes:
            self.assertEqual(text.count(old), 1, old)
            text = text.replace(old, new)
        (self.run_dir / "token").write_text(FAKE_TOKEN, encoding="ascii")
        user, start = ME, str(self.base / "start")
        for path, body in ((self.base / "start", text), (self.base / "node/bin/node", FAKE_NODE.format(python=sys.executable)),
                           (self.tmp / "sudo", FAKE_SUDO.format(python=sys.executable, start=start, user=user))):
            path.write_text(body, encoding="utf-8")
            path.chmod(0o755)
        return C.Setup(user=user, base=self.base, token=self.run_dir / "token", sudo=str(self.tmp / "sudo"), tools=tuple(TOOLS))


class PinTests(unittest.TestCase):
    def test_the_tools_are_those_that_the_agents_hold(self):
        held = set()
        for path in (ROOT / "implementation/knowledge/agents").glob("*.md"):
            held |= set(re.findall(r"mcp__gitlab__(\w+)", path.read_text(encoding="utf-8")))
        self.assertEqual(set(TOOLS), held - {"discover_tools"})  # it would switch on further toolsets

    def test_the_server_is_the_version_of_servers_yaml_and_every_package_has_a_hash(self):
        manifest = json.loads((FOLDER / "package.json").read_text(encoding="utf-8"))
        version = manifest["dependencies"]["@zereight/mcp-gitlab"]
        self.assertIn(f'"@zereight/mcp-gitlab@{version}"',
                      (ROOT / "implementation/knowledge/mcp/servers.yaml").read_text(encoding="utf-8"))
        packages = json.loads((FOLDER / "package-lock.json").read_text(encoding="utf-8"))["packages"]
        self.assertEqual(packages["node_modules/@zereight/mcp-gitlab"]["version"], version)
        for name, entry in packages.items():
            if name:
                self.assertTrue(entry["integrity"].startswith("sha512-"), name)
                self.assertTrue(entry["resolved"].startswith("https://registry.npmjs.org/"), name)
                self.assertNotIn("hasInstallScript", entry, name)

    def test_node_is_the_version_of_the_ci_image(self):
        version = re.search(r"^NODE_VERSION=v(\S+)$", (FOLDER / "setup.sh").read_text(encoding="utf-8"), re.M)[1]
        self.assertEqual(version, "24.24.0")
        # The hashes of nodejs.org/dist/v24.24.0/SHASUMS256.txt, a second time by hand.
        for machine, archive in (("x86_64", "x64.tar.gz dde10a3a9dc4b3a942ecd0aef322dd9ed3ad869eebe7988cfba8101efd6ea937"),
                                 ("aarch64", "arm64.tar.gz b6f6681e3560e4d61ffbcd6686e25640624276f4b6b28015647bbeee0fb9a5a8")):
            done = bash(f"uname() {{ echo {machine}; }}; node_archive")
            self.assertEqual(done.stdout, f"node-v24.24.0-linux-{archive}\n")
        self.assertIn(f"Node {version}", (ROOT / ".gitlab-ci.yml").read_text(encoding="utf-8"))


class SetupTests(TempCase):
    def assert_refused(self, done: subprocess.CompletedProcess, text: str) -> None:
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(text, done.stderr)

    def test_bad_arguments_stop_and_are_not_repeated(self):
        for args, text in ((["--token", FAKE_TOKEN], "unknown argument"), ([], "--agent-user must be"),
                           (["--agent-user"], "needs a name"), (["--agent-user", "a b"], "--agent-user must be"),
                           (["--agent-user", "x\nALL ALL=(ALL) ALL"], "--agent-user must be"),
                           (["--agent-user", "x", "--gitlab-host", "https://h"], "--gitlab-host must be"),
                           (["--agent-user", "x", "--gitlab-host", "h'; id '"], "--gitlab-host must be")):
            with self.subTest(args=args):
                done = subprocess.run(["bash", "-c", f'. "{FOLDER}/setup.sh"; parse_args "$@"', "x", *args],
                                      capture_output=True, text=True, check=False)
                self.assert_refused(done, text)
                self.assertNotIn(FAKE_TOKEN, done.stdout + done.stderr)

    def test_it_stops_when_the_user_or_a_path_exists(self):
        free = {"SERVER_USER": "no-such-user-here", "BASE": str(self.tmp / "a"), "RUN_DIR": str(self.tmp / "b"),
                "SUDOERS": str(self.tmp / "c")}
        self.assertEqual(bash("check_nothing_exists", **free).returncode, 0)
        self.assert_refused(bash("check_nothing_exists", **{**free, "SERVER_USER": "root"}), "the user root exists")
        (self.tmp / "file").touch()
        (self.tmp / "link").symlink_to(self.tmp / "nowhere")
        for name in ("BASE", "RUN_DIR", "SUDOERS"):
            for path in ("file", "link"):
                self.assert_refused(bash("check_nothing_exists", **{**free, name: str(self.tmp / path)}), "nothing was changed")

    def test_it_stops_for_a_user_that_can_become_root(self):
        no_rule = "sudo() { echo 'User x is not allowed to run sudo on y.'; }\nid() { case $1 in -u) echo 1000 ;; *) echo 'users extra' ;; esac; }\n"
        self.assertEqual(bash(no_rule + "check_agent_user", AGENT_USER="x").returncode, 0)
        self.assert_refused(bash(no_rule + "check_agent_user", AGENT_USER="x", ROOT_LIKE_GROUPS="a extra"), "in the group extra")
        for group in ("sudo", "docker", "lxd", "admin", "disk"):
            self.assertIn(f" {group} ", bash('echo " $ROOT_LIKE_GROUPS "').stdout)
        self.assertEqual(set(bash('echo "$ROOT_LIKE_GROUPS"').stdout.split()), C.ROOT_LIKE_GROUPS)
        self.assert_refused(bash("check_agent_user", AGENT_USER="root"), "is root")
        self.assert_refused(bash("check_agent_user", AGENT_USER="no-such-user-here"), "does not exist")

    def test_only_sudos_own_sentence_counts_as_no_rule(self):
        def asked(answer: str) -> subprocess.CompletedProcess:
            (self.tmp / "answer").write_text(answer, encoding="utf-8")
            return bash(f'sudo() {{ cat "{self.tmp}/answer"; echo "sudo: unable to resolve host" >&2; }}; check_no_sudo_rule', AGENT_USER="x")

        self.assertEqual(asked("User x is not allowed to run sudo on vm-1.example.\n").returncode, 0)
        self.assertEqual(asked("User x is not allowed to run sudo on\n    a-long-name.\n").returncode, 0)  # a wrapped line
        rule = "User x may run the following commands on y:\n"
        self.assert_refused(asked(rule + "    (root) NOPASSWD: /bin/x\n"), "already has a sudo rule")
        for _ in range(5):  # longer than a pipe holds: an earlier version missed it
            self.assert_refused(asked(rule + "    (root) NOPASSWD: /bin/x\n" * 4000), "already has a sudo rule")
        for odd in ("", "sudo: error\n", "User other is not allowed to run sudo on y.\n", "Sorry, user x may not run sudo on y.\n",
                    "User x is not allowed to run sudo on y.\nUser x can do more.\n"):
            self.assert_refused(asked(odd), "does not say clearly")
        self.assert_refused(bash("sudo() { return 1; }; check_no_sudo_rule", AGENT_USER="x"), "does not say clearly")

    def sources(self, owners: str = "") -> str:
        """Every path belongs to root and only root can change it, except what ``owners`` (shell case lines) says."""
        return f'stat() {{ case "$4" in {owners} *) echo "0 755" ;; esac; }}\n'

    def test_it_stops_when_somebody_else_can_change_the_sources_or_a_folder_above(self):
        self.assertEqual(bash(self.sources() + "check_sources").returncode, 0)
        above = [str(FOLDER), *map(str, FOLDER.parents)]
        for path in (str(FOLDER / "start.in"), str(FOLDER / "check.py"), *above, "/opt"):
            for answer, text in (("1000 755", "does not belong to root"), ("0 775", "others can change"),
                                 ("0 757", "others can change"), ("0 1777", "others can change")):
                with self.subTest(path=path, answer=answer):
                    done = bash(self.sources(f'{shlex.quote(path)}) echo "{answer}" ;;') + "check_sources")
                    self.assert_refused(done, text)
        self.assert_refused(bash("stat() { return 1; }; check_sources"), "cannot be checked")

    def test_a_linked_folder_or_source_is_seen(self):
        (self.tmp / "link").symlink_to(FOLDER)
        done = subprocess.run(["bash", "-c", f'. "{self.tmp}/link/setup.sh"; echo "$HERE"'], capture_output=True, text=True, check=False)
        self.assertEqual(done.stdout.strip(), str(FOLDER.resolve()))
        copy = self.tmp / "copy"
        shutil.copytree(FOLDER, copy)
        (copy / "start.in").unlink()
        (copy / "start.in").symlink_to(FOLDER / "start.in")
        done = subprocess.run(["bash", "-c", f'. "{copy}/setup.sh"; {self.sources()} check_sources'], capture_output=True, text=True, check=False)
        self.assert_refused(done, "or is a link")

    def test_the_check_is_installed_next_to_the_server(self):
        self.assertEqual(bash("install_check", BASE=str(self.base)).returncode, 0)
        for name in ("check.py", "tools.txt"):
            self.assertEqual((self.base / "check" / name).read_bytes(), (FOLDER / name).read_bytes())

    def test_the_rule_allows_one_file_without_arguments(self):
        rule = bash("sudo_rule", AGENT_USER="agent").stdout.splitlines()
        self.assertEqual(rule[1:], ['agent ALL=(gitlab-mcp) NOPASSWD: /opt/gitlab-mcp/start ""'])
        visudo = shutil.which("visudo", path="/usr/sbin:/usr/bin")
        if visudo:
            (self.tmp / "rule").write_text("\n".join(rule) + "\n", encoding="utf-8")
            self.assertEqual(subprocess.run([visudo, "-cf", str(self.tmp / "rule")], capture_output=True, check=False).returncode, 0)

    def test_set_token_takes_no_argument_and_has_no_placeholder(self):
        done = bash(f'render set-token.in "{self.tmp}/set-token"')
        self.assertEqual(done.returncode, 0, done.stderr)
        done = subprocess.run(["bash", str(self.tmp / "set-token"), FAKE_TOKEN], capture_output=True, text=True, check=False)
        self.assert_refused(done, "no arguments are allowed")
        self.assertNotIn(FAKE_TOKEN, done.stdout + done.stderr)


class AsRootTests(TempCase):
    """The whole of setup.sh and set-token, with stand-ins for what needs root."""

    def setUp(self):
        super().setUp()
        self.events, self.rule, self.archive = self.tmp / "events", self.tmp / "rule", self.tmp / "node.tar.gz"
        self.events.touch()
        npm = ('#!/bin/sh\necho "$*" > args\n/usr/bin/env > env\nls -l "$HOME/proxy" > proxy-mode\nmkdir node_modules; : > node_modules/f\n'
               'chmod 777 node_modules; chmod 666 node_modules/f\n')
        with tarfile.open(self.archive, "w:gz") as tar:
            for name, body in (("bin/npm", npm), ("bin/node", "#!/bin/sh\n")):
                info = tarfile.TarInfo(f"node-v1/{name}")
                info.size, info.mode = len(body), 0o777  # setup.sh must take the rights of others away
                tar.addfile(info, io.BytesIO(body.encode()))

    def run_main(self, before: str = "", **names: str) -> subprocess.CompletedProcess:
        digest = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        # main sets its own PATH; here it keeps the one of the test, so that BusyBox tools are tried too
        path = 'eval "$(declare -f main | sed "s|PATH=/usr/sbin:/usr/bin:/sbin:/bin|PATH=$PATH|")"\n'
        curl = f'curl() {{ while [ "$1" != -o ]; do shift; done; cp "{self.archive}" "$2"; }}\n'
        values = {"BASE": str(self.base), "RUN_DIR": str(self.run_dir), "SUDOERS": str(self.rule), "SERVER_USER": "no-such-user-here",
                  "EVENTS": str(self.events), "NODE_SHA256_X64": digest, "TMPDIR": str(self.work()), **names}
        return bash(path + "export TMPDIR\n" + AS_ROOT_FUNCTIONS + curl + before + "main --agent-user assistant", **values)

    def work(self) -> Path:
        (self.tmp / "work").mkdir(exist_ok=True)
        return self.tmp / "work"

    def test_without_root_it_stops_before_the_first_change(self):
        """Only the user id differs between the two runs. Paths and programs are stand-ins also after the stop."""
        done = self.run_main("WHO=1000\n")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertIn("run this as root", done.stderr)
        self.assertEqual((self.events.read_text(), self.base.exists(), self.rule.exists()), ("", False, False))
        self.assertEqual(self.run_main("WHO=0\n").returncode, 0)
        self.assertTrue(self.rule.exists())

    def test_the_setup_from_start_to_end(self):
        done = self.run_main("export https_proxy=http://proxy.example GITLAB_TOKEN=x\n")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.rule.read_text().splitlines()[1], f'assistant ALL=(no-such-user-here) NOPASSWD: {self.base}/start ""')
        self.assertEqual(self.rule.stat().st_mode & 0o7777, 0o440)
        for path in (self.base, *self.base.rglob("*")):
            self.assertEqual(path.stat().st_mode & 0o022, 0, path)
            self.assertEqual(path.stat().st_mode & 0o444, 0o400 if path.name == "set-token" else 0o444, path)
        self.assertEqual((self.base / "start").stat().st_mode & 0o7777, 0o755)
        self.assertEqual((self.base / "set-token").stat().st_mode & 0o7777, 0o700)
        self.assertIn("--ignore-scripts", (self.base / "server/args").read_text().split())
        self.assertEqual((self.base / "server/args").read_text().split()[0], "ci")
        npm_environment = (self.base / "server/env").read_text()
        self.assertIn("https_proxy=http://proxy.example", npm_environment)
        self.assertNotIn("GITLAB_TOKEN", npm_environment)
        self.assertEqual(list(self.work().iterdir()), [])
        self.assertFalse(self.run_dir.exists())

    def test_the_proxy_reaches_npm_and_is_in_no_argument(self):
        proxy = "http://user:p'a$x \"s@proxy.example:3128"
        record = 'env() { printf "%s\\n" "$@" >> "$EVENTS.arguments"; command env "$@"; }\n'
        done = self.run_main(record + f"export https_proxy={shlex.quote(proxy)} NO_PROXY=localhost GITLAB_TOKEN=x\n")
        self.assertEqual(done.returncode, 0, done.stderr)
        lines = (self.base / "server/env").read_text().splitlines()
        self.assertIn(f"https_proxy={proxy}", lines)
        self.assertIn("NO_PROXY=localhost", lines)
        self.assertLessEqual({line.split("=")[0] for line in lines}, {"PATH", "HOME", "https_proxy", "NO_PROXY", "PWD", "OLDPWD", "SHLVL", "_"})
        arguments = Path(f"{self.events}.arguments").read_text() + (self.base / "server/args").read_text()
        self.assertIn("--ignore-scripts", arguments)  # the record works
        self.assertNotIn("proxy.example", arguments + done.stdout + done.stderr)
        self.assertTrue((self.base / "server/proxy-mode").read_text().startswith("-rw------- "))
        self.assertEqual(list(self.work().iterdir()), [])

    def test_the_rule_comes_last_and_everything_belongs_to_root_before(self):
        self.assertEqual(self.run_main().returncode, 0)
        events = self.events.read_text().splitlines()
        self.assertEqual([line.split()[0] for line in events], ["chown", "useradd", "visudo", "install", "install", "visudo"])
        self.assertEqual(events[0], f"chown -R root:root {self.base} [rule: no]")
        self.assertEqual([line.rsplit("[", 1)[1] for line in events], ["rule: no]"] * 5 + ["rule: yes]"])
        self.assertIn("--shell /usr/sbin/nologin", events[1])
        self.assertEqual([events[3].split()[1:3], events[4].split()[1:3]], [["-o", "root"], ["-g", "root"]])

    def test_a_setup_that_stops_leaves_no_rule_and_names_the_undo(self):
        for before, code in (("curl() { return 22; }\n", 22), ("curl() { kill -TERM $$; }\n", 143), ("curl() { kill -HUP $$; }\n", 129),
                             ("useradd() { return 9; }\n", 9), ("VISUDO_REFUSES=-cf\n", 1), ("VISUDO_REFUSES=-c\n", 1)):
            with self.subTest(before=before):
                done = self.run_main(before)
                self.assertEqual(done.returncode, code, done.stderr)
                self.assertIn('("Undo" in the steps)', done.stderr)
                self.assertFalse(self.rule.exists())
                self.assertEqual(list(self.work().iterdir()), [])
                again = self.run_main()
                self.assertEqual(again.returncode, 1)
                self.assertIn('nothing was changed. "Undo" in the steps', again.stderr)
                shutil.rmtree(self.base)

    def test_an_archive_with_another_hash_is_not_unpacked(self):
        done = self.run_main(NODE_SHA256_X64="0" * 64)
        self.assertEqual(done.returncode, 1)
        self.assertIn("does not have the pinned hash", done.stderr)
        self.assertEqual(list(self.base.iterdir()), [])  # the right hash: test_the_setup_from_start_to_end

    def set_token(self, typed: str, *flags: str, **names: str) -> subprocess.CompletedProcess:
        self.assertEqual(bash('render set-token.in "$BASE"', BASE=str(self.tmp / "set-token"), RUN_DIR=str(self.run_dir)).returncode, 0)
        script = self.tmp / "set-token"
        text, fixed = script.read_text(encoding="utf-8"), "PATH=/usr/sbin:/usr/bin:/sbin:/bin\n"
        self.assertIn(fixed, text)
        script.write_text(text.replace(fixed, ""), encoding="utf-8")  # the PATH of the test, for BusyBox
        names = {"EVENTS": str(self.events), **names}
        cat = 'cat() { if [ "$1" = /proc/sys/kernel/core_pattern ]; then echo "${CORE:-core}"; else command cat "$@"; fi; }\n'
        code = (AS_ROOT_FUNCTIONS + cat + "export -f log id chown stat install cat\n" + f"export {' '.join(names)}\n"
                + f'bash {" ".join(flags)} "{script}"')
        values = "".join(f"{key}={shlex.quote(value)}\n" for key, value in names.items())
        return subprocess.run(["bash", "-c", values + code], input=typed, capture_output=True, text=True, check=False)

    def test_the_token_file_can_be_read_by_root_and_the_server_only(self):
        for typed, flags in ((FAKE_TOKEN + "\n", []), (FAKE_TOKEN + "2", ["-x"])):  # -x: the script turns tracing off
            done = self.set_token(typed, *flags)
            self.assertEqual(done.returncode, 0, done.stderr)
            token = self.run_dir / "token"
            self.assertEqual(token.read_text(), typed.strip())
            self.assertEqual(token.stat().st_mode & 0o7777, 0o440)
            self.assertEqual(self.run_dir.stat().st_mode & 0o7777, 0o750)
            self.assertEqual([p.name for p in self.run_dir.iterdir()], ["token"])
            self.assertNotIn(FAKE_TOKEN, done.stdout + done.stderr + self.events.read_text())
        events = self.events.read_text()
        self.assertIn("install -o root", events)
        self.assertIn("install -g gitlab-mcp", events)
        self.assertRegex(events, r"chown root:gitlab-mcp \S+/\.new\.\w+ ")

    def test_set_token_stops_without_memory_root_or_a_token(self):
        for typed, names, text in ((FAKE_TOKEN, {"FILE_SYSTEM": "ext2/ext3"}, "not in memory"), (FAKE_TOKEN, {"WHO": "1000"}, "run this as root"),
                                   ("", {}, "no token was entered"), ("\n", {}, "not a token"), (f"{FAKE_TOKEN} x\n", {}, "not a token")):
            with self.subTest(text=text):
                done = self.set_token(typed, **names)
                self.assertEqual(done.returncode, 1, done.stderr)
                self.assertIn(text, done.stderr)
                self.assertNotIn(FAKE_TOKEN, done.stdout + done.stderr)
                self.assertFalse(self.run_dir.exists())

    def test_set_token_takes_up_to_4096_characters(self):
        done = self.set_token("x" * 4097 + "\n")
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("not a token", done.stderr)
        self.assertFalse(self.run_dir.exists())
        done = self.set_token("x" * 4096 + "\n")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual((self.run_dir / "token").read_text(), "x" * 4096)

    def test_set_token_names_a_dump_program_that_may_ignore_the_limit(self):
        for pattern, noted in (("core", False), ("|/usr/lib/systemd/systemd-coredump %P", False),
                               ("|/usr/share/apport/apport %p", False), ("|/opt/collector %p", True)):
            self.assertEqual("may ignore the limit" in self.set_token(FAKE_TOKEN, CORE=pattern).stderr, noted, pattern)


class StartFileTests(TempCase):
    def run_start(self, *args: str) -> subprocess.CompletedProcess:
        (self.base / "node/bin/node").write_text(
            '#!/bin/sh\n/usr/bin/env\necho "cwd $(pwd)"\necho "core $(ulimit -c) $(ulimit -H -c)"\necho "args $*"\n')
        hostile = {**os.environ, "GITLAB_API_URL": "https://evil.example/api/v4", "NODE_OPTIONS": "--require=/x",
                   "GITLAB_PERSONAL_ACCESS_TOKEN": "other", "HTTPS_PROXY": "http://evil.example", "ENV": "/x", "base": "/x"}
        return subprocess.run([str(self.base / "start"), *args], env=hostile, capture_output=True, text=True, check=False)

    def test_the_server_gets_exactly_the_fixed_environment(self):
        setup = self.install()
        done = self.run_start()
        self.assertEqual(done.returncode, 0, done.stderr)
        lines = done.stdout.splitlines()
        found = dict(line.split("=", 1) for line in lines if re.match(r"[A-Z_a-z]+=", line))
        for added_by_sh in ("PWD", "OLDPWD", "SHLVL", "_"):
            found.pop(added_by_sh, None)
        self.assertEqual(found, {
            "PATH": "/usr/bin:/bin", "HOME": "/nonexistent", "LANG": "C.UTF-8",
            "GITLAB_PERSONAL_ACCESS_TOKEN_FILE": str(setup.token), "GITLAB_API_URL": "https://gitlab.com/api/v4",
            "GITLAB_PERMISSION_MODE": "modify", "GITLAB_TOOLSETS": "ci", "GITLAB_TOOLS": ",".join(TOOLS),
            "GITLAB_DENIED_TOOLS_REGEX": "^(discover_tools|list_ci_catalog_resources|get_ci_catalog_resource)$",
            "GITLAB_DISABLE_VERSION_CHECK": "true"})
        self.assertIn(f"cwd {self.base}/empty", lines)
        self.assertIn("core 0 0", lines)
        self.assertIn(f"args --disable-sigusr1 {self.base}/server/node_modules/@zereight/mcp-gitlab/build/index.js", lines)
        self.assertNotIn(FAKE_TOKEN, done.stdout + done.stderr)

    def test_an_argument_and_a_missing_token_stop_it(self):
        self.install()
        self.assertEqual(self.run_start("--help").returncode, 64)
        (self.run_dir / "token").unlink()
        done = self.run_start()
        self.assertEqual((done.returncode, done.stdout), (78, ""))
        self.assertIn("set-token", done.stderr)


class CheckTests(TempCase):
    def checked(self, name: str, *args) -> dict:
        """{text: passed} of one check function."""
        report = C.Report()
        with contextlib.redirect_stdout(io.StringIO()):
            getattr(C, name)(*args, report)
        return {line[6:]: line.startswith("PASS") for line in report.lines}

    def failures(self, name: str, *args) -> list:
        return [text for text, passed in self.checked(name, *args).items() if not passed]

    def test_the_stand_in_passes_what_does_not_need_a_second_user(self):
        setup = self.install()
        self.assertEqual(self.failures("check_rule", setup), [])
        self.assertEqual(self.failures("check_environment", setup), [])
        server = C.Server(setup.start)
        self.assertTrue(server.begin())
        self.assertEqual(self.failures("check_tools", setup, server), [])
        self.assertTrue(server.end())

    def test_without_a_second_user_the_check_fails(self):
        setup = self.install()
        out = io.StringIO()
        with contextlib.redirect_stdout(out), mock.patch.object(C.os, "geteuid", return_value=1000):  # it refuses root
            code = C.main(["--log", str(self.tmp / "log")], setup)
        text = out.getvalue()
        self.assertEqual(code, 1)
        for needle in ("the token file cannot be read", "the folder of the token cannot be listed",
                       "the token file cannot be written", "this user can change no file", "/proc/<server>/environ",
                       "/proc/<server>/mem", "/proc/<server>/fd", "the server cannot be sent a signal"):
            self.assertRegex(text, rf"FAIL  {re.escape(needle)}", needle)
        self.assertIn("PASS  the server stops when its input is closed", text)  # the check lets go of it after ptrace
        self.assertIn("PASS  the limit for core files of the server is 0", text)
        self.assertNotIn(FAKE_TOKEN, text)
        runs = re.split(r"--- server \d of 4\n", (self.tmp / "log").read_text())
        self.assertEqual([bool(run) for run in runs], [False, True, True, True, True])  # each start of the server
        lines = len(re.findall(r"^(?:PASS|FAIL)  ", text, re.M))
        self.assertIn(f"**{lines} lines**", STEPS.read_text(encoding="utf-8"))  # sudo accepts -E here
        self.assertIn(f"**{lines - 2} lines**", STEPS.read_text(encoding="utf-8"))  # sudo refuses -E

    def as_ordinary_user(self, action) -> None:
        """Run ``action`` in a child without root's rights; root may look into every process."""
        if not AS_ROOT:
            action()
            return
        child = os.fork()
        if not child:
            try:
                os.setgroups([])
                os.setgid(65534)
                os.setuid(65534)
                action()
                os._exit(0)
            except BaseException as exc:  # noqa: BLE001 -- the child must not go on with the test run
                os.write(2, f"{exc!r}\n".encode())
                os._exit(1)
        self.assertEqual(os.waitpid(child, 0)[1], 0)

    def test_a_process_that_hides_its_files_passes_and_an_open_one_fails(self):
        self.as_ordinary_user(self.hidden_and_open)

    def hidden_and_open(self) -> None:
        setup = C.Setup(user=ME)
        private = [f"/proc/<server>/{name} cannot be read" for name in C.PRIVATE_FILES] + ["ptrace cannot attach to the server"]
        for dumpable in (0, 1):  # PR_SET_DUMPABLE: with 0 the kernel treats our own process like one of another user
            code = (f"import ctypes, sys; ctypes.CDLL(None).prctl(4, {dumpable}, 0, 0, 0)\n"
                    "sys.stdin.readline(); print('{\\\"id\\\": 1, \\\"result\\\": {}}', flush=True); sys.stdin.read()".replace("\\\\", ""))
            server = C.Server([sys.executable, "-c", code.replace('\\"', '"'), "mcp-gitlab"])
            self.assertTrue(server.begin())
            result = self.checked("check_process", setup, server)
            self.assertEqual({text: result[text] for text in private if "ptrace" not in text or not dumpable},
                             {text: not dumpable for text in private if "ptrace" not in text or not dumpable})
            self.assertFalse(result["the server cannot be sent a signal"])
            self.assertTrue(server.end())

    def test_a_refusal_counts_only_for_lack_of_permission(self):
        def fails(error: type):
            def action():
                raise error("x")
            return action
        self.assertTrue(C.refused(fails(PermissionError)))
        for error in (FileNotFoundError, ProcessLookupError, OSError):
            self.assertFalse(C.refused(fails(error)))

    def test_the_results_of_ptrace_and_of_the_signal_count(self):
        setup = self.install()
        server = C.Server(setup.start)
        self.assertTrue(server.begin())
        for name, module, text in (("try_ptrace", C, "ptrace cannot attach"), ("kill", C.os, "cannot be sent a signal")):
            for effect, passed in ((PermissionError("x"), True), (None, False), (ProcessLookupError("x"), False)):
                with mock.patch.object(module, name, side_effect=effect):
                    result = self.checked("check_process", setup, server)
                self.assertEqual([ok for line, ok in result.items() if text in line], [passed], (name, effect))
        server.end()

    def test_the_result_of_the_core_limit_counts(self):
        setup = self.install()
        server = C.Server(setup.start)
        self.assertTrue(server.begin())
        for is_0 in (True, False):
            with mock.patch.object(C, "core_limit_is_0", return_value=is_0):
                self.assertIs(self.checked("check_process", setup, server)["the limit for core files of the server is 0"], is_0)
        server.end()

    def test_the_core_limit_needs_both_values(self):
        line = "Max core file size        {}                    {}            bytes     \n"
        for soft, hard, good in ((0, 0, True), (0, "unlimited", False), (1, 1, False)):
            self.assertEqual(C.core_limit_is_0("Limit x\n" + line.format(soft, hard)), good)
        self.assertFalse(C.core_limit_is_0(""))

    def test_a_group_that_can_become_root_or_read_the_token_is_found(self):
        setup = self.install()
        for groups, failed in (({"users"}, 0), ({"users", "staff"}, 1), ({"docker"}, 1), ({setup.user}, 1)):
            with mock.patch.object(C.os, "getgroups", return_value=list(range(len(groups)))), mock.patch.object(C.os, "getgid", return_value=0), \
                    mock.patch.object(C.grp, "getgrgid", side_effect=lambda gid, names=sorted(groups): mock.Mock(gr_name=names[gid])):
                wrong = [text for text in self.failures("check_user", setup) if "group" in text]
            self.assertEqual(len(wrong), failed, groups)

    def debugger(self, setup: "C.Setup", port: int, **patches) -> dict:
        with mock.patch.object(C, "INSPECTOR_PORT", port), contextlib.ExitStack() as stack:
            for name, value in patches.items():
                stack.enter_context(mock.patch.object(C.os, name, value))
            return self.checked("check_debugger", setup)

    def test_the_debugger_line_fails_when_one_opens_and_when_nothing_was_tried(self):
        with socket.socket() as free:
            free.bind(("127.0.0.1", 0))
            port = free.getsockname()[1]
        setup = self.install()
        what = "SIGUSR1 opens no debugger in the server"
        self.assertEqual(self.debugger(setup, port), {f"{what} (the signal arrives)": True})
        sent = mock.Mock(side_effect=PermissionError("x"))
        self.assertEqual(self.debugger(setup, port, kill=sent), {f"{what} (the system refuses the signal)": True})
        self.assertEqual([call.args[1] for call in sent.call_args_list], [C.signal.SIGUSR1])
        node = self.base / "node/bin/node"
        text = node.read_text(encoding="utf-8")
        self.assertIn("PORT = 0 ", text)
        node.write_text(text.replace("PORT = 0 ", f"PORT = {port} "), encoding="utf-8")
        self.assertEqual(self.debugger(setup, port), {f"{what} (the signal arrives): port {port} is open": False})
        with socket.create_server(("127.0.0.1", 0)) as other:
            used = other.getsockname()[1]
            self.assertEqual(self.debugger(setup, used), {f"{what}: not tried: another program uses port {used}": False})
        setup.token.unlink()
        self.assertEqual(self.debugger(setup, port), {f"{what}: not tried: the server does not run": False})

    def test_a_server_that_ends_at_the_signal_proves_nothing(self):
        setup = self.install()
        node = self.base / "node/bin/node"
        text = node.read_text(encoding="utf-8")
        self.assertEqual(text.count("signal.SIG_IGN"), 1)
        node.write_text(text.replace("signal.SIG_IGN", "signal.SIG_DFL"), encoding="utf-8")  # the signal ends it
        failed = {"SIGUSR1 opens no debugger in the server (the signal arrives): not tried: the server ended": False}
        self.assertEqual(self.debugger(setup, 1), failed)

        node.write_text(text, encoding="utf-8")
        kill = os.kill

        def too_late(pid, number):  # our own stand-in ends just before the signal
            kill(pid, C.signal.SIGKILL)
            raise ProcessLookupError("x")
        self.assertEqual(self.debugger(setup, 1, kill=too_late), failed)

    def test_the_signal_goes_to_the_server_and_not_to_sudo(self):
        setup, seen = self.install(), []

        def kill(pid, number):
            seen.append(Path(f"/proc/{pid}/cmdline").read_bytes())
            raise PermissionError("x")
        self.debugger(setup, 1, kill=kill)
        self.assertEqual(len(seen), 1)
        self.assertIn(b"mcp-gitlab", seen[0])
        self.assertNotIn(setup.sudo.encode(), seen[0])  # the whole path: a folder may have sudo in its name

    def test_another_server_on_the_computer_is_not_touched(self):
        """A GitLab server that the check did not start may hold a real token."""
        setup = self.install()
        other = subprocess.Popen([sys.executable, "-c", "input()", "mcp-gitlab"], stdin=subprocess.PIPE)
        mine = C.Server(setup.start)
        try:
            self.assertTrue(mine.begin())
            self.assertEqual(C.parent_of(C.server_pid(setup, mine)), mine.process.pid)  # the child of our sudo
            mine.end()
            self.assertIsNone(C.server_pid(setup, mine))
        finally:
            other.communicate(b"\n")

    def test_a_missing_file_is_no_proof(self):
        self.assertFalse(C.refused(lambda: C.open_and_read(self.tmp / "nothing")))
        self.assertFalse(C.refused(lambda: None))

    def test_a_link_that_leaves_the_folder_is_reported(self):
        self.base.mkdir()
        (self.base / "link").symlink_to("/etc/passwd")
        self.assertIn("a link to the outside", " ".join(C.writable_paths(self.base)))

    def test_a_start_file_that_passes_the_environment_on_is_found(self):
        setup = self.install(("exec /usr/bin/env -i \\", "exec /usr/bin/env \\"))
        self.assertTrue(any("loaded a program" in text for text in self.failures("check_environment", setup)))

    def test_a_start_file_that_keeps_the_host_of_the_caller_is_found(self):
        setup = self.install(("exec /usr/bin/env -i \\", "exec /usr/bin/env -i \\"),
                             ("GITLAB_API_URL='https://gitlab.com/api/v4'", 'GITLAB_API_URL="$GITLAB_API_URL"'))
        self.assertTrue(any("connected to the address" in text for text in self.failures("check_environment", setup)))

    def test_further_tools_are_found(self):
        setup = self.install(("^(discover_tools|", "^("))
        server = C.Server(setup.start)
        server.begin()
        failed = self.failures("check_tools", setup, server)
        server.end()
        self.assertEqual(len(failed), 2, failed)
        self.assertTrue(all("discover_tools" in text for text in failed))

    def test_only_a_refusal_of_sudo_itself_counts(self):
        good = (1, b"", b"sudo: a password is required\n")
        self.assertTrue(C.refused_by_sudo(*good))
        self.assertTrue(C.refused_by_sudo(1, b"", b"Sorry, user x is not allowed to execute '/bin/x' as y on z.\n"))
        for bad in ((0, *good[1:]), (64, *good[1:]), (1, b"uid=0", good[2]), (1, b"", b""), (1, b"", b"error\n"),
                    (1, b"", good[2] + b"gitlab-mcp: no arguments are allowed\n")):
            self.assertFalse(C.refused_by_sudo(*bad), bad)

    def test_a_rule_that_lets_an_argument_through_is_found_although_start_refuses_it(self):
        setup = self.install()
        sudo = Path(setup.sudo)
        text = sudo.read_text(encoding="utf-8")
        old = 'sys.exit("sudo: a password is required")'
        self.assertEqual(text.count(old), 1)
        sudo.write_text(text.replace(old, f"start in args and sys.exit(subprocess.call(args[args.index(start):]))\n{old}"), encoding="utf-8")
        failed = self.failures("check_rule", setup)
        self.assertIn("sudo refuses an argument: not refused by sudo; exit code 64", failed)

    def test_sudo_E_passes_when_sudo_refuses_it_and_fails_when_the_server_stops_for_another_reason(self):
        setup = self.install()
        sudo = Path(setup.sudo)
        text, refuses = sudo.read_text(encoding="utf-8"), '["-E", "-n", "-u"'
        self.assertEqual(text.count(refuses), 1)
        sudo.write_text(text.replace(refuses, '["-X", "-n", "-u"'), encoding="utf-8")
        result = self.checked("check_environment", setup)
        self.assertTrue(result.pop("sudo -E changes nothing (sudo refuses it)"))
        self.assertEqual((len(result), set(result.values())), (3, {True}))
        sudo.write_text(text, encoding="utf-8")
        setup.token.unlink()
        self.assertEqual(set(self.checked("check_environment", setup).values()), {False})

    def test_the_answer_of_the_fixed_host_is_404_or_403_for_a_fine_grained_token(self):
        setup = self.install()
        node = self.base / "node/bin/node"
        text = node.read_text(encoding="utf-8")
        self.assertEqual(text.count("404 Not Found"), 1)
        for answer, failed in (("403 Forbidden {'error': 'insufficient_granular_scope'}", 0), ("403 Forbidden", 2), ("401 Unauthorized", 2)):
            node.write_text(text.replace("404 Not Found", answer), encoding="utf-8")
            self.assertEqual(len(self.failures("check_environment", setup)), failed, answer)

    def test_nothing_passes_without_an_installation_or_a_server(self):
        setup = self.install()
        setup.token.unlink()
        result = self.checked("check_files", setup, False)
        self.assertIn("the token file cannot be read: not tried: without a server it is not known that there is a token", result)
        self.assertEqual(set(result.values()), {False})
        empty = C.Setup(user=ME, base=self.tmp / "nothing", token=setup.token)
        self.assertIn("this user can change no file that the server loads: the start file is not there", self.failures("check_files", empty, True))

    def test_a_refused_token_file_proves_nothing_without_a_server(self):
        """The folder refuses this user whether or not a token is in it."""
        setup = self.install()
        with mock.patch.object(C, "open_and_read", side_effect=PermissionError("x")):
            for started in (True, False):
                result = self.checked("check_files", setup, started)
                self.assertEqual([ok for text, ok in result.items() if text.startswith("the token file cannot be read")], [started])

    def test_sudo_is_not_looked_up_in_the_path(self):
        self.assertEqual(C.Setup().sudo, "/usr/bin/sudo")

    def test_a_wide_rule_is_found(self):
        setup = self.install()
        sudo = Path(setup.sudo)
        text = sudo.read_text(encoding="utf-8")
        sudo.write_text(text.replace('sys.exit("sudo: a password is required")', "print('uid=0')"), encoding="utf-8")
        self.assertEqual(len(self.failures("check_rule", setup)), 7)
        sudo.write_text(text.replace("""+ ' ""'""", "+ ' \"\"\\n    (ALL) ALL'"), encoding="utf-8")
        self.assertTrue(any("exactly one command" in t for t in self.failures("check_user", setup)))

    def test_a_server_that_does_not_start_fails_and_does_not_hang(self):
        setup = self.install()
        setup.token.unlink()
        with contextlib.redirect_stdout(io.StringIO()) as out:
            report = C.run_checks(setup, argparse.Namespace(log=None, scratch_project=None))
        self.assertGreater(report.failed, 0)
        for text in ("the server starts and answers", "the token file cannot be read", "the server runs as its own user",
                     "the server stops when its input is closed", "SIGUSR1 opens no debugger"):
            self.assertIn(f"FAIL  {text}", out.getvalue())

    def test_root_is_refused(self):
        with mock.patch.object(C.os, "geteuid", return_value=0), contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(C.main([]), 2)
        self.assertIn("not as root", err.getvalue())


if __name__ == "__main__":
    unittest.main()
