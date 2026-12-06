#!/usr/bin/env python3
"""
Sync docs/wiki/*.md to the GitLab project Wiki via REST API.

- Filename → slug:  'quick-start.md' → 'quick-start'
- Title:
    * If the file starts with YAML frontmatter containing `title: …`, use that.
    * Otherwise derive from slug: 'quick-start' → 'Quick Start'.
  Frontmatter is stripped before upload.
- 'README.md' is skipped (it's our internal contributor doc, not a wiki page).
- For each file: tries PUT to update an existing page, falls back to POST to
  create. Failures on individual pages do not abort the sync.

Required environment:
  CI_API_V4_URL    e.g. https://gitlab.com/api/v4    (set by GitLab CI)
  CI_PROJECT_ID    numeric project id                (set by GitLab CI)
  WIKI_TOKEN       project access token, scope `api` (CI/CD variable)

WIKI_TOKEN (TD-T929-01): a project access token with role Planner, the least role that can write the wiki (GitLab's
permissions table, https://docs.gitlab.com/user/permissions/, "Project permissions for wikis": Planner, Developer,
Maintainer and Owner can create and edit pages; Guest can only view the wiki, and Reporter cannot edit it), scope
``api``, held in a Protected and Masked CI/CD variable, and renewed before it expires. HTTP 401 (token revoked or
expired) and 403 (role too low) get a static hint beside the [FAIL] line; no message prints the token.

API target (T927, SEC-T928-01): ``CI_API_V4_URL`` and ``CI_PROJECT_ID`` are validated before any call, with the
checks of ``validate_api_target`` in scripts/publish-release.py (https only, a host name, no user information, query
or fragment, an ``/api/v4`` path without ``.``/``..`` segments, a digits-only project id), and the host is pinned to
``--expected-host``, else ``CI_SERVER_HOST`` (required in CI). The opener also refuses plain ``http://``. The CI job
passes the literal ``--expected-host gitlab.com`` (SEC-T928-05), so no CI variable chooses the host that receives
``WIKI_TOKEN``; the ``CI_SERVER_HOST`` fallback is for a manual run.

TLS (T927, TD-T923-02): every API call trusts only the CA file given by ``--ca-file`` (CI: the runner's file,
``--ca-file "${CI_SERVER_TLS_CA_FILE}"``) or, without the option, by ``CI_SERVER_TLS_CA_FILE``. ``main()`` validates
that file and refuses ``OPENSSL_CONF``/``OPENSSL_CONF_INCLUDE`` before the first call, then builds the opener from
it; nothing falls back to Python's default trust store (the image bundle, ``SSL_CERT_FILE``/``SSL_CERT_DIR``). The
same checks as ``scripts/publish-release.py`` (T919, T921, SEC-T922-01), duplicated on purpose because that script
runs under ``python3 -I`` and imports nothing from ``scripts/``; tests/functional/test_sync_wiki_ca.py keeps the two
equivalent.

Run locally with:
  CI_API_V4_URL=https://gitlab.com/api/v4 \\
  CI_PROJECT_ID=82070979 \\
  WIKI_TOKEN=glpat-... \\
    python3 -I scripts/sync-wiki.py --ca-file /absolute/path/to/ca-bundle.pem --expected-host gitlab.com
"""
from __future__ import annotations

import argparse
import json
import os
import re
import ssl
import stat
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

WIKI_DIR = Path(__file__).resolve().parent.parent / "docs" / "wiki"
SKIP_FILES = {"README.md"}

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?\n)---\s*\n", re.DOTALL)
TITLE_LINE_RE = re.compile(r"^title:\s*(.+?)\s*$", re.MULTILINE)
CONTROL_CHARS_RE = re.compile(r"[\x00-\x1f\x7f]")
CA_FILE_VARIABLE = "CI_SERVER_TLS_CA_FILE"
API_PATH_RE = re.compile(r"(/(?!\.{1,2}(?:/|$))[A-Za-z0-9._~-]+)*/api/v4")
OPENSSL_CONFIG_ENV = ("OPENSSL_CONF", "OPENSSL_CONF_INCLUDE")
# TD-T929-01 (c): a static hint for the two answers that point at WIKI_TOKEN itself. Fixed text only: no token, no URL,
# no response header. Roles per GitLab's permissions table (docs.gitlab.com/user/permissions, wikis).
AUTH_HINTS = {
    401: ("hint: HTTP 401: GitLab did not accept WIKI_TOKEN; the token is probably revoked or expired. Create a new "
          "project access token (role Planner, scope api) and update the WIKI_TOKEN CI/CD variable (docs/wiki/README.md)."),
    403: ("hint: HTTP 403: the token's role is too low to write the wiki. It needs role Planner, Developer, Maintainer "
          "or Owner; Guest and Reporter cannot edit wiki pages (docs/wiki/README.md)."),
}


class WikiSyncError(RuntimeError):
    """A refusal before any API call (CA file, OpenSSL configuration, unconfigured opener). Never carries a path."""


def slug_from_filename(name: str) -> str:
    return name.removesuffix(".md")


def title_from_slug(slug: str) -> str:
    return " ".join(part.capitalize() for part in slug.replace("_", "-").split("-"))


def parse_frontmatter(text: str) -> tuple[str | None, str]:
    """Return (title-or-None, body-without-frontmatter)."""
    m = FRONTMATTER_RE.match(text)
    if not m:
        return None, text
    block = m.group(1)
    body = text[m.end():]
    title_match = TITLE_LINE_RE.search(block)
    title = title_match.group(1).strip().strip('"').strip("'") if title_match else None
    return title, body


class _RefuseRedirects(urllib.request.HTTPRedirectHandler):
    """Never follow a redirect: urllib would re-send the PRIVATE-TOKEN header to the new location (SEC-T756-08).

    The same handler as ``scripts/publish-release.py``; the 3xx reaches the caller as an HTTPError and the
    page counts as failed.
    """

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        return None


class _RefuseHttp(urllib.request.HTTPHandler):
    """T927 (SEC-T928-01), a second layer behind validate_api_target: the token never travels over plain http."""

    def http_open(self, req):  # noqa: ARG002
        raise WikiSyncError("plain http refused: the wiki API is reached over https only")


def _api_url_problem(api_v4_url: str, expected_host: str | None) -> str | None:
    """Return why ``api_v4_url`` is not an acceptable API base, or None when it is (as in publish-release.py)."""
    if not api_v4_url.startswith("https://"):
        return "must start with https://"
    if any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 or ch == "\\" for ch in api_v4_url):
        return "must not contain whitespace, control characters or backslashes"
    try:
        parts = urllib.parse.urlsplit(api_v4_url)
        parts.port  # noqa: B018 -- raises ValueError on a malformed or out-of-range port
    except ValueError:
        return "is not a valid URL"
    if parts.scheme != "https" or not parts.hostname:
        return "must be an https URL with a host name"
    if "@" in parts.netloc or parts.username is not None or parts.password is not None:
        return "must not contain user information"
    if parts.query or parts.fragment or "?" in api_v4_url or "#" in api_v4_url:
        return "must not contain a query or a fragment"
    if not API_PATH_RE.fullmatch(parts.path):
        return "must end with /api/v4 (no trailing slash)"
    if expected_host is not None and parts.hostname.lower() != expected_host.strip().lower():
        return "host does not match the expected GitLab host"
    return None


def validate_api_target(api_v4_url: str, project_id: str, expected_host: str | None = None) -> None:
    """T927 (SEC-T928-01): fail closed unless the API base is a clean https ``.../api/v4`` URL and the project id is
    digits; ``expected_host`` pins the host. The checks of publish-release.py (T675); no message echoes a value."""
    problem = _api_url_problem(api_v4_url, expected_host)
    if problem:
        raise WikiSyncError(f"invalid CI_API_V4_URL: {problem}")
    if not (project_id.isascii() and project_id.isdigit()):
        raise WikiSyncError("invalid CI_PROJECT_ID: must be all ASCII digits")


def resolve_expected_host(flag: str | None, environ: dict[str, str] | None = None) -> str | None:
    """The host to pin: ``--expected-host``, else ``$CI_SERVER_HOST``; required in CI, never empty (as in
    publish-release.py). An empty value (an unset CI variable expands to ``""``) is an error, not "no pin"."""
    environ = os.environ if environ is None else environ
    host = flag if flag is not None else environ.get("CI_SERVER_HOST")
    if host is None:
        if environ.get("CI"):
            raise WikiSyncError("--expected-host is required in CI (the job passes --expected-host gitlab.com)")
        return None
    if not host.strip():
        raise WikiSyncError("invalid --expected-host: must not be empty")
    return host.strip()


class _UnconfiguredOpener:
    """T927 (TD-T923-02): the opener until main() builds it from the validated CA file. Any ``open`` fails closed, so
    no call can fall back to a default-context opener (the image's bundle, SSL_CERT_FILE/SSL_CERT_DIR)."""

    def open(self, request, timeout=None):  # noqa: ARG002
        raise WikiSyncError("wiki API opener not configured: it is built from the validated --ca-file")


def resolve_ca_file(path: str | None) -> str:
    """T927 (TD-T923-02): the CA file every API call trusts, or a refusal before any call.

    The checks of ``resolve_git_ca_file`` in scripts/publish-release.py (T919): refused are no value, an empty value,
    a control character, a relative path, a path that does not resolve to a regular file (a directory, a device, a
    FIFO, a dangling link) and an empty file. Nothing falls back to the image's CA store. The messages never print
    the path.
    """
    if path is None:
        raise WikiSyncError(f'--ca-file or {CA_FILE_VARIABLE} is required (CI: --ca-file "${{{CA_FILE_VARIABLE}}}")')
    if not path:
        raise WikiSyncError("invalid --ca-file: must not be empty (is tls-ca-file set on the runner?)")
    if CONTROL_CHARS_RE.search(path):
        raise WikiSyncError("invalid --ca-file: must not contain a control character")
    if not os.path.isabs(path):
        raise WikiSyncError("invalid --ca-file: must be an absolute path")
    try:
        status = os.stat(path)
    except OSError:
        raise WikiSyncError("invalid --ca-file: does not exist or cannot be read") from None
    if not stat.S_ISREG(status.st_mode):
        raise WikiSyncError("invalid --ca-file: must be a regular file")
    if status.st_size == 0:
        raise WikiSyncError("invalid --ca-file: must not be an empty file")
    return path


def refuse_openssl_config_env(environ: dict[str, str] | None = None) -> None:
    """T927 (SEC-T922-01): an OpenSSL configuration file could set a verify store beside the pinned file (its
    ``system_default`` section). Refused when set at all, even empty; the message names the variable, never its value."""
    environ = os.environ if environ is None else environ
    present = [name for name in OPENSSL_CONFIG_ENV if name in environ]
    if present:
        raise WikiSyncError(f"refusing the API TLS context: {', '.join(present)} is set")


def api_tls_context(ca_file: str) -> ssl.SSLContext:
    """T927 (TD-T923-02): a TLS client context that trusts the certificates of ``ca_file`` and nothing else.

    As ``api_tls_context`` in scripts/publish-release.py (T921): a bare SSLContext loads no default CA; CERT_REQUIRED
    and hostname checking are set explicitly; VERIFY_X509_PARTIAL_CHAIN lets a certificate of the file anchor the
    chain (Python 3.12 does not set it); VERIFY_X509_STRICT is deliberately not set. The messages never print the path.
    """
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.verify_mode = ssl.CERT_REQUIRED
    context.check_hostname = True
    context.verify_flags |= ssl.VERIFY_X509_PARTIAL_CHAIN
    try:
        context.load_verify_locations(cafile=ca_file)
    except (ssl.SSLError, OSError):
        raise WikiSyncError("invalid --ca-file: holds no certificate that TLS can load") from None
    return context


def build_api_opener(ca_file: str) -> urllib.request.OpenerDirector:
    """T927 (TD-T923-02): redirects refused (SEC-T756-08), plain http refused (SEC-T928-01), HTTPS verified against
    ``ca_file`` only.

    Passing an HTTPSHandler instance makes build_opener drop its default HTTPSHandler; ``ca_file`` must come from
    resolve_ca_file.
    """
    https = urllib.request.HTTPSHandler(context=api_tls_context(ca_file))
    return urllib.request.build_opener(_RefuseRedirects, _RefuseHttp, https)


OPENER = _UnconfiguredOpener()  # main() replaces it with build_api_opener(<validated file>)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Sync docs/wiki/*.md to the GitLab project Wiki.")
    parser.add_argument("--ca-file", default=None,
                        help=f"absolute path of the only CA file the API calls trust (CI: \"${{{CA_FILE_VARIABLE}}}\"); "
                             f"default: the value of {CA_FILE_VARIABLE}")
    parser.add_argument("--expected-host", default=None,
                        help="the only host CI_API_V4_URL may name (CI: gitlab.com); default: $CI_SERVER_HOST, "
                             "required in CI")
    return parser.parse_args(argv)


def configure_opener(ca_file: str | None) -> None:
    """T927: validate the file, refuse an OpenSSL configuration, then build the opener; before any API call."""
    global OPENER
    path = resolve_ca_file(ca_file if ca_file is not None else os.environ.get(CA_FILE_VARIABLE))
    refuse_openssl_config_env()
    OPENER = build_api_opener(path)


def refuse_unsafe_token(token: str) -> None:
    """T927 (SEC-T928-06): a control character (CR or LF above all) would make http.client raise ``ValueError`` with the
    whole header value, the token, in a traceback. Refused before any call, as publish-release.py's resolve_token does;
    the message names the variable, never the value."""
    if CONTROL_CHARS_RE.search(token):
        raise WikiSyncError("WIKI_TOKEN contains a control character")


def request(method: str, url: str, token: str, body: dict | None = None) -> tuple[int, dict | None]:
    data = None
    headers = {"PRIVATE-TOKEN": token}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with OPENER.open(req, timeout=30) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8") or "null")
    except urllib.error.HTTPError as e:
        try:
            payload = json.loads(e.read().decode("utf-8") or "null")
        except Exception:
            payload = None
        return e.code, payload


def upsert_page(api: str, project_id: str, token: str, slug: str, title: str, content: str) -> bool:
    base = f"{api}/projects/{project_id}/wikis"
    update_url = f"{base}/{urllib.parse.quote(slug, safe='')}"
    body = {"title": title, "content": content, "format": "markdown"}

    code, payload = request("PUT", update_url, token, body)
    if code == 200 and payload and payload.get("slug"):
        print(f"  [updated] {slug}")
        return True

    code, payload = request("POST", base, token, body)
    if code in (200, 201) and payload and payload.get("slug"):
        print(f"  [created] {slug}")
        return True

    print(f"  [FAIL] {slug}: HTTP {code} payload={payload}")
    hint = AUTH_HINTS.get(code)
    if hint:
        print(f"  {hint}")
    return False


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    api = os.environ.get("CI_API_V4_URL", "https://gitlab.com/api/v4")
    project_id = os.environ.get("CI_PROJECT_ID")
    token = os.environ.get("WIKI_TOKEN")

    if not project_id:
        print("ERROR: CI_PROJECT_ID is not set.", file=sys.stderr)
        return 2
    if not token:
        print("ERROR: WIKI_TOKEN is not set.", file=sys.stderr)
        return 2
    try:
        refuse_unsafe_token(token)  # T927 (SEC-T928-06): first, so no later step can print or send a bad value
        validate_api_target(api, project_id, resolve_expected_host(args.expected_host))  # T927 (SEC-T928-01)
        configure_opener(args.ca_file)  # T927: before the first call that carries the token; no fallback store
    except WikiSyncError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if not WIKI_DIR.is_dir():
        print(f"ERROR: wiki directory not found: {WIKI_DIR}", file=sys.stderr)
        return 2

    files = sorted(p for p in WIKI_DIR.glob("*.md") if p.name not in SKIP_FILES)
    if not files:
        print("No wiki pages to sync.")
        return 0

    print(f"Syncing {len(files)} wiki page(s) to project {project_id} via {api}")
    failures = 0
    for path in files:
        slug = slug_from_filename(path.name)
        raw = path.read_text(encoding="utf-8")
        explicit_title, content = parse_frontmatter(raw)
        title = explicit_title or title_from_slug(slug)
        if not upsert_page(api, project_id, token, slug, title, content):
            failures += 1

    print(f"Done. {len(files) - failures} ok, {failures} failed.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
