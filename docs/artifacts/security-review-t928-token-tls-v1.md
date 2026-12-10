# Security Review T928: T927 (TLS trust of the token-bearing Python calls), v1

**Based on:**
- `docs/plans/plan-210-batch-x-token-tls-follow-ups.md` (plan commit `8e09ff3a`)
- Change under review: commit `f024b1bb` on `agent/devops-engineer/T927` (parent `8e09ff3a`)
- `docs/artifacts/security-review-t922-api-ca-pin-v1.md` (source of SEC-T922-01 and SEC-T922-02)
- `docs/artifacts/tracked-debt-register-v37.md` (source of TD-T923-02)
- The orchestrator's evidence record for T928 (scratchpad `t928-evidence.md`, 2026-12-05)

**Reviewer:** security-engineer (read-only) · **Task:** T928 · **Date:** 2026-12-05

## 1. Scope and what was read

**Scope.** Everything T927 changed: `scripts/sync-wiki.py`, `scripts/publish-release.py`, the `wiki-sync` and `release` jobs in `.gitlab-ci.yml`, `tests/_helpers/loopback.py` (new), `tests/functional/test_sync_wiki_ca.py` (new), and the proxy and opener edits to `test_sync_wiki_redirects.py` and the four `test_publish_release*.py` modules. `sync-wiki.py` is reviewed as a whole because T927 rewrites the transport of every one of its token-bearing calls (§ Security Gate Protocol: a change that alters code a missing control should protect is code under review for that control).

**Read in the worktree at `f024b1bb`:**
- `scripts/sync-wiki.py`, all 261 lines.
- `scripts/publish-release.py`: lines 1-80, 690-920 (`refuse_openssl_config_env`, `_UnconfiguredOpener`, `api_tls_context`, `build_api_opener`, `gitlab_request`, `parse_args`, `main`).
- `.gitlab-ci.yml`: lines 1-40, 235-274 (`wiki-sync`) and 365-392 (`release`).
- `tests/_helpers/loopback.py` (all), `tests/functional/test_sync_wiki_ca.py` (all), `tests/functional/test_sync_wiki_redirects.py` (all).
- `tests/functional/test_publish_release.py`: lines 770-850 (`TestRequestHardening`).
- `tests/functional/test_publish_release_api_ca.py`: lines 1-60.
- Plan-210 and task-T928.

**Read in the main checkout (`develop`):**
- `scripts/publish-release.py` lines 176-203 via grep. These are the `validate_api_target` https, host and URL-parse checks, which T927 leaves unchanged.
- Every `HTTPServer(` / `_Server(` / `127.0.0.1` site in `tests/functional/test_publish_release*.py`, via grep.
- The `sync-wiki` lines of `tracked-debt-register-v37.md`.

**Not read:** `CONTRIBUTING.md`, `docs/wiki/mcp-pin-bump-checklist.md`, the T927 edits to `test_publish_release_job_token.py` and `test_publish_release_remainders.py`, and `resolve_git_ca_file` in `publish-release.py`. Section 5 says what covers them. Nothing under `tests/golden/held-out/` was opened. No secret, token file or settings file was read. Nothing was run, because this agent has no shell.

## 2. Status of the three findings

### TD-T923-02 (`sync-wiki.py` `WIKI_TOKEN` calls trust the image store): FIXED as planned, with the residual in SEC-T928-01

- `api_tls_context` (lines 136-151) creates a bare `ssl.SSLContext(PROTOCOL_TLS_CLIENT)` and sets these explicitly:
  - `CERT_REQUIRED`;
  - `check_hostname=True`;
  - `VERIFY_X509_PARTIAL_CHAIN`.
- It loads only `cafile=ca_file`. No `load_default_certs` or `set_default_verify_paths` call exists, so the image bundle and `SSL_CERT_FILE`/`SSL_CERT_DIR` are not consulted.
- `build_api_opener` (line 160) passes an `HTTPSHandler(context=…)` instance and `_RefuseRedirects`. `build_opener` therefore drops its default HTTPS handler. Redirects are still refused (SEC-T756-08 kept).
- The module default `OPENER = _UnconfiguredOpener()` (line 163) raises on every `open`, so no call can fall back to the default context.
- `main()` (lines 219-235) runs `configure_opener` before the first `request`. That function resolves `--ca-file`, or else `CI_SERVER_TLS_CA_FILE`, through `resolve_ca_file`, then calls `refuse_openssl_config_env`, then builds the opener.
- `resolve_ca_file` refuses each of these:
  - `None`;
  - an empty value;
  - a control character;
  - a relative path;
  - a stat failure;
  - a non-regular file;
  - an empty file.
- Every refusal message is a static string: no path is printed. A refusal returns exit code 2.
- The `wiki-sync` line (`.gitlab-ci.yml:267`) is `python3 -I scripts/sync-wiki.py --ca-file "${CI_SERVER_TLS_CA_FILE}"`.
- **Answer to the question:** for an `https://` API URL, every `WIKI_TOKEN` call now trusts only the given CA file. It is not true for every URL the script accepts. `CI_API_V4_URL` is not validated, so an `http://` value sends the token over plaintext with no TLS, and any https host that chains to the runner's (public) CA is accepted. See SEC-T928-01.

### SEC-T922-01 (`OPENSSL_CONF`/`OPENSSL_CONF_INCLUDE` not refused): FIXED

- `publish-release.py:696-702` raises when either name is present in the environment, even with an empty value. The message names the variable and never its value.
- `main()` calls it at line 889. That is after `resolve_git_ca_file` (888) and before `build_api_opener` (890) and the first git call (`fetch_release_refs`, 891). It therefore protects both the API calls and the git fetches.
- The same check exists in `sync-wiki.py`.
- The tests are `TestPublishReleaseRefusesOpensslConf` and `TestRefusalsBeforeAnyCall.test_main_refuses_openssl_conf_*`. They assert that no git event and no opener event occur, and that the value is absent from the message.
- **Note on timing:** `import ssl` initialises OpenSSL, so a configuration named by `OPENSSL_CONF` is loaded before the check runs. That is harmless here, because the refusal ends the run before any connection is made.

### SEC-T922-02 (local-server tests follow a developer's proxy): FIXED

- `bypass_proxies_for_loopback` sets both `no_proxy` and `NO_PROXY` to `127.0.0.1,localhost` with `mock.patch.dict` and restores them through `addCleanup`.
- Because urllib's `ProxyHandler` checks `proxy_bypass(req.host)` against the environment at request time, every request to 127.0.0.1 bypasses the proxy. This includes the `build_opener()` control openers and the `http://127.0.0.1:1` call in `TestRequestHardening`.
- It is called in these places I read:
  - `TestRequestHardening.setUp`;
  - `TestSyncWikiRefusesRedirects.setUp`;
  - `TestRefusalsBeforeAnyCall.setUp`;
  - the new proxy test.
- `TestNoLocalServerTestUsesAProxy` proves the helper works against a dead proxy, with a control case that fails without the helper. It also checks that every class whose source contains `('127.0.0.1', 0)` calls the helper, directly or through a base class.
- My grep found that every server-binding site in the publish-release tests uses exactly that literal form.
- I did not see the `_WithPki` call itself, because its file was read only to line 60. The structural test, which the orchestrator ran green, covers it.

## 3. Was any control or test weakened?

No. Specifically:
- The redirect refusal is unchanged. `test_sync_wiki_redirects.py` still asserts that a POST answered with 302 is not followed and that `_RefuseRedirects` is present and `HTTPRedirectHandler` absent. It now runs against the pinned opener.
- The one assertion T927 replaced, "OPENER is an OpenerDirector", became two stronger ones: a fresh module's opener refuses, and the opener `main()` builds is an `OpenerDirector`.
- `publish-release.py`'s order of checks only gained a step. The `release` command line is unchanged.
- `-I` on `wiki-sync` is a hardening:
  - `sync-wiki.py` imports only the standard library (lines 33-45), so `-P` stops a committed `scripts/json.py` from shadowing a module;
  - `-E` drops `PYTHONPATH` and similar variables;
  - `-s` drops user site-packages.
  - The orchestrator verified that `--help` exits 0 under `-I`.
- The fail-closed path is correct. With no CA variable on the `docker` runner, `"${CI_SERVER_TLS_CA_FILE}"` expands to `""`. `args.ca_file` is then `""`, not `None`, so the option takes precedence over the variable, and the run is refused with `must not be empty` and exit 2. The job fails, and `allow_failure: true` keeps the pipeline green with a warning. Nothing falls back to the image store. Because the failure shows only as a warning, a silent loss of wiki sync is possible until someone reads it; Section 6 addresses this.
- **Logs:**
  - No CA path is printed, by design and by test (the marker `secret` in file names is asserted absent).
  - No `OPENSSL_CONF` value is printed.
  - No token is printed.
  - Two lines are left unchanged: `print(... via {api})`, which prints the API URL, and `[FAIL] ... payload={payload}`, which prints the server's error body. A TLS failure escapes `request()` as an uncaught `URLError`, so the job prints a traceback. That traceback holds the host, not the token or the path.

## 4. New findings

### SEC-T928-01: `sync-wiki.py` sends `WIKI_TOKEN` to an unvalidated `CI_API_V4_URL` and `CI_PROJECT_ID` (no https, host or shape check)
- **Severity:** SECURITY:MEDIUM. This is also a breach of Immutable Security Constraint 4 ("No unvalidated external input … environment variables … must be validated before use") in code under review.
- **Category:** OWASP A02 (cleartext transmission) / A05 / A10-adjacent (token destination taken from configuration without validation).
- **Location:**
  - `scripts/sync-wiki.py:221-222`: `api = os.environ.get("CI_API_V4_URL", …)` and `project_id = …`, used raw;
  - `:201-202`: `base = f"{api}/projects/{project_id}/wikis"`;
  - `:160`: `build_opener` keeps its default `HTTPHandler`.
- **Description:** T921's pattern in `publish-release.py` has two parts:
  - the CA pin;
  - `validate_api_target` (https only, a host name, no userinfo, query or fragment, an `/api/v4` path whose segments are never `.` or `..`, a digits-only project id) plus a host pin (`--expected-host`, `CI_SERVER_HOST`).

  T927 copied only the first part into `sync-wiki.py`. Two gaps follow:
  - With `CI_API_V4_URL=http://…`, the request goes through the default `HTTPHandler` with no TLS at all. `test_sync_wiki_redirects.py` itself drives the pinned opener over `http://127.0.0.1`, which shows the opener accepts http.
  - With an `https://` URL for another host, the pin does not bind the host. The runner's file anchors a public CA (the Sectigo/USERTrust chain, plan-206 Facts), so any certificate that CA issues for the other host verifies.

  `CI_PROJECT_ID` goes into the path unescaped, so a value such as `1/../../x` retargets the token-bearing call within the API.
- **Impact:** A project or group CI/CD variable that overrides `CI_API_V4_URL` or `CI_PROJECT_ID` can redirect the `WIKI_TOKEN` (scope `api`) to another host, or send it in cleartext. GitLab allows a variable to override a predefined one. Setting such a variable takes Maintainer rights, but no merge request, whereas the `develop` branch is protected. Where `WIKI_TOKEN` is masked and hidden, or protected, that is a path to a token the Maintainer could not otherwise read. This is not verified: I did not read the variable's settings. No outside attacker path was found.
- **Remediation:**
  - Duplicate `validate_api_target` and the host pin into `sync-wiki.py`, as was done for the CA checks.
  - Pass `--expected-host "${CI_SERVER_HOST}"` on the `wiki-sync` line.
  - Validate both values in `main()` before `configure_opener`, and before any call.
  - Extend `TestTheTwoImplementationsStayEquivalent` with an accept/refuse table for the API target.
  - Optionally, refuse plain HTTP in the opener as a second layer.
- **Code example:**
  ```python
  # Before (scripts/sync-wiki.py)
  api = os.environ.get("CI_API_V4_URL", "https://gitlab.com/api/v4")
  project_id = os.environ.get("CI_PROJECT_ID")

  # After (same checks as publish-release.validate_api_target, T675; messages never echo the value)
  API_PATH_RE = re.compile(r"(/(?!\.{1,2}(?:/|$))[A-Za-z0-9._~-]+)*/api/v4")

  def validate_api_target(api: str, project_id: str, expected_host: str | None) -> None:
      parts = urllib.parse.urlsplit(api)
      if CONTROL_CHARS_RE.search(api) or parts.scheme != "https" or not parts.hostname:
          raise WikiSyncError("invalid CI_API_V4_URL: must be an https URL with a host name")
      if parts.username or parts.password or parts.query or parts.fragment or not API_PATH_RE.fullmatch(parts.path):
          raise WikiSyncError("invalid CI_API_V4_URL: unexpected shape")
      if expected_host is not None and parts.hostname != expected_host.lower():
          raise WikiSyncError("invalid CI_API_V4_URL: host does not match --expected-host")
      if not re.fullmatch(r"[0-9]+", project_id or ""):
          raise WikiSyncError("invalid CI_PROJECT_ID: must be digits")

  class _RefuseHttp(urllib.request.HTTPHandler):          # optional second layer
      def http_open(self, req):
          raise WikiSyncError("plain http refused")
  # build_opener(_RefuseRedirects, _RefuseHttp, HTTPSHandler(context=...))
  ```
  ```yaml
  - python3 -I scripts/sync-wiki.py --ca-file "${CI_SERVER_TLS_CA_FILE}" --expected-host "${CI_SERVER_HOST}"
  ```
  The CI pin tests will need updating: `WIKI_SYNC_COMMAND` in `test_sync_wiki_ca.py` and the job-token test.

### SEC-T928-02: The equivalence guard does not compare the CA-file resolvers structurally
- **Severity:** SECURITY:LOW
- **Category:** OWASP A08 (integrity of a duplicated security control)
- **Location:** `tests/functional/test_sync_wiki_ca.py:311-355`
- **Description:**
  - AST equality covers only `api_tls_context` and `refuse_openssl_config_env`.
  - `resolve_ca_file` and `resolve_git_ca_file` are compared only on the fixed table of 11 cases (9 refused, 2 accepted).
  - `_RefuseRedirects` and `_UnconfiguredOpener` are compared by class name only, through the handler-name list. Behaviour tests elsewhere cover them.
  - A refusal later added to one resolver passes the guard unless someone also adds a table case.
- **Impact:** The two copies could drift silently, and the `sync-wiki` copy could fall behind a future hardening. Nothing is exploitable today.
- **Remediation:** Add `resolve_ca_file` and `resolve_git_ca_file`, and `_RefuseRedirects.redirect_request`, to the AST comparison. Normalise string constants, for example by replacing every `ast.Constant` of type `str` with a placeholder, and normalise the error names. Once SEC-T928-01 is fixed, also compare `validate_api_target`.
  ```python
  # After: strip message text, then compare
  for n in ast.walk(node):
      if isinstance(n, ast.Constant) and isinstance(n.value, str): n.value = "S"
      if isinstance(n, ast.JoinedStr): n.values = [ast.Constant("S")]
  ```

### SEC-T928-03: Two guard tests are weaker than they read
- **Severity:** SECURITY:LOW
- **Category:** OWASP A08 (test integrity, mild security theater)
- **Location:**
  - `tests/functional/test_sync_wiki_ca.py:382-389` (`test_mutations_of_the_line_are_detected`);
  - `:419-434` (`test_every_class_that_serves_on_loopback_bypasses_proxies`).
- **Description:**
  - **The mutations test** asserts that four hand-mutated literals differ from the job's current line. That holds trivially whenever `test_the_script_line_passes_the_runner_ca_file_under_isolated_mode` (exact equality) passes, so it detects nothing on its own.
  - **The structural proxy test** finds serving classes only by the literal source text `('127.0.0.1', 0)`. It credits a class when the text `bypass_proxies_for_loopback(self)` appears anywhere in its source. A server bound through a variable, a module-level helper, or `localhost` would be missed, and so would a call placed in a method that never runs. Today's binding sites all use the literal form (grep), so there is no current gap.
- **Impact:** None today. Future edits could pass these tests while losing the property they name.
- **Remediation:**
  - Delete the mutations test, or turn it into a real check: run the exact-equality assertion against each mutated job dict and assert that it fails.
  - In the structural test, match any `ast.Tuple` whose first element is the constant `"127.0.0.1"` or `"localhost"`. Require the helper call inside `setUp`/`setUpClass`, or in the method that starts the server.

## 5. Verified and not verified

**Verified by reading (this review):**
- the CA-pinned context, opener and module default in `sync-wiki.py`;
- the order of operations in both `main()`s;
- the static refusal messages, which print no path and no value;
- the `wiki-sync` line with `-I` and `--ca-file`, plus `allow_failure: true`, no `tags` and no `variables`;
- the `release` line unchanged;
- the stdlib-only imports of `sync-wiki.py`;
- `api_tls_context` and `refuse_openssl_config_env`, byte-for-byte the same logic in both scripts apart from the error class and the option name;
- the redirect test strengthened, not weakened;
- the proxy helper's mechanism and its use in the classes read;
- every server-binding site in the publish-release tests using the literal form;
- the absence of URL and project-id validation in `sync-wiki.py` (SEC-T928-01).

**Verified by the orchestrator, not re-checked here:**
- the 12-file diff scope;
- `--help` under `-I`;
- the replacement assertion in `test_publish_release_job_token.py`;
- the green runs of the seven named test modules.

**Claimed by T927, not verified:**
- 20 of 20 mutations caught;
- the gate counts (0) and the 680 + 966 targeted test runs;
- the 11-case table producing equal verdicts (the test was read; its run was the orchestrator's);
- `resolve_git_ca_file`'s own checks (not read);
- the wording of `CONTRIBUTING.md` and the checklist. Only the three strings pinned by `test_the_docs_name_the_line_and_the_runtime_proof` are known.

**Not done:**
- **The GitLab CI lint.** glab had no token in this session. It must pass before merge.

**Not verified at runtime:**
- whether the `docker` runner provides `CI_SERVER_TLS_CA_FILE` for `wiki-sync`, and whether that file anchors the API host's chain;
- whether the pinned `python:3.12-alpine` image sets `OPENSSL_CONF` (not expected; that would fail the job closed);
- what the image's default `openssl.cnf` under `OPENSSLDIR` contains. It is controlled by the image digest and is outside T927.

**Out of threat model:** other process-environment controls such as `OPENSSL_MODULES` and `LD_PRELOAD`. Anyone who can set them in the job already controls the process.

## 6. What the runtime proof must show (first `wiki-sync` run on `develop` after the merge)

1. **The job ran and was not skipped.** The line `WIKI_TOKEN is not set — skipping wiki sync.` must be absent. If it is present, the run proves nothing.
2. **The job ran on a `docker` (`default.tags`) runner,** not the release-gate runner 59129270. Read the runner id in the job header.
3. **The script line is as committed.** The log shows `$ python3 -I scripts/sync-wiki.py --ca-file "${CI_SERVER_TLS_CA_FILE}"`, unexpanded, plus `--expected-host` once SEC-T928-01 is fixed.
4. **No refusal line appears:** no `ERROR: --ca-file or CI_SERVER_TLS_CA_FILE is required`, `invalid --ca-file: …` or `refusing the API TLS context: … is set`.
5. **The sync completed:** the log has `Syncing N wiki page(s) …` and `Done. N ok, 0 failed.`, the job exits 0, and there is no `CERTIFICATE_VERIFY_FAILED`.
6. **Nothing secret in the log:** no token value, no CA file path, no `OPENSSL_CONF` value.

**How to read a failure:**
- `invalid --ca-file: must not be empty` means the runner provides no file. That needs the user, since a runner change is theirs. Until then wiki sync is off, and the job shows only an `allow_failure` warning, so the orchestrator must record it and not leave it unread.
- `CERTIFICATE_VERIFY_FAILED` means the runner's file does not anchor the API host's chain.
- A plain `required` message means the variable is unset and the expansion did not happen as expected.

## Findings summary

| ID | Severity | Status |
|----|----------|--------|
| TD-T923-02 | (LOW, tracked) | Fixed for https URLs; residual raised as SEC-T928-01 |
| SEC-T922-01 | (from T922) | Fixed |
| SEC-T922-02 | (from T922) | Fixed |
| SEC-T928-01 | SECURITY:MEDIUM + Immutable Constraint 4 | Open, blocking |
| SEC-T928-02 | SECURITY:LOW | Open, tracked debt |
| SEC-T928-03 | SECURITY:LOW | Open, tracked debt |

## VERDICT: FAIL

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 1 | 0 | 1 |
| LOW | 2 | 0 | 2 |

### Justification
T927 fixes TD-T923-02 as planned, as well as SEC-T922-01 and SEC-T922-02. It weakens no control or test, and its additions (`-I`, the fail-closed default opener, the redaction of paths and values) are sound.

The verdict is still FAIL because of SEC-T928-01. `sync-wiki.py`, whose token-bearing transport T927 rewrote, sends `WIKI_TOKEN` to `CI_API_V4_URL` and `CI_PROJECT_ID` without validating them: no https, host or shape check. That breaches Immutable Security Constraint 4, and § Security Gate Protocol item 2 makes such a breach `fail` whatever its grade. The finding's own grade is MEDIUM. The fix is small: duplicate `validate_api_target` and the host pin from `publish-release.py` (T675) and extend the equivalence test.

My reading is that a GitLab predefined variable is "input from outside the system boundary", as the constraint's own list of examples ("environment variables") says. If the user rules otherwise, SEC-T928-01 would stand as a MEDIUM with a remediation plan, and the verdict would be CONDITIONAL_PASS.

### Conditions (if CONDITIONAL_PASS)
- Not applicable. For the re-review: SEC-T928-02 and SEC-T928-03 are LOW, owner devops-engineer, tracked as debt in batch X (register v38). They may be fixed together with SEC-T928-01.

### Blockers (if FAIL)
- **B-T928-01:** SEC-T928-01, unvalidated `CI_API_V4_URL`/`CI_PROJECT_ID` as the destination of `WIKI_TOKEN` (Immutable Constraint 4).
  - severity: SECURITY:MEDIUM (constraint breach, blocking)
  - affected_assets: `scripts/sync-wiki.py` (`main`, `upsert_page`, `build_api_opener`), the `wiki-sync` job line, `tests/functional/test_sync_wiki_ca.py`, `test_publish_release_job_token.py` (pin of the line)
  - owner: devops-engineer
  - retry attempt: 1
  - escalation: orchestrator; release manager if the same finding fails two remediation cycles
- **B-T928-02:** the GitLab CI lint has not run on `f024b1bb`.
  - type: external (glab authentication)
  - severity: minor
  - It must pass on the fixed commit before merge.
  - owner: orchestrator

### OWASP Coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 0 |
| A02: Cryptographic Failures | Yes | 1 (SEC-T928-01) |
| A03: Injection | Yes | 0 (`CI_PROJECT_ID` in the path is part of SEC-T928-01) |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 0 (allow_failure visibility noted in § 6) |
| A06: Vulnerable Components | Yes (no dependency change; stdlib only) | 0 |
| A07: Auth Failures | Yes | 0 |
| A08: Data Integrity Failures | Yes | 2 (SEC-T928-02, -03) |
| A09: Logging & Monitoring | Yes | 0 |
| A10: SSRF | Yes | 0 (destination validation is in SEC-T928-01) |

## Gate Verdict

**Gate:** security
**Verdict:** FAIL
**Scope:** T927 (`f024b1bb`), plan-210
**Blocking:** SEC-T928-01 (MEDIUM + Immutable Security Constraint 4); CI lint not run
**Non-blocking:** SEC-T928-02 (LOW), SEC-T928-03 (LOW), tracked as debt
**Resolved by the change:** TD-T923-02 (for https URLs), SEC-T922-01, SEC-T922-02
**Next:** a fix task for SEC-T928-01 (devops-engineer), then a security re-review (T928 v2). Run the CI lint on the fixed commit, and after merge read the first `wiki-sync` run on `develop` against § 6.

## Orchestrator addendum (2026-12-05)

- **Confirmed:** `scripts/sync-wiki.py:221-222` reads `CI_API_V4_URL` and `CI_PROJECT_ID` without validation, while `scripts/publish-release.py` has `validate_api_target` (line 200) and `resolve_expected_host` (line 214). The gap predates T927 (sync-wiki never validated them); T927 rewrote that script's token transport, so it is in scope.
- **Routing:** per the Validation Gates rule (FAIL blocks; the orchestrator creates the fix and re-routes), T927 continues with SEC-T928-01, and with SEC-T928-02 and -03 since they touch the same test module; then T928 re-reviews (v2). The CI lint runs on the fixed commit once GitLab authentication is back.
