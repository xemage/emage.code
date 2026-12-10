"""T919 (plan-206, SEC-T756-02): scripts/publish-release.py fetches only with the runner's CA file.

The release job passes ``--git-ca-file "${CI_SERVER_TLS_CA_FILE}"`` (pinned in tests/functional/test_ci_hash_pins.py).
These tests hold the script to its side, with no network: git is faked, or run on a local repository only.

  1. resolve_git_ca_file refuses a missing, empty, relative, control-character, non-regular, dangling or empty path,
     and its messages never print the path;
  2. main() refuses each of those before any git call;
  3. every network git call of main() (the two fetches, the second only on a shallow clone) carries
     ``-c http.sslCAInfo=<the file> -c http.sslCAPath=<an empty directory>``, and no other git call does;
  4. the source has no other network git call (fetch, pull, push, clone, ls-remote, remote update) outside tls_git_args;
  5. each of these is proven by a mutation of the script that must then fail.

Why sslCAPath too: libcurl in the image is built ``--with-ca-path=/etc/ssl/certs`` and applies that default whenever
CURLOPT_CAPATH is unset, so http.sslCAInfo alone would still load the image's store (see tls_git_args).
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

from tests._helpers.repo import repo_root

SCRIPT = repo_root() / "scripts" / "publish-release.py"
API = "https://gitlab.invalid/api/v4"
NETWORK_SUBCOMMANDS = ("fetch", "pull", "push", "clone", "ls-remote", "remote", "submodule")


def load(source: str | None = None, name: str = "publish_release_t919") -> types.ModuleType:
    text = SCRIPT.read_text(encoding="utf-8") if source is None else source
    module = types.ModuleType(name)
    module.__file__ = str(SCRIPT)
    sys.modules[name] = module
    exec(compile(text, str(SCRIPT), "exec"), module.__dict__)  # noqa: S102 -- our own script / a mutation of it
    return module


def mutated(old: str, new: str) -> types.ModuleType:
    text = SCRIPT.read_text(encoding="utf-8")
    assert text.count(old) == 1, f"mutation anchor must occur exactly once: {old!r}"
    return load(text.replace(old, new), "publish_release_t919_mutant")


PR = load()


class _Paths(unittest.TestCase):
    """Synthetic files in a temporary directory: none is a certificate, none is read by git."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.good = self.dir / "ca.pem"
        self.good.write_text("synthetic CA placeholder\n", encoding="utf-8")
        (self.dir / "empty.pem").write_bytes(b"")
        (self.dir / "a-dir").mkdir()
        os.symlink(self.dir / "missing.pem", self.dir / "dangling.pem")
        os.symlink(self.dir / "a-dir", self.dir / "dir-link.pem")
        os.symlink(self.good, self.dir / "good-link.pem")
        os.mkfifo(self.dir / "fifo.pem")
        self.control = self.dir / "ctl\x01.pem"  # exists, so only the control-character check refuses it
        self.control.write_text("synthetic CA placeholder\n", encoding="utf-8")

    def refused(self) -> dict[str, tuple[str | None, str]]:
        """{case: (value, expected message)}."""
        d = self.dir
        return {
            "missing": (None, "--git-ca-file is required"),
            "empty value": ("", "must not be empty"),
            "control character": (str(self.control), "control character"),
            "relative path": ("ca.pem", "absolute path"),
            "no such file": (str(d / "missing.pem"), "does not exist"),
            "dangling link": (str(d / "dangling.pem"), "does not exist"),
            "directory": (str(d / "a-dir"), "regular file"),
            "link to a directory": (str(d / "dir-link.pem"), "regular file"),
            "fifo": (str(d / "fifo.pem"), "regular file"),
            "device": (os.devnull, "regular file"),
            "empty file": (str(d / "empty.pem"), "empty file"),
        }


class TestResolveGitCaFile(_Paths):
    def test_a_regular_non_empty_file_is_accepted_as_given(self):
        self.assertEqual(PR.resolve_git_ca_file(str(self.good)), str(self.good))
        self.assertEqual(PR.resolve_git_ca_file(str(self.dir / "good-link.pem")), str(self.dir / "good-link.pem"))

    def test_every_other_value_is_refused_without_printing_the_path(self):
        for case, (value, message) in self.refused().items():
            with self.subTest(case), self.assertRaisesRegex(PR.ReleasePublishError, re.escape(message)) as ctx:
                PR.resolve_git_ca_file(value)
            self.assertNotIn(str(self.dir), str(ctx.exception))

    def test_mutations_of_each_check_are_detected(self):
        """Each mutant accepts the case its check exists for, or (the empty value, which a later check also refuses)
        refuses it with another message; the real script refuses each with this check's message (above)."""
        cases = (
            ("directory", "    if not stat.S_ISREG(status.st_mode):\n", "    if False:\n"),
            ("empty file", "    if status.st_size == 0:\n", "    if False:\n"),
            ("relative path", "    if not os.path.isabs(path):\n", "    if False:\n"),
            ("empty value", "    if not path:\n", "    if False:\n"),
            ("control character", "    if CONTROL_CHARS_RE.search(path):\n        raise ReleasePublishError(\"invalid --git-ca-file",
             "    if False:\n        raise ReleasePublishError(\"invalid --git-ca-file"),
        )
        refused = self.refused()
        for case, old, new in cases:
            with self.subTest(case):
                value = refused[case][0]
                if case == "relative path":  # a relative name that resolves, so only the isabs check refuses it
                    self.addCleanup(os.chdir, os.getcwd())
                    os.chdir(self.dir)
                mutant = mutated(old, new)
                try:
                    self.assertEqual(mutant.resolve_git_ca_file(value), value)
                except mutant.ReleasePublishError as exc:  # a later check still refuses: not with this check's message
                    self.assertNotIn(refused[case][1], str(exc))


class TestMainFailsClosedBeforeAnyGitCall(_Paths):
    def run_main(self, module, extra: list[str]) -> list[list[str]]:
        calls: list[list[str]] = []
        self.opener_files: list[str] = []
        argv = ["publish-release.py", "--tag", "v1.2.3", "--api-v4-url", API, "--expected-host", "gitlab.invalid",
                "--project-id", "1", "--token-env", "T919_TOKEN", *extra]
        with mock.patch.object(sys, "argv", argv), mock.patch.dict(os.environ, {"T919_TOKEN": "t919-placeholder"}), \
                mock.patch.object(module, "OPENER", module.OPENER), \
                mock.patch.object(module, "build_api_opener", lambda path: self.opener_files.append(path)), \
                mock.patch.object(module, "run_git", lambda args: calls.append(args) or ""):
            with self.assertRaises(module.ReleasePublishError) as ctx:
                module.main()
        self.last_error = str(ctx.exception)
        return calls

    def test_each_refused_value_stops_main_before_git(self):
        for case, (value, message) in self.refused().items():
            with self.subTest(case):
                calls = self.run_main(PR, [] if value is None else ["--git-ca-file", value])
                self.assertEqual(calls, [])
                self.assertEqual(self.opener_files, [])  # T921: no API opener from a refused value
                self.assertIn(message, self.last_error)

    def test_mutation_main_without_the_check_reaches_git(self):
        mutant = mutated("    ca_file = resolve_git_ca_file(args.git_ca_file)",
                         "    ca_file = args.git_ca_file or ''")
        calls = self.run_main(mutant, [])  # with no file the mutant still fetches, then fails later on the fake git
        self.assertTrue(calls)
        self.assertTrue(any("fetch" in call for call in calls))  # T933: the config check comes first


class TestNetworkGitCallsCarryThePin(_Paths):
    def fetches(self, module, shallow: str) -> tuple[list[list[str]], list[str]]:
        """Run the fetch step with a fake git; return the calls and, per fetch, the CA directory's listing then."""
        calls: list[list[str]] = []
        listings: list[str] = []

        self.ca_dir = None

        def fake_git(args):
            calls.append(args)
            path = next((a[len("http.sslCAPath="):] for a in args if a.startswith("http.sslCAPath=")), None)
            if "fetch" in args:
                listings.append("<no CA path>" if path is None else ",".join(os.listdir(path)) or "<empty>")
                self.ca_dir = path or self.ca_dir
            return shallow if args[:1] == ["rev-parse"] else ""

        with mock.patch.object(module, "run_git", fake_git):
            module.fetch_release_refs(str(self.good))
        return calls, listings

    def test_both_fetches_carry_the_file_and_an_empty_directory(self):
        calls, listings = self.fetches(PR, "true")
        fetches = [c for c in calls if "fetch" in c]
        self.assertEqual(len(fetches), 2)
        for call in fetches:
            self.assertEqual(call[:4], ["-c", f"http.sslCAInfo={self.good}", "-c", f"http.sslCAPath={self.ca_dir}"])
            self.assertEqual(call[4], "fetch")
        self.assertEqual(fetches[0][4:], ["fetch", "--tags", "--force"])
        self.assertEqual(fetches[1][4:], ["fetch", "--unshallow", "--tags", "origin"])
        self.assertEqual(listings, ["<empty>", "<empty>"])
        self.assertFalse(Path(self.ca_dir).exists())  # removed after the fetches
        # T933: the TLS-key check (config --list -z) comes first, before any fetch; then the shallow test
        self.assertEqual([c for c in calls if "fetch" not in c],
                         [["config", "--list", "-z"], ["rev-parse", "--is-shallow-repository"]])
        self.assertEqual(calls[0], ["config", "--list", "-z"])

    def test_a_full_clone_fetches_once(self):
        calls, _ = self.fetches(PR, "false")
        self.assertEqual(len([c for c in calls if "fetch" in c]), 1)

    def test_mutations_dropping_either_option_are_detected(self):
        for name, old, new in (
                ("no CA path", '"-c", f"http.sslCAPath={tls.ca_path}", ', ""),
                ("no CA file", '"-c", f"http.sslCAInfo={tls.ca_file}", ', ""),
                ("unshallow without the pin", 'run_git(tls_git_args(tls, ["fetch", "--unshallow", "--tags", "origin"]))',
                 'run_git(["fetch", "--unshallow", "--tags", "origin"])'),
                ("first fetch without the pin", 'run_git(tls_git_args(tls, ["fetch", "--tags", "--force"]))',
                 'run_git(["fetch", "--tags", "--force"])')):
            with self.subTest(name):
                calls, _ = self.fetches(mutated(old, new), "true")
                fetches = [c for c in calls if "fetch" in c]
                self.assertFalse(all(c[:4] == ["-c", f"http.sslCAInfo={self.good}", "-c",
                                               f"http.sslCAPath={self.ca_dir}"] for c in fetches))

    def test_real_git_reads_both_options_as_configuration(self):
        """Local only: git parses the two -c options; the scheme is never https, so no TLS and no network."""
        tls = PR.GitTls(str(self.good), str(self.dir / "a-dir"))
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.dir), "GIT_CONFIG_NOSYSTEM": "1"}
        for key, wanted in (("http.sslCAInfo", str(self.good)), ("http.sslCAPath", str(self.dir / "a-dir"))):
            with self.subTest(key):
                run = subprocess.run(["git", *PR.tls_git_args(tls, ["config", "--get", key])], cwd=self.dir, env=env,
                                     capture_output=True, text=True, timeout=60, check=False)
                self.assertEqual((run.returncode, run.stdout.strip()), (0, wanted), run.stderr)


class TestUrlSpecificTlsKeysAreRefusedBeforeTheFetches(_Paths):
    """T933 (SEC-T920-04, SEC-T932-01): a URL-specific sslCAInfo / sslCAPath with another value, or an sslVerify that is
    not true, stops fetch_release_refs before the first fetch, without printing a path, URL, key or value."""

    SECRET = "t933-secret-user"

    def run_with_config(self, config: str, module=None):
        """fetch_release_refs with a fake git whose `config --list -z` answers ``config`` (NUL-separated entries)."""
        calls: list[list[str]] = []

        def fake_git(args):
            calls.append(args)
            return config if args[:1] == ["config"] else ""

        with mock.patch.object(module or PR, "run_git", fake_git):
            (module or PR).fetch_release_refs(str(self.good))
        return calls

    def refused(self, config: str, why: str, module=None) -> None:
        with self.assertRaises(PR.ReleasePublishError) as caught:
            self.run_with_config(config, module)
        text = str(caught.exception)
        self.assertIn(why, text)
        for secret in (self.SECRET, "/other-ca", "gitlab.invalid", str(self.dir), str(self.good)):
            self.assertNotIn(secret, text)

    def test_the_happy_path_and_the_runners_own_key_pass(self):
        own = f"http.https://gitlab.invalid.sslcainfo\n{self.good}\0"
        for config in ("", "user.name\nx\0", own, own + "http.sslverify\ntrue\0", "http.sslverify\0",
                       "http.https://gitlab.invalid.sslverify\ntrue\0", f"http.sslcainfo\n{self.good}\0"):
            with self.subTest(config=config):
                calls = self.run_with_config(config)
                self.assertEqual(len([c for c in calls if "fetch" in c]), 1)  # the one fetch; fake rev-parse says "": no unshallow
                self.assertEqual(calls[0], ["config", "--list", "-z"])

    def test_another_ca_file_or_directory_for_a_url_is_refused_before_any_fetch(self):
        for key, value in (("http.https://gitlab.invalid.sslcainfo", "/other-ca"),
                           (f"http.https://{self.SECRET}@gitlab.invalid.sslcainfo", "/other-ca"),
                           ("http.https://gitlab.invalid/group.sslcapath", "/other-ca"),
                           ("http.https://gitlab.invalid.sslcapath", ""),
                           ("http.https://gitlab.invalid.sslcainfo", "")):
            with self.subTest(key=key):
                self.refused(f"{key}\n{value}\0", "holds another value than the pin")
        calls: list[list[str]] = []
        with mock.patch.object(PR, "run_git", lambda a: calls.append(a) or "http.https://g.sslcainfo\n/other-ca\0"):
            self.assertRaises(PR.ReleasePublishError, PR.fetch_release_refs, str(self.good))
        self.assertEqual(calls, [["config", "--list", "-z"]])

    def test_ssl_verify_other_than_true_is_refused(self):
        for key in ("http.sslverify", "http.https://gitlab.invalid.sslverify", f"http.https://{self.SECRET}@gitlab.invalid.sslverify"):
            for value in ("false", "", "no", "0", "FALSE"):
                with self.subTest(key=key, value=value):
                    self.refused(f"{key}\n{value}\0", "is not true")

    def test_real_git_output_has_the_shape_the_check_reads(self):
        """Local only: a throwaway global config read through GIT_CONFIG_GLOBAL, never the user's."""
        cfg = self.dir / "gitconfig"
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": str(self.dir), "GIT_CONFIG_NOSYSTEM": "1",
               "GIT_CONFIG_GLOBAL": str(cfg)}
        for key, value, ok in ((f"http.https://gitlab.invalid.sslCAInfo", str(self.good), True),
                               ("http.https://gitlab.invalid.sslCAInfo", "/other-ca", False),
                               ("http.sslVerify", "false", False), ("http.https://gitlab.invalid/a?b=c.sslVerify", "false", False)):
            with self.subTest(key=key, value=value):
                cfg.write_text("", encoding="utf-8")
                subprocess.run(["git", "config", "--global", key, value], env=env, check=True, timeout=30)
                listing = subprocess.run(["git", "config", "--list", "-z"], env=env, capture_output=True, text=True,
                                         timeout=30, check=True).stdout
                if ok:
                    self.assertEqual(len([c for c in self.run_with_config(listing) if 'fetch' in c]), 1)
                else:
                    with self.assertRaises(PR.ReleasePublishError):
                        self.run_with_config(listing)

    def test_mutations_of_the_check_are_detected(self):
        bad_ca = "http.https://gitlab.invalid.sslcainfo\n/other-ca\0"
        for name, old, new, config, why in (
                ("check not called", "        refuse_url_specific_tls_keys(tls)  # T933: before the first fetch\n", "",
                 bad_ca, "holds another value"),
                ("CA value not compared", 'if value != (tls.ca_file if name.endswith("cainfo") else tls.ca_path):',
                 "if False:", bad_ca, "holds another value"),
                ("sslVerify not checked", 'and sep and value != "true"', "and False", "http.sslverify\nfalse\0",
                 "is not true"),
                ("sslVerify under a URL skipped", r'http\.(.+\.)?sslverify', r"http\.sslverify",
                 "http.https://g.sslverify\nfalse\0", "is not true")):
            with self.subTest(name):
                module = mutated(old, new)
                with self.assertRaises(AssertionError):  # the mutant no longer refuses (or no longer says why)
                    self.refused(config, why, module)


class TestNoOtherNetworkGitCall(unittest.TestCase):
    """The inventory, held by the source: the two fetches are the script's only network git calls."""

    PATTERN = re.compile(r"""run_git\(\s*\[\s*["'](%s)["']""" % "|".join(map(re.escape, NETWORK_SUBCOMMANDS)))

    def test_every_network_subcommand_goes_through_tls_git_args(self):
        source = SCRIPT.read_text(encoding="utf-8")
        self.assertEqual(self.PATTERN.findall(source), [])
        self.assertEqual(len(re.findall(r'run_git\(tls_git_args\(tls, \["fetch"', source)), 2)
        self.assertEqual(len(re.findall(r"""["'](?:%s)["']""" % "|".join(map(re.escape, NETWORK_SUBCOMMANDS)),
                                        source)), 2)

    def test_mutation_an_unpinned_fetch_is_detected(self):
        source = SCRIPT.read_text(encoding="utf-8").replace(
            'run_git(tls_git_args(tls, ["fetch", "--tags", "--force"]))', 'run_git(["fetch", "--tags", "--force"])')
        self.assertEqual(self.PATTERN.findall(source), ["fetch"])


if __name__ == "__main__":
    unittest.main()
