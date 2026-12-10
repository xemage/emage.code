"""T921 (SEC-T920-01): the GitLab API calls of scripts/publish-release.py trust only the ``--git-ca-file`` file.

Proven without network (127.0.0.1 only), with a synthetic chain root -> intermediate -> leaf that the openssl CLI
generates at test time in a temporary directory (nothing vendored, nothing fetched):
  1. the API TLS context holds exactly the certificates of the file, also with SSL_CERT_FILE/SSL_CERT_DIR set, and keeps
     CERT_REQUIRED, hostname checking and VERIFY_X509_PARTIAL_CHAIN;
  2. a local TLS server with the synthetic chain is accepted when the file holds the intermediate only (partial chain),
     and refused with an unrelated CA, with a wrong host name, and with an unrelated CA even when SSL_CERT_FILE and
     SSL_CERT_DIR point at the synthetic root;
  3. the opener still refuses redirects over TLS, and the module's opener refuses every call until main() builds it;
  4. main() builds the opener once, from the validated file, before the first git call.
With CI set a missing openssl CLI FAILS the tests that need it (the unit-tests job installs it); outside CI they skip.
"""
from __future__ import annotations

import http.server
import os
import shutil
import ssl
import subprocess
import sys
import tempfile
import threading
import types
import unittest
import urllib.request
from pathlib import Path
from unittest import mock

from tests._helpers.loopback import bypass_proxies_for_loopback
from tests._helpers.repo import repo_root
from tests.functional.test_publish_release import synthetic_ca_file

SCRIPT = repo_root() / "scripts" / "publish-release.py"
ENV = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LC_ALL": "C"}
CA_EXT = "basicConstraints=critical,CA:TRUE\nkeyUsage=critical,keyCertSign,cRLSign\nsubjectKeyIdentifier=hash\n"
LEAF_EXT = ("basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\n"
            "subjectAltName={san}\n")


def load() -> types.ModuleType:
    module = types.ModuleType("publish_release_t921")
    module.__file__ = str(SCRIPT)
    sys.modules[module.__name__] = module
    exec(compile(SCRIPT.read_text(encoding="utf-8"), str(SCRIPT), "exec"), module.__dict__)  # noqa: S102
    return module


PR = load()


def _openssl(*args: str) -> None:
    subprocess.run(["openssl", *args], env=ENV, check=True, capture_output=True, timeout=60)


class Pki:
    """root -> intermediate -> leaf (SAN IP:127.0.0.1), a second leaf for another host, and an unrelated root."""

    def __init__(self, directory: Path) -> None:
        self.dir = directory
        self.root = self._self_signed("root", "T921 synthetic root")
        self.unrelated = self._self_signed("unrelated", "T921 unrelated root")
        self.intermediate = self._signed("intermediate", "T921 synthetic intermediate", "root", CA_EXT)
        self.leaf = self._signed("leaf", "127.0.0.1", "intermediate", LEAF_EXT.format(san="IP:127.0.0.1"))
        self.other = self._signed("other", "other", "intermediate", LEAF_EXT.format(san="DNS:not-this-host.invalid"))

    def _key(self, name: str) -> Path:
        key = self.dir / f"{name}.key"
        _openssl("genpkey", "-algorithm", "EC", "-pkeyopt", "ec_paramgen_curve:P-256", "-out", str(key))
        return key

    def _self_signed(self, name: str, cn: str) -> Path:
        pem = self.dir / f"{name}.pem"
        _openssl("req", "-x509", "-new", "-key", str(self._key(name)), "-subj", f"/CN={cn}", "-days", "2",
                 "-addext", "basicConstraints=critical,CA:TRUE", "-addext", "keyUsage=critical,keyCertSign,cRLSign",
                 "-out", str(pem))
        return pem

    def _signed(self, name: str, cn: str, issuer: str, extensions: str) -> Path:
        csr, pem, ext = self.dir / f"{name}.csr", self.dir / f"{name}.pem", self.dir / f"{name}.ext"
        ext.write_text("[v3]\n" + extensions + "authorityKeyIdentifier=keyid\n", encoding="utf-8")
        _openssl("req", "-new", "-key", str(self._key(name)), "-subj", f"/CN={cn}", "-out", str(csr))
        _openssl("x509", "-req", "-in", str(csr), "-CA", str(self.dir / f"{issuer}.pem"),
                 "-CAkey", str(self.dir / f"{issuer}.key"), "-CAcreateserial", "-days", "2",
                 "-extfile", str(ext), "-extensions", "v3", "-out", str(pem))
        return pem

    def chain(self, leaf: str) -> Path:
        """leaf + intermediate, as a server sends them."""
        path = self.dir / f"{leaf}-chain.pem"
        path.write_bytes((self.dir / f"{leaf}.pem").read_bytes() + self.intermediate.read_bytes())
        return path


def _ders(pem_file: Path) -> list[bytes]:
    text = pem_file.read_text(encoding="ascii")
    begin, end = "-----BEGIN CERTIFICATE-----", "-----END CERTIFICATE-----"
    blocks = [block[block.index(begin):] for block in text.split(end) if begin in block]
    return [ssl.PEM_cert_to_DER_cert(block + end + "\n") for block in blocks]


class _Handler(http.server.BaseHTTPRequestHandler):
    seen: list = []
    redirect_to: str | None = None

    def do_GET(self):  # noqa: N802
        type(self).seen.append(self.headers.get("JOB-TOKEN"))
        if self.redirect_to:
            self.send_response(302)
            self.send_header("Location", self.redirect_to)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"ok": 1}')

    def log_message(self, *args):
        pass


class _Server(http.server.ThreadingHTTPServer):
    def handle_error(self, request, client_address):  # a refused handshake is the expected outcome, not noise
        pass


class _WithPki(unittest.TestCase):
    pki: Pki

    @classmethod
    def setUpClass(cls):
        if shutil.which("openssl") is None:
            if os.environ.get("CI"):
                raise AssertionError("openssl CLI missing although CI is set: the unit-tests job installs 'openssl~=3.5'")
            raise unittest.SkipTest("openssl CLI not installed (outside CI only; CI fails here)")
        cls._tmp = tempfile.TemporaryDirectory()
        cls.pki = Pki(Path(cls._tmp.name))

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def setUp(self):
        bypass_proxies_for_loopback(self)  # SEC-T922-02: the 127.0.0.1 servers never go through a proxy

    def serve(self, leaf: str = "leaf", redirect_to: str | None = None) -> tuple[type, str]:
        handler = type("Handler", (_Handler,), {"seen": [], "redirect_to": redirect_to})
        server = _Server(("127.0.0.1", 0), handler)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(self.pki.chain(leaf), self.pki.dir / f"{leaf}.key")
        server.socket = context.wrap_socket(server.socket, server_side=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return handler, f"https://127.0.0.1:{server.server_address[1]}/api/v4"

    def get(self, url: str, ca_file: Path) -> dict:
        with mock.patch.object(PR, "OPENER", PR.build_api_opener(str(ca_file))):
            return PR.gitlab_request("GET", url + "/x", PR.ApiCredential("t921-fake-token", "JOB-TOKEN"))

    def roots_in_environment(self):
        """SSL_CERT_FILE and SSL_CERT_DIR both name the synthetic root: a default context would trust the server."""
        directory = self.pki.dir / "env-dir"
        if not directory.exists():
            directory.mkdir()
            shutil.copyfile(self.pki.root, directory / "root.pem")
            shutil.copyfile(self.pki.intermediate, directory / "intermediate.pem")
            _openssl("rehash", str(directory))
        bundle = self.pki.dir / "env-bundle.pem"
        bundle.write_bytes(self.pki.root.read_bytes() + self.pki.intermediate.read_bytes())
        return mock.patch.dict(os.environ, {"SSL_CERT_FILE": str(bundle), "SSL_CERT_DIR": str(directory)})


class TestTheContextLoadsOnlyTheFile(_WithPki):
    def test_the_store_holds_exactly_the_files_certificates_whatever_the_environment_says(self):
        for name, path in (("intermediate only", self.pki.intermediate), ("vendored chain", Path(synthetic_ca_file(self)))):
            with self.subTest(name), self.roots_in_environment():
                context = PR.api_tls_context(str(path))
                ders = _ders(path)
                self.assertEqual(context.cert_store_stats()["x509"], len(ders))
                self.assertEqual(context.cert_store_stats()["crl"], 0)
                self.assertLessEqual(set(context.get_ca_certs(binary_form=True)), set(ders))
                self.assertTrue(context.get_ca_certs())

    def test_verification_stays_strict_and_partial_chain_is_on(self):
        context = PR.api_tls_context(str(self.pki.intermediate))
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(context.check_hostname)
        self.assertTrue(context.verify_flags & ssl.VERIFY_X509_PARTIAL_CHAIN)

    def test_the_opener_uses_that_context_and_still_refuses_redirects(self):
        opener = PR.build_api_opener(str(self.pki.intermediate))
        https = [h for h in opener.handlers if isinstance(h, urllib.request.HTTPSHandler)]
        self.assertEqual(len(https), 1)
        self.assertEqual(https[0]._context.cert_store_stats()["x509"], 1)
        self.assertTrue(any(isinstance(h, PR._RefuseRedirects) for h in opener.handlers))

    def test_a_file_tls_cannot_load_is_refused_without_printing_the_path(self):
        bad = self.pki.dir / "not-a-cert-secret-name.pem"
        bad.write_text("not a certificate\n", encoding="utf-8")
        with self.assertRaises(PR.ReleasePublishError) as ctx:
            PR.build_api_opener(str(bad))
        self.assertIn("holds no certificate", str(ctx.exception))
        self.assertNotIn("secret-name", str(ctx.exception))


class TestALocalTlsServer(_WithPki):
    def test_accepted_with_the_intermediate_only_partial_chain(self):
        handler, url = self.serve()
        self.assertEqual(self.get(url, self.pki.intermediate), {"ok": 1})
        self.assertEqual(handler.seen, ["t921-fake-token"])

    def test_refused_with_an_unrelated_ca_and_the_token_never_sent(self):
        handler, url = self.serve()
        with self.assertRaisesRegex(PR.ReleasePublishError, "CERTIFICATE_VERIFY_FAILED"):
            self.get(url, self.pki.unrelated)
        self.assertEqual(handler.seen, [])

    def test_the_environment_does_not_rescue_an_unrelated_ca(self):
        handler, url = self.serve()
        with self.roots_in_environment():
            with mock.patch.object(PR, "OPENER", urllib.request.build_opener()):  # control: the default trusts it
                self.assertEqual(PR.gitlab_request("GET", url + "/x", PR.ApiCredential("ctl")), {"ok": 1})
            with self.assertRaisesRegex(PR.ReleasePublishError, "CERTIFICATE_VERIFY_FAILED"):
                self.get(url, self.pki.unrelated)
        self.assertEqual(handler.seen, [None])  # only the control request arrived

    def test_refused_for_a_certificate_of_another_host(self):
        handler, url = self.serve("other")
        with self.assertRaisesRegex(PR.ReleasePublishError, "CERTIFICATE_VERIFY_FAILED"):
            self.get(url, self.pki.intermediate)
        self.assertEqual(handler.seen, [])

    def test_a_redirect_over_tls_is_refused_and_the_token_not_resent(self):
        target, target_url = self.serve()
        origin, origin_url = self.serve(redirect_to=target_url + "/leak")
        with self.assertRaisesRegex(PR.ReleasePublishError, "failed: 302"):
            self.get(origin_url, self.pki.intermediate)
        self.assertEqual(origin.seen, ["t921-fake-token"])
        self.assertEqual(target.seen, [])


class TestNoDefaultOpener(unittest.TestCase):
    def test_the_module_opener_refuses_every_call_until_main_builds_it(self):
        fresh = load()
        self.assertNotIsInstance(fresh.OPENER, urllib.request.OpenerDirector)
        with mock.patch("http.client.HTTPSConnection.connect", side_effect=AssertionError("network")), \
                self.assertRaisesRegex(fresh.ReleasePublishError, "not configured"):
            fresh.gitlab_request("GET", "https://127.0.0.1:1/api/v4/x", fresh.ApiCredential("t921-fake-token"))


class TestMainBuildsTheOpenerFirst(unittest.TestCase):
    def test_once_from_the_validated_file_before_the_first_git_call(self):
        events: list[tuple[str, object]] = []
        ca_file = synthetic_ca_file(self)
        argv = ["publish-release.py", "--tag", "v1.2.3", "--api-v4-url", "https://gitlab.invalid/api/v4",
                "--expected-host", "gitlab.invalid", "--project-id", "1", "--token-env", "T921_TOKEN",
                "--git-ca-file", ca_file]

        def git(args):
            events.append(("git", args[0] if args[0] != "-c" else args[4]))
            raise PR.ReleasePublishError("stop after the first git call")

        with mock.patch.object(sys, "argv", argv), mock.patch.dict(os.environ, {"T921_TOKEN": "t921-placeholder"}), \
                mock.patch.object(PR, "OPENER", PR.OPENER), mock.patch.object(PR, "run_git", git), \
                mock.patch.object(PR, "build_api_opener", lambda path: events.append(("opener", path)) or "built"):
            with self.assertRaisesRegex(PR.ReleasePublishError, "stop after"):
                PR.main()
            self.assertEqual(PR.OPENER, "built")
        # T933: the first git call is the TLS-key check (config --list -z), still after the opener and before any fetch
        self.assertEqual(events, [("opener", ca_file), ("git", "config")])


if __name__ == "__main__":
    unittest.main()
