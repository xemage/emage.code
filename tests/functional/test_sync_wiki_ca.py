"""T927 (TD-T923-02, SEC-T922-01, SEC-T922-02): the wiki API calls of scripts/sync-wiki.py trust only the CA file.

Proven without network (127.0.0.1 only), with the synthetic chain of test_publish_release_api_ca (generated at test
time by the openssl CLI; with CI set a missing CLI FAILS, outside CI those tests skip):
  1. the context holds exactly the file's certificates, also with SSL_CERT_FILE/SSL_CERT_DIR set, and keeps
     CERT_REQUIRED, hostname checking and VERIFY_X509_PARTIAL_CHAIN;
  2. a local TLS server is accepted with the right CA, refused with an unrelated CA (also when SSL_CERT_FILE and
     SSL_CERT_DIR name the synthetic root), refused for another host name, and a redirect over TLS is refused;
  3. no file, a bad file, and OPENSSL_CONF/OPENSSL_CONF_INCLUDE refuse before any call, without printing the path or
     the value; so do a bad CI_API_V4_URL, CI_PROJECT_ID or host pin (SEC-T928-01, checked first); the opener refuses
     plain http, and the module's opener refuses every call until main() builds it;
  4. the sync-wiki checks stay equivalent to those of scripts/publish-release.py (duplicated on purpose: that script
     runs under python3 -I and imports nothing from scripts/): normalised AST bodies and shared tables (SEC-T928-02);
  5. the wiki-sync job passes the runner's CA file under -I; every local-server test bypasses a developer's proxy.
"""
from __future__ import annotations

import ast
import copy
import http.server
import importlib.util
import io
import os
import re
import ssl
import subprocess
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

import yaml

from tests._helpers.loopback import LOOPBACK_NO_PROXY, bypass_proxies_for_loopback
from tests._helpers.repo import repo_root
from tests.functional.test_ci_hash_pins import WIKI_SYNC_COMMAND  # SEC-T928-05: one pinned line, host gitlab.com
from tests.functional.test_publish_release import synthetic_ca_file
from tests.functional.test_publish_release_api_ca import PR, _ders, _Server, _WithPki

SCRIPT = repo_root() / "scripts" / "sync-wiki.py"
CI = repo_root() / ".gitlab-ci.yml"
FAKE_TOKEN = "t927-fake-wiki-token"
OPENSSL_SECRET = "/t927-openssl-conf-value"
SECRET_USER = "t927-userinfo-secret"
TOKEN_MARK = "t927-fake-wiki-token-value"
HEADER_MARK = "t930-response-header-value"
BAD_TOKENS = {"ends in LF": f"{TOKEN_MARK}\n", "holds CR": f"{TOKEN_MARK}\rX", "holds NUL": f"{TOKEN_MARK}\x00",
              "holds ESC": f"{TOKEN_MARK}\x1b[2J", "holds DEL": f"{TOKEN_MARK}\x7f", "holds TAB": f"\t{TOKEN_MARK}"}


def load_sync_wiki():
    spec = importlib.util.spec_from_file_location("sync_wiki_t927", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SW = load_sync_wiki()


class _WikiHandler(http.server.BaseHTTPRequestHandler):
    seen: list = []
    redirect_to: str | None = None
    status: int = 200  # TD-T929-01 (c): another status answers every request with HEADER_MARK in a response header

    def _answer(self):
        type(self).seen.append((self.command, self.headers.get("PRIVATE-TOKEN")))
        length = int(self.headers.get("Content-Length") or 0)
        if length:
            self.rfile.read(length)
        if self.redirect_to:
            self.send_response(302)
            self.send_header("Location", self.redirect_to)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        body = b'{"slug": "page"}' if self.status == 200 else b'{"message": "denied"}'
        self.send_response(self.status)
        if self.status != 200:
            self.send_header("WWW-Authenticate", f'Bearer realm="{HEADER_MARK}"')
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_GET = do_PUT = do_POST = _answer

    def log_message(self, *args):
        pass


class _WikiPki(_WithPki):
    def serve_wiki(self, leaf: str = "leaf", redirect_to: str | None = None, status: int = 200) -> tuple[type, str]:
        handler = type("Handler", (_WikiHandler,), {"seen": [], "redirect_to": redirect_to, "status": status})
        server = _Server(("127.0.0.1", 0), handler)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(self.pki.chain(leaf), self.pki.dir / f"{leaf}.key")
        server.socket = context.wrap_socket(server.socket, server_side=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return handler, f"https://127.0.0.1:{server.server_address[1]}/api/v4"

    def put(self, url: str, ca_file: Path):
        with mock.patch.object(SW, "OPENER", SW.build_api_opener(str(ca_file))):
            return SW.request("PUT", url + "/projects/1/wikis/page", FAKE_TOKEN, {"title": "t"})


class TestTheContextLoadsOnlyTheFile(_WikiPki):
    def test_the_store_holds_exactly_the_files_certificates_whatever_the_environment_says(self):
        for name, path in (("intermediate only", self.pki.intermediate), ("vendored chain", Path(synthetic_ca_file(self)))):
            with self.subTest(name), self.roots_in_environment():
                context = SW.api_tls_context(str(path))
                self.assertEqual(context.cert_store_stats()["x509"], len(_ders(path)))
                self.assertEqual(context.cert_store_stats()["crl"], 0)
                self.assertLessEqual(set(context.get_ca_certs(binary_form=True)), set(_ders(path)))

    def test_verification_stays_strict_and_partial_chain_is_on(self):
        context = SW.api_tls_context(str(self.pki.intermediate))
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(context.check_hostname)
        self.assertTrue(context.verify_flags & ssl.VERIFY_X509_PARTIAL_CHAIN)

    def test_the_opener_uses_that_context_and_refuses_redirects(self):
        opener = SW.build_api_opener(str(self.pki.intermediate))
        https = [h for h in opener.handlers if isinstance(h, urllib.request.HTTPSHandler)]
        self.assertEqual(len(https), 1)
        self.assertEqual(https[0]._context.cert_store_stats()["x509"], 1)
        self.assertTrue(any(isinstance(h, SW._RefuseRedirects) for h in opener.handlers))
        self.assertFalse(any(type(h) is urllib.request.HTTPRedirectHandler for h in opener.handlers))

    def test_a_file_tls_cannot_load_is_refused_without_printing_the_path(self):
        bad = self.pki.dir / "not-a-cert-secret-name.pem"
        bad.write_text("not a certificate\n", encoding="utf-8")
        with self.assertRaises(SW.WikiSyncError) as ctx:
            SW.build_api_opener(str(bad))
        self.assertIn("holds no certificate", str(ctx.exception))
        self.assertNotIn("secret-name", str(ctx.exception))


class TestALocalTlsServer(_WikiPki):
    def test_accepted_with_the_right_ca(self):
        handler, url = self.serve_wiki()
        self.assertEqual(self.put(url, self.pki.intermediate), (200, {"slug": "page"}))
        self.assertEqual(handler.seen, [("PUT", FAKE_TOKEN)])

    def test_refused_with_an_unrelated_ca_and_the_token_never_sent(self):
        handler, url = self.serve_wiki()
        with self.assertRaisesRegex(urllib.error.URLError, "CERTIFICATE_VERIFY_FAILED"):
            self.put(url, self.pki.unrelated)
        self.assertEqual(handler.seen, [])

    def test_the_environment_does_not_rescue_an_unrelated_ca(self):
        handler, url = self.serve_wiki()
        with self.roots_in_environment():
            with mock.patch.object(SW, "OPENER", urllib.request.build_opener()):  # control: the default trusts it
                self.assertEqual(SW.request("PUT", url + "/x", "ctl", {})[0], 200)
            with self.assertRaisesRegex(urllib.error.URLError, "CERTIFICATE_VERIFY_FAILED"):
                self.put(url, self.pki.unrelated)
        self.assertEqual(handler.seen, [("PUT", "ctl")])  # only the control request arrived

    def test_refused_for_a_certificate_of_another_host(self):
        handler, url = self.serve_wiki("other")
        with self.assertRaisesRegex(urllib.error.URLError, "CERTIFICATE_VERIFY_FAILED"):
            self.put(url, self.pki.intermediate)
        self.assertEqual(handler.seen, [])

    def test_a_redirect_over_tls_is_refused_and_the_token_not_resent(self):
        target, target_url = self.serve_wiki()
        origin, origin_url = self.serve_wiki(redirect_to=target_url + "/leak")
        code, _ = self.put(origin_url, self.pki.intermediate)
        self.assertEqual(code, 302)
        self.assertEqual(origin.seen, [("PUT", FAKE_TOKEN)])
        self.assertEqual(target.seen, [])

    def test_upsert_page_over_tls_never_follows_the_post_redirect(self):
        """POST is the method urllib's default handler follows (as a GET with the same headers); PUT is not followed."""
        target, target_url = self.serve_wiki()
        origin, origin_url = self.serve_wiki(redirect_to=target_url + "/leak")
        with mock.patch.object(SW, "OPENER", SW.build_api_opener(str(self.pki.intermediate))), \
                redirect_stdout(io.StringIO()):
            self.assertFalse(SW.upsert_page(origin_url, "1", FAKE_TOKEN, "page", "Page", "body"))
        self.assertEqual(origin.seen, [("PUT", FAKE_TOKEN), ("POST", FAKE_TOKEN)])
        self.assertEqual(target.seen, [])

    def test_control_the_same_tls_opener_without_the_refusing_handler_follows_it(self):
        target, target_url = self.serve_wiki()
        _origin, origin_url = self.serve_wiki(redirect_to=target_url + "/leak")
        https = urllib.request.HTTPSHandler(context=SW.api_tls_context(str(self.pki.intermediate)))
        with mock.patch.object(SW, "OPENER", urllib.request.build_opener(https)), redirect_stdout(io.StringIO()):
            SW.upsert_page(origin_url, "1", FAKE_TOKEN, "page", "Page", "body")
        self.assertEqual(target.seen, [("GET", FAKE_TOKEN)])

    def test_main_syncs_a_page_with_the_right_ca_and_fails_with_a_wrong_one(self):
        handler, url = self.serve_wiki()
        wiki = self.pki.dir / "wiki"
        wiki.mkdir(exist_ok=True)
        (wiki / "page.md").write_text("# Page\n", encoding="utf-8")
        env = {"CI_API_V4_URL": url, "CI_PROJECT_ID": "1", "WIKI_TOKEN": FAKE_TOKEN}
        with mock.patch.dict(os.environ, env), mock.patch.object(SW, "WIKI_DIR", wiki), \
                mock.patch.object(SW, "OPENER", SW.OPENER), redirect_stdout(io.StringIO()):
            pin = ["--expected-host", "127.0.0.1"]
            self.assertEqual(SW.main(["--ca-file", str(self.pki.intermediate), *pin]), 0)
            with self.assertRaisesRegex(urllib.error.URLError, "CERTIFICATE_VERIFY_FAILED"):
                SW.main(["--ca-file", str(self.pki.unrelated), *pin])
        self.assertEqual(handler.seen, [("PUT", FAKE_TOKEN)])


class TestAuthFailureHints(_WikiPki):
    """TD-T929-01 (c): on HTTP 401 and 403 the [FAIL] line gets a static hint naming the cause; never the token, the
    URL or a response header. Through main() against a local TLS server, with a fake token."""

    def _sync(self, status: int) -> tuple[int, str, list]:
        handler, url = self.serve_wiki(status=status)
        wiki = self.pki.dir / f"wiki-{status}"
        wiki.mkdir()
        for name in ("one.md", "two.md"):
            (wiki / name).write_text("# Page\n", encoding="utf-8")
        env = {"CI_API_V4_URL": url, "CI_PROJECT_ID": "1", "WIKI_TOKEN": FAKE_TOKEN}
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.dict(os.environ, env), mock.patch.object(SW, "WIKI_DIR", wiki), \
                mock.patch.object(SW, "OPENER", SW.OPENER), redirect_stdout(out), redirect_stderr(err):
            code = SW.main(["--ca-file", str(self.pki.intermediate), "--expected-host", "127.0.0.1"])
        return code, out.getvalue() + err.getvalue(), handler.seen

    def test_401_and_403_print_their_hint_once_per_failed_page_and_nothing_secret(self):
        causes = {401: "probably revoked or expired", 403: "role is too low"}
        for status, cause in causes.items():
            with self.subTest(status=status):
                code, text, seen = self._sync(status)
                self.assertEqual(code, 1)
                self.assertEqual(seen, [("PUT", FAKE_TOKEN), ("POST", FAKE_TOKEN)] * 2)  # the token was sent
                self.assertEqual(text.count(f"[FAIL] one: HTTP {status}"), 1)
                self.assertEqual(text.count(SW.AUTH_HINTS[status]), 2)
                self.assertIn(cause, SW.AUTH_HINTS[status])
                self.assertNotIn(causes[401 if status == 403 else 403], text)  # the other code's cause is not named
                for secret in (FAKE_TOKEN, HEADER_MARK, "/wikis"):
                    self.assertNotIn(secret, text)
                # the API base (validated: https, no user information) is named once, by the existing "Syncing" line
                self.assertEqual(text.count("127.0.0.1"), 1)
                self.assertTrue(text.startswith("Syncing 2 wiki page(s) to project 1 via https://127.0.0.1:"))

    def test_the_hints_are_static_and_name_the_role(self):
        self.assertEqual(sorted(SW.AUTH_HINTS), [401, 403])
        for status, hint in SW.AUTH_HINTS.items():
            with self.subTest(status=status):
                self.assertTrue(hint.startswith(f"hint: HTTP {status}: "))
                self.assertIn("Planner", hint)
                self.assertNotRegex(hint, r"[{}%]|https?://|glpat-")
        self.assertIn("Guest and Reporter cannot", SW.AUTH_HINTS[403])

    def test_no_hint_for_any_other_answer(self):
        for status, payload in ((404, {"message": "404 Not Found"}), (500, None), (302, None), (422, {"x": 1})):
            out = io.StringIO()
            with self.subTest(status=status), mock.patch.object(SW, "request", return_value=(status, payload)), \
                    redirect_stdout(out):
                self.assertFalse(SW.upsert_page("https://h/api/v4", "1", FAKE_TOKEN, "s", "t", "c"))
                self.assertIn(f"[FAIL] s: HTTP {status}", out.getvalue())
                self.assertNotIn("hint:", out.getvalue())

    def test_the_hint_follows_the_code_of_the_failing_request(self):
        """PUT 404 (no such page) then POST 403: the hint is the one for the POST's code, printed after [FAIL]."""
        out = io.StringIO()
        with mock.patch.object(SW, "request", side_effect=[(404, None), (403, None)]), redirect_stdout(out):
            self.assertFalse(SW.upsert_page("https://h/api/v4", "1", FAKE_TOKEN, "s", "t", "c"))
        lines = out.getvalue().splitlines()
        self.assertEqual(lines, ["  [FAIL] s: HTTP 403 payload=None", f"  {SW.AUTH_HINTS[403]}"])


def _refusal_cases(test: unittest.TestCase) -> tuple[dict, dict]:
    """(refused, accepted) paths, synthetic, in a temporary directory; the names hold a marker the messages must not."""
    tmp = tempfile.TemporaryDirectory()
    test.addCleanup(tmp.cleanup)
    d = Path(tmp.name)
    good = synthetic_ca_file(test)
    (d / "empty-secret.pem").write_bytes(b"")
    (d / "dir-secret").mkdir()
    os.symlink(d / "missing-secret.pem", d / "dangling-secret.pem")
    os.symlink(good, d / "link-secret.pem")
    os.mkfifo(d / "fifo-secret.pem")
    refused = {"none": None, "empty": "", "control character": good + "\n", "relative": "relative-secret.pem",
               "missing": str(d / "missing-secret.pem"), "dangling link": str(d / "dangling-secret.pem"),
               "directory": str(d / "dir-secret"), "fifo": str(d / "fifo-secret.pem"),
               "empty file": str(d / "empty-secret.pem")}
    return refused, {"regular file": good, "link to a regular file": str(d / "link-secret.pem")}


class TestRefusalsBeforeAnyCall(unittest.TestCase):
    def setUp(self):
        bypass_proxies_for_loopback(self)

    def test_every_bad_file_is_refused_without_printing_the_path(self):
        refused, accepted = _refusal_cases(self)
        for name, path in refused.items():
            with self.subTest(name), self.assertRaises(SW.WikiSyncError) as ctx:
                SW.resolve_ca_file(path)
            self.assertNotIn("secret", str(ctx.exception))
        for name, path in accepted.items():
            with self.subTest(name):
                self.assertEqual(SW.resolve_ca_file(path), path)

    def test_openssl_configuration_variables_are_refused_by_name_only(self):
        for names in (["OPENSSL_CONF"], ["OPENSSL_CONF_INCLUDE"], ["OPENSSL_CONF", "OPENSSL_CONF_INCLUDE"]):
            for value in (OPENSSL_SECRET, ""):
                with self.subTest(names=names, value=value), self.assertRaises(SW.WikiSyncError) as ctx:
                    SW.refuse_openssl_config_env({"PATH": "/bin", **{n: value for n in names}})
                self.assertIn(", ".join(names) + " is set", str(ctx.exception))
                self.assertNotIn(OPENSSL_SECRET, str(ctx.exception))
        SW.refuse_openssl_config_env({"PATH": "/bin", "OPENSSL_MODULES": "/x", "SSL_CERT_FILE": "/y"})  # others pass

    def _main(self, argv, env):
        """main() with network and the opener build recorded; returns (code, stderr, events)."""
        events: list = []
        base = {"CI_API_V4_URL": "https://gitlab.invalid/api/v4", "CI_PROJECT_ID": "1", "WIKI_TOKEN": FAKE_TOKEN}
        drop = ("OPENSSL_CONF", "OPENSSL_CONF_INCLUDE", SW.CA_FILE_VARIABLE, "CI", "CI_SERVER_HOST")
        clean = {k: v for k, v in os.environ.items() if k not in drop}
        argv = argv if "--expected-host" in argv or not self._pin else [*argv, "--expected-host", "gitlab.invalid"]
        err, out = io.StringIO(), io.StringIO()
        with mock.patch.dict(os.environ, {**clean, **base, **env}, clear=True), \
                mock.patch.object(SW, "OPENER", SW.OPENER), \
                mock.patch.object(SW, "build_api_opener", lambda path: events.append(("opener", path)) or "built"), \
                mock.patch.object(SW, "request", lambda *a, **k: events.append(("request", a[0])) or (500, None)), \
                redirect_stderr(err), redirect_stdout(out):
            code = SW.main(argv)
        self.last_stdout = out.getvalue()
        return code, err.getvalue(), events

    def test_main_refuses_a_bad_file_before_the_opener_and_any_request(self):
        refused, _ = _refusal_cases(self)
        for name, path in refused.items():
            with self.subTest(name):
                argv = [] if path is None else ["--ca-file", path]
                code, err, events = self._main(argv, {})
                self.assertEqual((code, events), (2, []))
                self.assertIn("ERROR: ", err)
                self.assertNotIn("secret", err)

    def test_main_refuses_openssl_conf_before_the_opener_and_any_request(self):
        good = synthetic_ca_file(self)
        for name in ("OPENSSL_CONF", "OPENSSL_CONF_INCLUDE"):
            with self.subTest(name):
                code, err, events = self._main(["--ca-file", good], {name: OPENSSL_SECRET})
                self.assertEqual((code, events), (2, []))
                self.assertIn(f"{name} is set", err)
                self.assertNotIn(OPENSSL_SECRET, err)

    def test_main_builds_the_opener_once_from_the_file_before_the_first_request(self):
        good = synthetic_ca_file(self)
        for name, argv, env in (("option", ["--ca-file", good], {}),
                                ("variable", [], {SW.CA_FILE_VARIABLE: good}),
                                ("option wins", ["--ca-file", good], {SW.CA_FILE_VARIABLE: ""})):
            with self.subTest(name):
                _code, _err, events = self._main(argv, env)
                self.assertEqual(events[0], ("opener", good))
                self.assertEqual([e for e in events if e[0] == "opener"], [("opener", good)])
                self.assertEqual(events[1], ("request", "PUT"))

    def test_the_variable_set_but_empty_is_refused_not_ignored(self):
        code, err, events = self._main([], {SW.CA_FILE_VARIABLE: ""})
        self.assertEqual((code, events), (2, []))
        self.assertIn("must not be empty", err)

    def test_main_refuses_a_bad_api_target_before_the_ca_file_the_opener_and_any_request(self):
        good = synthetic_ca_file(self)
        cases = {"http": ({"CI_API_V4_URL": "http://gitlab.invalid/api/v4"}, []),
                 "userinfo": ({"CI_API_V4_URL": f"https://{SECRET_USER}@gitlab.invalid/api/v4"}, []),
                 "dot segment": ({"CI_API_V4_URL": "https://gitlab.invalid/x/../api/v4"}, []),
                 "query": ({"CI_API_V4_URL": "https://gitlab.invalid/api/v4?a=1"}, []),
                 "other host": ({"CI_API_V4_URL": "https://evil.invalid/api/v4"}, []),
                 "project path": ({"CI_PROJECT_ID": "1/../../x"}, []),
                 "project non-ascii digits": ({"CI_PROJECT_ID": "\u0661"}, []),
                 "empty host pin": ({}, ["--expected-host", ""]),
                 "no pin in CI": ({"CI": "true"}, None)}
        for name, (env, extra) in cases.items():
            with self.subTest(name):
                if extra is None:  # neither --expected-host nor CI_SERVER_HOST, with CI set
                    code, err, events = self._main_no_pin(["--ca-file", good], env)
                else:
                    code, err, events = self._main(["--ca-file", good, *extra], env)
                self.assertEqual((code, events), (2, []))
                self.assertIn("ERROR: ", err)
                self.assertNotIn(SECRET_USER, err)
                self.assertNotIn("evil", err)

    def test_main_refuses_a_token_with_a_control_character_first_and_never_prints_it(self):
        """SEC-T928-06: before the target check, the CA file, the opener and any request; the value is never printed."""
        for name, token in BAD_TOKENS.items():
            if "\x00" in token:
                continue  # an environment value cannot hold NUL (os.environ refuses it); the table test covers it
            with self.subTest(name):
                env = {"WIKI_TOKEN": token, "CI_API_V4_URL": "http://gitlab.invalid/api/v4"}  # a bad target too
                code, err, events = self._main(["--ca-file", "relative.pem"], env)
                self.assertEqual((code, events), (2, []))
                self.assertIn("ERROR: WIKI_TOKEN contains a control character", err)
                self.assertNotIn("CI_API_V4_URL", err)  # the token check ran first
                for text in (err, self.last_stdout):
                    self.assertNotIn(TOKEN_MARK, text)

    def test_control_without_the_check_http_client_raises_with_the_whole_token(self):
        """The hazard: http.client refuses the header before connecting, with the value in the message."""
        token = f"{TOKEN_MARK}\n"
        with mock.patch.object(SW, "OPENER", SW.build_api_opener(synthetic_ca_file(self))), \
                self.assertRaises(ValueError) as ctx:
            SW.request("PUT", "https://127.0.0.1:1/api/v4/x", token, {})
        self.assertIn(TOKEN_MARK, str(ctx.exception))

    def test_main_validates_the_target_before_the_ca_file(self):
        code, err, events = self._main([], {"CI_API_V4_URL": "http://gitlab.invalid/api/v4"})
        self.assertEqual((code, events), (2, []))
        self.assertIn("invalid CI_API_V4_URL: must start with https://", err)

    def _main_no_pin(self, argv, env):
        """_main without the added --expected-host and without CI_SERVER_HOST."""
        with mock.patch.object(self, "_pin", False):
            return self._main(argv, env)

    _pin = True

    def test_the_module_opener_refuses_every_call_until_main_builds_it(self):
        fresh = load_sync_wiki()
        self.assertNotIsInstance(fresh.OPENER, urllib.request.OpenerDirector)
        with mock.patch("http.client.HTTPSConnection.connect", side_effect=AssertionError("network")), \
                self.assertRaisesRegex(fresh.WikiSyncError, "not configured"):
            fresh.request("PUT", "https://127.0.0.1:1/api/v4/x", FAKE_TOKEN, {})


class TestPublishReleaseRefusesOpensslConf(unittest.TestCase):
    """SEC-T922-01 in scripts/publish-release.py: main() refuses before the opener is built and before any git call."""

    def test_the_check_names_the_variable_never_the_value(self):
        for name in PR.OPENSSL_CONFIG_ENV:
            for value in (OPENSSL_SECRET, ""):
                with self.subTest(name=name, value=value), self.assertRaises(PR.ReleasePublishError) as ctx:
                    PR.refuse_openssl_config_env({name: value})
                self.assertIn(f"{name} is set", str(ctx.exception))
                self.assertNotIn(OPENSSL_SECRET, str(ctx.exception))
        PR.refuse_openssl_config_env({"PATH": "/bin"})

    def test_main_refuses_before_the_opener_and_the_first_git_call(self):
        ca_file = synthetic_ca_file(self)
        argv = ["publish-release.py", "--tag", "v1.2.3", "--api-v4-url", "https://gitlab.invalid/api/v4",
                "--expected-host", "gitlab.invalid", "--project-id", "1", "--token-env", "T927_TOKEN",
                "--git-ca-file", ca_file]
        for name in PR.OPENSSL_CONFIG_ENV:
            events: list = []
            with self.subTest(name), mock.patch("sys.argv", argv), \
                    mock.patch.dict(os.environ, {"T927_TOKEN": "t927-placeholder", name: OPENSSL_SECRET}), \
                    mock.patch.object(PR, "OPENER", PR.OPENER), \
                    mock.patch.object(PR, "run_git", lambda args: events.append("git")), \
                    mock.patch.object(PR, "build_api_opener", lambda path: events.append("opener")):
                with self.assertRaisesRegex(PR.ReleasePublishError, f"{name} is set") as ctx:
                    PR.main()
                self.assertNotIn(OPENSSL_SECRET, str(ctx.exception))
                self.assertEqual(events, [])


class TestTheTwoImplementationsStayEquivalent(unittest.TestCase):
    """sync-wiki duplicates publish-release's CA checks (that script runs under -I and imports nothing from scripts/)."""

    @staticmethod
    def _verdict(func, error, path):
        try:
            return ("accepted", func(path))
        except error as exc:
            return ("refused", str(exc).split(": ", 1)[1] if str(exc).startswith("invalid --") else "no value")

    def test_the_same_files_are_refused_for_the_same_reason(self):
        refused, accepted = _refusal_cases(self)
        for name, path in {**refused, **accepted}.items():
            with self.subTest(name):
                self.assertEqual(self._verdict(SW.resolve_ca_file, SW.WikiSyncError, path),
                                 self._verdict(PR.resolve_git_ca_file, PR.ReleasePublishError, path))

    def test_the_same_openssl_variables_and_the_same_context(self):
        self.assertEqual(SW.OPENSSL_CONFIG_ENV, PR.OPENSSL_CONFIG_ENV)
        self.assertEqual(SW.CONTROL_CHARS_RE.pattern, PR.CONTROL_CHARS_RE.pattern)
        path = synthetic_ca_file(self)
        ours, theirs = SW.api_tls_context(path), PR.api_tls_context(path)
        for attr in ("protocol", "verify_mode", "check_hostname", "verify_flags", "minimum_version", "options"):
            with self.subTest(attr):
                self.assertEqual(getattr(ours, attr), getattr(theirs, attr))
        self.assertEqual(ours.cert_store_stats(), theirs.cert_store_stats())
        self.assertEqual(ours.get_ca_certs(binary_form=True), theirs.get_ca_certs(binary_form=True))

    def test_the_same_opener_handlers(self):
        path = synthetic_ca_file(self)
        ours, theirs = [sorted(type(h).__name__ for h in m.build_api_opener(path).handlers) for m in (SW, PR)]
        # by design sync-wiki also refuses plain http (SEC-T928-01); publish-release refuses it in validate_api_target
        self.assertEqual(ours, sorted("_RefuseHttp" if n == "HTTPHandler" else n for n in theirs))

    def test_the_function_bodies_match_apart_from_names_and_messages(self):
        """SEC-T928-02: every duplicated check is the same code once strings, f-strings and error names are
        normalised, so a refusal added to one copy fails here even without a new table case."""
        publish = repo_root() / "scripts" / "publish-release.py"
        pairs = (("api_tls_context", "api_tls_context"), ("refuse_openssl_config_env", "refuse_openssl_config_env"),
                 ("resolve_ca_file", "resolve_git_ca_file"), ("_RefuseRedirects.redirect_request",) * 2,
                 ("validate_api_target",) * 2, ("_api_url_problem",) * 2, ("resolve_expected_host",) * 2)
        for ours, theirs in pairs:
            with self.subTest(ours):
                self.assertEqual(_normalised_body(SCRIPT, ours), _normalised_body(publish, theirs))

    def test_the_normalisation_still_sees_a_changed_check(self):
        """Control: a dropped refusal changes the normalised body (the comparison is not vacuous)."""
        text = SCRIPT.read_text(encoding="utf-8").replace("    if not os.path.isabs(path):\n", "    if False:\n", 1)
        with tempfile.TemporaryDirectory() as tmp:
            mutant = Path(tmp) / "sync-wiki.py"
            mutant.write_text(text, encoding="utf-8")
            self.assertNotEqual(_normalised_body(mutant, "resolve_ca_file"), _normalised_body(SCRIPT, "resolve_ca_file"))

    def test_the_same_tokens_are_refused(self):
        """SEC-T928-06: sync-wiki refuses exactly the token values publish-release's resolve_token refuses."""
        values = {**BAD_TOKENS, "plain": "glpat-abc_DEF.123", "space": "a b", "C1 NEL": "a\x85b", "latin-1": "aé"}
        for name, value in values.items():
            with self.subTest(name):
                verdicts = []
                for check, error in ((SW.refuse_unsafe_token, SW.WikiSyncError),
                                     (lambda v: PR.resolve_token(None, "T", {"T": v}), PR.ReleasePublishError)):
                    try:
                        check(value)
                        verdicts.append("accepted")
                    except error as exc:
                        verdicts.append("refused")
                        self.assertNotIn(value, str(exc))
                self.assertEqual(verdicts[0], verdicts[1])
                self.assertEqual(verdicts[0], "refused" if name in BAD_TOKENS else "accepted")
        self.assertEqual(_normalised_body(SCRIPT, "refuse_unsafe_token").count("CONTROL_CHARS_RE"), 1)

    def test_the_shared_constants_are_equal(self):
        """SEC-T928-04: the module-level values the duplicated checks read."""
        self.assertEqual(SW.API_PATH_RE.pattern, PR.API_PATH_RE.pattern)
        self.assertEqual(SW.CONTROL_CHARS_RE.pattern, PR.CONTROL_CHARS_RE.pattern)
        self.assertEqual(SW.OPENSSL_CONFIG_ENV, PR.OPENSSL_CONFIG_ENV)
        if hasattr(PR, "CA_FILE_VARIABLE"):  # publish-release names it only in messages today
            self.assertEqual(SW.CA_FILE_VARIABLE, PR.CA_FILE_VARIABLE)

    def test_the_normalisation_still_sees_a_changed_literal(self):
        """SEC-T928-04 control: only messages are normalised, so a changed literal ("https" to "http") is seen."""
        text = SCRIPT.read_text(encoding="utf-8")
        for name, old, new in (("_api_url_problem", 'parts.scheme != "https"', 'parts.scheme != "http"'),
                               ("_api_url_problem", '"@" in parts.netloc', '"!" in parts.netloc'),
                               ("resolve_expected_host", 'environ.get("CI")', 'environ.get("CI_X")')):
            self.assertEqual(text.count(old), 1, old)
            with tempfile.TemporaryDirectory() as tmp, self.subTest(old):
                mutant = Path(tmp) / "sync-wiki.py"
                mutant.write_text(text.replace(old, new), encoding="utf-8")
                self.assertNotEqual(_normalised_body(mutant, name), _normalised_body(SCRIPT, name))

    def test_the_same_api_targets_are_refused_for_the_same_reason(self):
        """SEC-T928-02: one accept/refuse table through both scripts' validate_api_target and resolve_expected_host."""
        for api, project, host in API_TARGETS:
            with self.subTest(api=api, project=project, host=host):
                verdicts = [_target_verdict(m, err, api, project, host)
                            for m, err in ((SW, SW.WikiSyncError), (PR, PR.ReleasePublishError))]
                self.assertEqual(verdicts[0], verdicts[1])
        accepted = sum(_target_verdict(SW, SW.WikiSyncError, *case) == "accepted" for case in API_TARGETS)
        self.assertEqual(accepted, 4)  # the table holds both outcomes
        for flag, environ in HOST_PINS:
            with self.subTest(flag=flag, environ=environ):
                verdicts = []
                for module, error in ((SW, SW.WikiSyncError), (PR, PR.ReleasePublishError)):
                    try:
                        verdicts.append(("accepted", module.resolve_expected_host(flag, environ)))
                    except error as exc:
                        verdicts.append(("refused", str(exc).split(": ", 1)[-1]))
                self.assertEqual(verdicts[0], verdicts[1])


API_TARGETS = (
    ("https://gitlab.com/api/v4", "82070979", None), ("https://gitlab.com/api/v4", "1", "GitLab.com "),
    ("https://gitlab.example:8443/sub/api/v4", "7", "gitlab.example"), ("https://gitlab.com/api/v4", "1", None),
    ("http://gitlab.com/api/v4", "1", None), ("https://gitlab.com/api/v4/", "1", None),
    ("https://u:p@gitlab.com/api/v4", "1", None), ("https://gitlab.com/api/v4?x=1", "1", None),
    ("https://gitlab.com/api/v4#f", "1", None), ("https://gitlab.com/x/../api/v4", "1", None),
    ("https:///api/v4", "1", None), ("https://gitlab.com:99999/api/v4", "1", None),
    ("https://gitlab.com\\@x/api/v4", "1", None), ("https://gitlab.com/api/v4 ", "1", None),
    ("https://evil.example/api/v4", "1", "gitlab.com"), ("https://gitlab.com/api/v4", "1/../../x", None),
    ("https://gitlab.com/api/v4", "", None), ("https://gitlab.com/api/v4", "\u0661", None),
    ("https://gitlab.com/api/v4", "12a", None),
)
HOST_PINS = ((None, {}), (None, {"CI": "true"}), (None, {"CI": "true", "CI_SERVER_HOST": " gitlab.com "}),
             ("", {}), ("  ", {"CI": "true"}), ("gitlab.com", {"CI_SERVER_HOST": "other"}), (None, {"CI_SERVER_HOST": ""}))


def _target_verdict(module, error, api, project, host):
    """'accepted', or (which value, why) with the value's name normalised (--api-v4-url / CI_API_V4_URL)."""
    try:
        module.validate_api_target(api, project, host)
        return "accepted"
    except error as exc:
        field, reason = str(exc).split(": ", 1)
        return ("url" if "V4_URL" in field.upper().replace("-", "_") else "project", reason)


def _is_message(node: ast.AST) -> bool:
    return isinstance(node, ast.JoinedStr) or (isinstance(node, ast.Constant) and isinstance(node.value, str))


class _Normalise(ast.NodeTransformer):
    """SEC-T928-04: only message text is replaced ("S"): the string arguments of ``raise E(...)`` and string ``return``
    values (the reasons of _api_url_problem). Every other literal ("https", "@", "?", "#", "CI", ...) is compared."""

    def visit_Raise(self, node):  # noqa: N802
        if isinstance(node.exc, ast.Call):
            node.exc.args = [ast.Constant("S") if _is_message(a) else a for a in node.exc.args]
        return self.generic_visit(node)

    def visit_Return(self, node):  # noqa: N802
        if node.value is not None and _is_message(node.value):
            node.value = ast.Constant("S")
        return self.generic_visit(node)

    def visit_Name(self, node):  # noqa: N802
        if node.id in ("WikiSyncError", "ReleasePublishError"):
            node.id = "E"
        return node


def _normalised_body(path: Path, qualname: str) -> str:
    """The function's arguments and body with docstrings dropped, message text replaced by "S" (only the string arguments
    of ``raise E(...)`` and string ``return`` values, see _Normalise; every other literal is compared, SEC-T928-04), and
    the two error classes renamed "E"; the function's own name is not compared."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    scope = tree.body
    *outer, name = qualname.split(".")
    for cls in outer:
        scope = next(n for n in scope if isinstance(n, ast.ClassDef) and n.name == cls).body
    node = copy.deepcopy(next(n for n in scope if isinstance(n, ast.FunctionDef) and n.name == name))
    node.body = [b for b in node.body if not (isinstance(b, ast.Expr) and isinstance(b.value, ast.Constant))]
    node = _Normalise().visit(node)
    return ast.dump(node.args) + "\n" + "\n".join(ast.dump(b) for b in node.body)


def wiki_sync_line_problems(job: dict) -> list[str]:
    """Why the wiki-sync job's script is not: the WIKI_TOKEN skip first, then exactly WIKI_SYNC_COMMAND, once."""
    script = job.get("script") or []
    problems = []
    if not script or 'if [ -z "$WIKI_TOKEN" ]' not in script[0]:
        problems.append("the first step is not the WIKI_TOKEN skip")
    if not script or script[-1] != WIKI_SYNC_COMMAND:
        problems.append("the last step is not the pinned command")
    if sum("sync-wiki.py" in step for step in script) != 1:
        problems.append("sync-wiki.py does not run exactly once")
    return problems


class TestTheWikiSyncJob(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job = yaml.safe_load(CI.read_text(encoding="utf-8"))["wiki-sync"]

    def test_the_script_line_passes_the_runner_ca_file_and_host_under_isolated_mode(self):
        self.assertEqual(wiki_sync_line_problems(self.job), [])

    def test_the_job_fails_the_pipeline_and_keeps_the_default_runner(self):
        # TD-T929-01 (b): was assertIs(allow_failure, True) (T927); now no allow_failure anywhere in the job, so a
        # failed sync turns the develop push pipeline red (the pin itself: test_ci_hash_pins.token_job_problems).
        self.assertNotIn("allow_failure", self.job)
        self.assertTrue(all("allow_failure" not in rule for rule in self.job["rules"]))
        self.assertNotIn("when", self.job)
        self.assertNotIn("tags", self.job)
        self.assertNotIn("variables", self.job)  # nothing such as OPENSSL_CONF or a CA override is set here

    def _guard(self, env: dict[str, str]) -> subprocess.CompletedProcess:
        """The job's first step, as written, then a marker line the skip must never reach; sh -e like the runner."""
        return subprocess.run(["sh", "-ec", self.job["script"][0] + "\necho T930-AFTER-THE-GUARD"],
                              env={"PATH": "/usr/bin:/bin", **env}, capture_output=True, text=True, timeout=30, check=False)

    def test_an_unset_or_empty_wiki_token_is_a_skip_with_exit_0(self):
        """TD-T929-01 (b): without allow_failure, the skip must stay a success: exit 0, before the sync line."""
        for name, env in (("unset", {}), ("empty", {"WIKI_TOKEN": ""})):
            with self.subTest(name):
                run = self._guard(env)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertIn("WIKI_TOKEN is not set", run.stdout)
                self.assertNotIn("T930-AFTER-THE-GUARD", run.stdout)
        run = self._guard({"WIKI_TOKEN": FAKE_TOKEN})
        self.assertEqual((run.returncode, run.stdout), (0, "T930-AFTER-THE-GUARD\n"))  # set: no skip, nothing printed
        self.assertNotIn(FAKE_TOKEN, run.stdout + run.stderr)

    def test_the_docs_name_the_line_and_the_runtime_proof(self):
        for doc in ("CONTRIBUTING.md", "docs/wiki/mcp-pin-bump-checklist.md"):
            text = (repo_root() / doc).read_text(encoding="utf-8")
            with self.subTest(doc):
                self.assertIn(WIKI_SYNC_COMMAND, text)
                self.assertIn("first `wiki-sync` run", text)
                self.assertIn("OPENSSL_CONF_INCLUDE", text)

    def test_the_check_fails_on_each_mutated_job(self):
        """SEC-T928-03: the same check as above, run on mutated copies of the parsed job, must report a problem."""
        line = WIKI_SYNC_COMMAND
        lines = {"no CA file": line.replace(' --ca-file "${CI_SERVER_TLS_CA_FILE}"', ""),
                 "no host pin": line.replace(" --expected-host gitlab.com", ""),
                 "the host from a CI variable": line.replace("gitlab.com", '"${CI_SERVER_HOST}"'),
                 "no -I": line.replace("python3 -I ", "python3 "),
                 "another variable": line.replace("CI_SERVER_TLS_CA_FILE", "SSL_CERT_FILE"),
                 "a default store": line.replace('"${CI_SERVER_TLS_CA_FILE}"', '"${CI_SERVER_TLS_CA_FILE:-/etc/ssl/cert.pem}"'),
                 "another host": line.replace("gitlab.com", "evil.example")}
        for name, bad in lines.items():
            job = copy.deepcopy(self.job)
            job["script"][-1] = bad
            with self.subTest(name):
                self.assertNotEqual(bad, line)
                self.assertTrue(wiki_sync_line_problems(job))
        for name, change in (("a second call", lambda sc: sc.append(line)),
                             ("the skip guard dropped", lambda sc: sc.pop(0)),
                             ("a call before the skip", lambda sc: sc.insert(0, "python3 scripts/sync-wiki.py"))):
            job = copy.deepcopy(self.job)
            change(job["script"])
            with self.subTest(name):
                self.assertTrue(wiki_sync_line_problems(job))


class TestNoLocalServerTestUsesAProxy(unittest.TestCase):
    """SEC-T922-02: the helper works, and every class that serves on 127.0.0.1 in these modules calls it."""

    MODULES = sorted((repo_root() / "tests" / "functional").glob("test_publish_release*.py")) + \
        sorted((repo_root() / "tests" / "functional").glob("test_sync_wiki*.py"))

    def setUp(self):
        bypass_proxies_for_loopback(self)

    def _serve(self, handler) -> str:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return f"http://127.0.0.1:{server.server_address[1]}"

    def test_the_helper_keeps_loopback_requests_away_from_a_live_proxy(self):
        """A recording proxy on 127.0.0.1: without the helper's no_proxy it receives the request (control); with it,
        the request goes straight to the server and the proxy sees nothing."""
        proxy = type("Proxy", (_WikiHandler,), {"seen": [], "redirect_to": None})
        server = type("Server", (_WikiHandler,), {"seen": [], "redirect_to": None})
        proxy_url, url = self._serve(proxy), self._serve(server) + "/x"
        self.assertEqual((os.environ["no_proxy"], os.environ["NO_PROXY"]), (LOOPBACK_NO_PROXY, LOOPBACK_NO_PROXY))
        developer = {"http_proxy": proxy_url, "HTTP_PROXY": proxy_url}
        with mock.patch.dict(os.environ, {**developer, "no_proxy": "", "NO_PROXY": ""}):  # control: no exemption
            urllib.request.build_opener().open(url, timeout=10).close()
        self.assertEqual((len(proxy.seen), server.seen), (1, []))
        with mock.patch.dict(os.environ, developer):  # the developer's proxy, the helper's no_proxy
            with urllib.request.build_opener().open(url, timeout=10) as resp:
                self.assertEqual(resp.status, 200)
        self.assertEqual((len(proxy.seen), len(server.seen)), (1, 1))

    def test_every_class_that_serves_on_loopback_bypasses_proxies(self):
        """SEC-T928-03, -07: a serving method or module-level function holds a tuple whose first element is "127.0.0.1"
        or "localhost", as a literal or as a module-level name bound to one; a class must call the helper in its
        setUp/setUpClass (or a base class's) or in that method, a module-level function in its own body."""
        classes, serving, functions = {}, [], []
        for module in self.MODULES:
            found = _serving_sites(ast.parse(module.read_text(encoding="utf-8")))
            classes.update(found[0])
            serving += found[1]
            functions += [(module.name, f) for f in found[2]]

        def in_setup(name: str) -> bool:
            methods, bases = classes.get(name, ({}, []))
            hooks = [methods[h] for h in ("setUp", "setUpClass") if h in methods]
            return any(_calls_helper(h) for h in hooks) or any(in_setup(b) for b in bases)

        known = {"TestRequestHardening", "TestRedirectsAreStillRefusedWithTheNewHeader", "TestEveryRedirectStatusIsRefused",
                 "_WithPki", "TestSyncWikiRefusesRedirects", "_WikiPki", "TestNoLocalServerTestUsesAProxy"}
        self.assertLessEqual(known, {cls for cls, _ in serving})  # the match still finds every class known today
        for cls, method in serving:
            with self.subTest(cls=cls, method=method.name):
                self.assertTrue(in_setup(cls) or _calls_helper(method))
        for module, function in functions:
            with self.subTest(module=module, function=function.name):
                self.assertTrue(_calls_helper(function))

    def test_the_structural_check_finds_every_binding_form(self):
        """Control: localhost, a literal host with a variable port, a module-level name, a module-level function, and
        a helper-less class are all seen."""
        tree = ast.parse("HOST = '127.0.0.1'\nOTHER = 'example.invalid'\n"
                         "def serve_module(test):\n    return Server((HOST, 0), H)\n"
                         "class A:\n    def serve(self):\n        s = Server(('localhost', 0), H)\n"
                         "class B:\n    def setUp(self):\n        bypass_proxies_for_loopback(self)\n"
                         "    def serve(self):\n        s = Server(('127.0.0.1', port), H)\n"
                         "    def other(self):\n        s = Server((OTHER, 0), H)\n"
                         "class C:\n    def serve(self):\n        s = Server((HOST, 0), H)\n")
        names = _module_str_constants(tree)
        function = next(n for n in tree.body if isinstance(n, ast.FunctionDef))
        _classes, serving, functions = _serving_sites(tree)  # the scan the real test uses
        self.assertEqual([f.name for f in functions], ["serve_module"])
        self.assertEqual([(c, m.name) for c, m in serving], [("A", "serve"), ("B", "serve"), ("C", "serve")])
        a, b, _c = (n for n in tree.body if isinstance(n, ast.ClassDef))
        self.assertEqual(names, {"HOST": "127.0.0.1", "OTHER": "example.invalid"})
        self.assertTrue(_binds_loopback(function, names))
        self.assertFalse(_binds_loopback(function, {}))  # without name resolution it would be missed
        self.assertFalse(_calls_helper(function))
        self.assertTrue(_binds_loopback(a.body[0], names))
        self.assertFalse(_calls_helper(a.body[0]))
        self.assertTrue(_binds_loopback(b.body[1], names))
        self.assertFalse(_binds_loopback(b.body[2], names))
        self.assertTrue(_calls_helper(b.body[0]))


LOOPBACK_HOSTS = ("127.0.0.1", "localhost")
FUNCTION_NODES = (ast.FunctionDef, ast.AsyncFunctionDef)


def _serving_sites(tree: ast.Module):
    """(classes: name -> (methods, base names), serving methods [(class, method)], serving module-level functions)."""
    names = _module_str_constants(tree)
    functions = [f for f in tree.body if isinstance(f, FUNCTION_NODES) and _binds_loopback(f, names)]
    classes, serving = {}, []
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            methods = {m.name: m for m in node.body if isinstance(m, FUNCTION_NODES)}
            classes[node.name] = (methods, [b.id for b in node.bases if isinstance(b, ast.Name)])
            serving += [(node.name, m) for m in methods.values() if _binds_loopback(m, names)]
    return classes, serving, functions


def _module_str_constants(tree: ast.Module) -> dict[str, str]:
    """Module-level ``NAME = "text"`` bindings (a single name target)."""
    found = {}
    for node in tree.body:
        targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
        value = getattr(node, "value", None)
        if len(targets) == 1 and isinstance(targets[0], ast.Name) and isinstance(value, ast.Constant) \
                and isinstance(value.value, str):
            found[targets[0].id] = value.value
    return found


def _binds_loopback(node: ast.AST, names: dict[str, str]) -> bool:
    def host(elt: ast.AST):
        if isinstance(elt, ast.Constant):
            return elt.value
        return names.get(elt.id) if isinstance(elt, ast.Name) else None
    return any(isinstance(t, ast.Tuple) and t.elts and host(t.elts[0]) in LOOPBACK_HOSTS for t in ast.walk(node))


def _calls_helper(node: ast.AST) -> bool:
    return any(isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == "bypass_proxies_for_loopback"
               for c in ast.walk(node))


if __name__ == "__main__":
    unittest.main()
