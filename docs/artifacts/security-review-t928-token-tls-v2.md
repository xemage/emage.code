# Security Review T928: T927 (TLS trust of the token-bearing Python calls), v2

**Based on:**
- `docs/artifacts/security-review-t928-token-tls-v1.md` (v1, FAIL on SEC-T928-01)
- Change under review: commit `46132c93` on `agent/devops-engineer/T927`. Its parent is `731e2cc7`, which holds v1, the orchestrator's addendum and the plan-210 Addendum. The base change is `f024b1bb`.
- `docs/plans/plan-210-batch-x-token-tls-follow-ups.md` (with its Addendum)
- `docs/artifacts/security-review-t922-api-ca-pin-v1.md` (SEC-T922-01, SEC-T922-02)
- The orchestrator's v2 message of 2026-12-05 (what T927 claims, what the orchestrator verified)

**Reviewer:** security-engineer (read-only) · **Task:** T928 (re-review) · **Date:** 2026-12-05

## 1. Scope and what was read

**Scope.** The fix commit `46132c93` for SEC-T928-01, -02 and -03, and `scripts/sync-wiki.py` as a whole once more: its token-bearing path is the code under review.

**Read in the worktree at `46132c93`:**
- `scripts/sync-wiki.py`, lines 45-328: every function, including `_RefuseHttp`, `_api_url_problem`, `validate_api_target`, `resolve_expected_host`, `build_api_opener`, `parse_args`, `configure_opener`, `request` and `main`.
- `scripts/publish-release.py`, lines 165-256: `_api_url_problem`, `validate_api_target`, `resolve_expected_host` and `resolve_token`. Lines 690-920 were read in v1; the orchestrator reports that T927 left that range unchanged in this commit.
- `.gitlab-ci.yml`, lines 253-275 (`wiki-sync`).
- `tests/functional/test_sync_wiki_ca.py`, lines 36-55 and 100-634.
- `tests/functional/test_sync_wiki_redirects.py`, lines 55-112.

**Fetched:** CPython 3.12 `Lib/http/client.py`, `HTTPConnection.putheader` (raw GitHub source), for SEC-T928-06.

**Not read:**
- lines 1-35 and 56-99 of `test_sync_wiki_ca.py` (imports, handler and PKI classes);
- the docs edits;
- the other test-file edits in the 7-file diff.

**Not run:** nothing was executed, because this agent has no shell. Nothing under `tests/golden/held-out/` was opened. No secret, token file or settings file was read.

## 2. Status of all six findings

| ID | Status in v2 |
|----|--------------|
| TD-T923-02 | **Fixed** (as in v1). The residual raised in v1 is now closed by the SEC-T928-01 fix. |
| SEC-T922-01 | **Fixed** (as in v1; unchanged in this commit). |
| SEC-T922-02 | **Fixed** (as in v1). The proof is now stronger: a live recording proxy, with a control. |
| SEC-T928-01 | **Fixed**, see 2.1 |
| SEC-T928-02 | **Fixed**, residual raised as SEC-T928-04 (LOW), see 2.2 |
| SEC-T928-03 | **Fixed**, residual raised as SEC-T928-07 (LOW), see 2.3 |

### 2.1 SEC-T928-01: FIXED
- **Same logic as `publish-release.py`.** I read `_api_url_problem`, `validate_api_target` and `resolve_expected_host` in both scripts side by side. Their logic is identical. The only differences are the error class and the field names in the messages (`CI_API_V4_URL`/`CI_PROJECT_ID` in place of `--api-v4-url`/`--project-id`). `API_PATH_RE` is the same pattern (`sync-wiki.py:59`, `publish-release.py:74`).
- **Order in `main()`** (lines 285-302):
  - the presence checks of `CI_PROJECT_ID` and `WIKI_TOKEN`;
  - then `validate_api_target(api, project_id, resolve_expected_host(args.expected_host))`;
  - then `configure_opener`;
  - all inside one `try` that turns every `WikiSyncError` into `ERROR: …` and exit 2, before the first `upsert_page`.
- **The CI line** (`.gitlab-ci.yml:268`) is `python3 -I scripts/sync-wiki.py --ca-file "${CI_SERVER_TLS_CA_FILE}" --expected-host "${CI_SERVER_HOST}"`.
- **Plain http is refused twice.**
  - `_RefuseHttp` subclasses `HTTPHandler`, so `build_opener` drops its default `HTTPHandler`.
  - Its `http_open` raises before any connection is made.
  - `test_the_production_opener_refuses_plain_http_and_sends_nothing` asserts that the server sees nothing.
  - The handler-shape test asserts `_RefuseHttp` is present and `HTTPHandler` absent.
- **`resolve_expected_host` semantics match.** It takes the flag, else `CI_SERVER_HOST`. With neither set it returns `None` outside CI and refuses in CI. An empty or blank value is refused, not treated as "no pin". The comparison is `hostname.lower()` against `expected.strip().lower()`. A trailing dot or an IDN form fails closed. The 7-case `HOST_PINS` table drives both copies.
- **`CI_API_V4_URL` default** (`https://gitlab.com/api/v4` when the variable is unset): acceptable.
  - Outside CI it is an https URL with a fixed host, and the CA file is still mandatory.
  - In CI, GitLab always sets the variable. If it were unset, the default is still checked against the mandatory pin `CI_SERVER_HOST`, so the token can only go to that host. On a self-hosted instance the default fails closed.
- **Leaks through a refusal.** Every `WikiSyncError` message is a static string plus a static reason. No URL, user information, project id, host or path is echoed. `test_main_refuses_a_bad_api_target_…` asserts that the user-information marker and `evil` are absent from stderr. After validation, the `Syncing … via {api}` line can print only a clean https `/api/v4` URL and a digits-only project id. **Exception:** a token value can reach the log through the standard library; see SEC-T928-06.
- **`publish-release.py` without `_RefuseHttp`: acceptable.**
  - Its only URLs come from `--api-v4-url`, which `validate_api_target` checks in `main()` (line 882) and again in `create_or_update_release` (line 821) before each request.
  - Redirects are refused, so no request can be switched to http.
  - The equivalence test records the one intended difference in the handler set.
  - Parity is optional hardening (informational, no id).
- **Constraint 4 for the inputs raised in v1** (`CI_API_V4_URL`, `CI_PROJECT_ID`, and now `CI_SERVER_HOST`): these are now validated before use. `WIKI_TOKEN` is not; see SEC-T928-06.

### 2.2 SEC-T928-02: FIXED, with a residual
- **AST comparison.** `test_the_function_bodies_match_apart_from_names_and_messages` compares seven pairs: `api_tls_context`, `refuse_openssl_config_env`, `resolve_ca_file`/`resolve_git_ca_file`, `_RefuseRedirects.redirect_request`, `validate_api_target`, `_api_url_problem` and `resolve_expected_host`. Before comparing, it removes docstrings, replaces every string and f-string with one placeholder, and renames the two error classes to one name.
- **Control.** `test_the_normalisation_still_sees_a_changed_check` proves that a removed `isabs` check is still detected.
- **Tables.** Both scripts are driven through the same `API_TARGETS` table (19 cases, 4 accepted, both outcomes asserted) and the `HOST_PINS` table (7 cases).
- **Residual, SEC-T928-04.** Because every string constant is normalised, a change confined to a string literal inside a condition is invisible to the AST test (for example `"https"`, `"@"`, `"?"`, `"#"`, `"CI"`, `"CI_SERVER_HOST"`). Only the tables can catch it. `API_PATH_RE.pattern` is not compared between the scripts: in the lines read, only `OPENSSL_CONFIG_ENV` and `CONTROL_CHARS_RE` are.

### 2.3 SEC-T928-03: FIXED, with a residual
- **Job-line check.** The tautological test is gone. `wiki_sync_line_problems(job)` is the single check: the skip comes first, the exact command comes last, and the script runs exactly once. It runs against the real job and against 9 mutated copies of the parsed job (6 line mutations and 3 structural ones), each of which must report a problem.
- **Proxy-structure test.**
  - It now uses the AST: any tuple whose first element is the constant `"127.0.0.1"` or `"localhost"`.
  - The helper call is required in `setUp`/`setUpClass` (its own or a base class's) or in the serving method itself.
  - A control covers `localhost`, a port held in a variable, and a class without the helper.
  - It also asserts that the seven known serving classes are still found.
- **Live proof.** A recording proxy on 127.0.0.1 receives the request without the helper's `no_proxy` (the control) and receives nothing with it.
- **Residual, SEC-T928-07.** A host passed through a variable (`(HOST, 0)`), or a server started in a module-level function, is still not matched.

### 2.4 Weakening check
No control or test is weakened.
- The plain-http redirect tests in `test_sync_wiki_redirects.py` now drive `build_opener(module._RefuseRedirects)`, because the production opener refuses http. This is acceptable:
  - the class under test is the production class;
  - a control (`test_control_without_the_refusing_handler_the_post_is_followed`) proves the test is not vacuous;
  - the production opener's redirect refusal is proved over TLS for PUT, and for POST through `upsert_page`, with a TLS control (`test_sync_wiki_ca.py:165-189`);
  - its http refusal is proved separately.

## 3. New findings

### SEC-T928-04: The AST equivalence check cannot see string literals inside conditions, and `API_PATH_RE` is not compared
- **Severity:** SECURITY:LOW
- **Category:** OWASP A08 (integrity of a duplicated security control)
- **Location:** `tests/functional/test_sync_wiki_ca.py:469-493` (`_Normalise`, `_normalised_body`) and `:387-389`
- **Description:** `visit_Constant` replaces every `str` constant, so `parts.scheme != "https"` and `parts.scheme != "http"` normalise to the same tree. The same holds for `"@" in parts.netloc`, the `"?"`/`"#"` checks and `environ.get("CI")`. Only the behaviour tables protect these literals, and they cover only the cases listed. `API_PATH_RE` and `CA_FILE_VARIABLE` are module constants that are not compared.
- **Impact:** A future one-character drift in a literal check in one copy could pass the guard. No current drift exists: I read both copies.
- **Remediation:** Normalise only message strings, meaning the argument of a `raise …(…)` call and the `return "<reason>"` values of `_api_url_problem`. Keep every other literal. Also assert `SW.API_PATH_RE.pattern == PR.API_PATH_RE.pattern`.
  ```python
  class _Normalise(ast.NodeTransformer):
      def visit_Raise(self, node):            # messages only
          if isinstance(node.exc, ast.Call):
              node.exc.args = [ast.Constant("S") for _ in node.exc.args]
          return self.generic_visit(node)
      def visit_Return(self, node):           # _api_url_problem's reasons
          if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
              node.value = ast.Constant("S")
          return node
  ```

### SEC-T928-05: The host pin comes from `CI_SERVER_HOST`, which the same people who could override `CI_API_V4_URL` can also override (both scripts)
- **Severity:** SECURITY:LOW
- **Category:** OWASP A05 / A10 (destination of a token taken from configuration)
- **Location:** `.gitlab-ci.yml:268` (`--expected-host "${CI_SERVER_HOST}"`) and the `release` line (`--expected-host "${CI_SERVER_HOST}"`)
- **Description:** The pin stops a lone override of `CI_API_V4_URL`. A Maintainer who adds project CI/CD variables overriding both `CI_API_V4_URL` and `CI_SERVER_HOST` still controls the destination. That person needs no merge request, unlike a change to the job line on protected `develop`. Any https host is then accepted if its certificate chains to the runner's file, which is a public CA chain. GitLab permits overriding predefined variables in general; whether these two can be overridden on this project was not verified.
- **Impact:** The token can be redirected only by an insider with Maintainer rights who could not otherwise read it, for example if it is masked and hidden. That setting was not verified. This is a defence-in-depth gap. The same gap exists in `publish-release.py`, so it was not introduced by T927.
- **Remediation:** Pin the host as a literal in the job lines, for example `--expected-host gitlab.com`. A literal can then change only through a merge request to the protected branch. The pin tests would assert the literal.
  ```yaml
  # Before
  - python3 -I scripts/sync-wiki.py --ca-file "${CI_SERVER_TLS_CA_FILE}" --expected-host "${CI_SERVER_HOST}"
  # After
  - python3 -I scripts/sync-wiki.py --ca-file "${CI_SERVER_TLS_CA_FILE}" --expected-host gitlab.com
  ```

### SEC-T928-06: A `WIKI_TOKEN` holding a CR or LF is printed in a traceback; it is not refused as `publish-release.py` refuses it
- **Severity:** SECURITY:MEDIUM. This is also a breach of Immutable Security Constraint 4 (an environment input used without validation) and of the Logging rule of `security-guidelines.md` ("DO NOT log: … tokens"), in code under review.
- **Category:** OWASP A09 (sensitive data in logs) / A07
- **Location:** `scripts/sync-wiki.py:289-296` (`token` is checked only for presence), `:250` (`headers = {"PRIVATE-TOKEN": token}`) and `:255-263` (`request()` catches only `HTTPError`).
- **Description:** CPython 3.12 `HTTPConnection.putheader` (fetched) encodes the value and then runs `raise ValueError('Invalid header value %r' % (values[i],))` when the value holds `\n` not followed by a space or tab, or a `\r`. The message therefore contains the whole token. urllib's `do_open` converts only `OSError` to `URLError`, so the `ValueError` passes through `request()` and `main()`, and the job prints a traceback ending in `ValueError: Invalid header value b'<token>\n'`. GitLab masking would not catch it: masking matches the raw value, and here it is shown as a repr with `\n` escaped. A masked GitLab variable must be a single line, so this path needs an unmasked `WIKI_TOKEN`, for example one pasted with a trailing newline. Whether `WIKI_TOKEN` is masked was not verified. `publish-release.py` guards exactly this case: `resolve_token`, lines 254-255, raises `the API token contains a control character`. The sync-wiki copy of the pattern lacks that check. The gap predates T927, and I missed it in v1.
- **Impact:** A malformed, unmasked `WIKI_TOKEN` (scope `api`) is written in clear text to the `wiki-sync` job log. The project is public, so the log may be readable beyond the team; pipeline visibility was not verified.
- **Remediation:** Refuse the token before any call, naming the variable only. Add a test that checks four things for a token ending in `\n` and for one containing `\r`: exit code 2, no opener built, no request made, and the value absent from stderr. Add the check to the equivalence tables as well.
  ```python
  # Before
  if not token:
      print("ERROR: WIKI_TOKEN is not set.", file=sys.stderr)
      return 2
  # After (as publish-release.resolve_token, T675)
  if not token:
      print("ERROR: WIKI_TOKEN is not set.", file=sys.stderr)
      return 2
  if CONTROL_CHARS_RE.search(token):
      print("ERROR: WIKI_TOKEN contains a control character.", file=sys.stderr)  # never the value
      return 2
  ```

### SEC-T928-07: The proxy-structure test still misses a host passed through a variable and servers started outside a class
- **Severity:** SECURITY:LOW
- **Category:** OWASP A08 (test integrity)
- **Location:** `tests/functional/test_sync_wiki_ca.py:586-629` (`_binds_loopback`, `test_every_class_that_serves_on_loopback_bypasses_proxies`)
- **Description:** `_binds_loopback` requires the host to be a constant as the first element of a tuple. `(HOST, 0)` with `HOST = "127.0.0.1"` is not matched. Only methods of classes are scanned, so module-level functions are not. Every binding site today uses the literal form (v1 grep; the known-classes assertion), so no gap exists now.
- **Impact:** A future test could send its fake token to a developer's proxy. That concerns test hygiene only.
- **Remediation:** Resolve module-level `Name` constants before matching, scan module-level `FunctionDef`s as well, or forbid binding a server outside a shared helper that calls `bypass_proxies_for_loopback`.

## 4. Verified and not verified

**Verified by reading (this review):**
- The three API-target functions are logic-identical across the two scripts, and `API_PATH_RE` is the same pattern.
- The order of checks in `main()`, and exit 2 on every `WikiSyncError`.
- `_RefuseHttp` replaces `HTTPHandler` in the opener.
- The CI line, and the job's `allow_failure`, absent `tags` and absent `variables` (tested).
- The refusal messages are static.
- The replacement tests and their controls listed in § 2.
- `publish-release.py` has the token control-character refusal and `sync-wiki.py` does not (SEC-T928-06).
- The `putheader` message format, from the CPython 3.12 source.

**Verified by the orchestrator, not re-checked here:**
- the `main()` order and the CI-line diff;
- that every removed assertion has a stricter replacement.

**Claimed by T927, not verified:**
- 22 of 22 mutations caught;
- the gate counts and the targeted test runs;
- the full clean suite (running at the orchestrator).

**Not done:**
- **The GitLab CI lint** (B-T928-02 from v1). Still open unless the orchestrator has since run it.

**Not verified at runtime:**
- whether the `docker` runner provides `CI_SERVER_TLS_CA_FILE`, and whether that file anchors `gitlab.com`;
- whether `WIKI_TOKEN` is masked, hidden or protected;
- whether project variables can override `CI_API_V4_URL` and `CI_SERVER_HOST` on this project;
- the pipeline and job-log visibility of the public project.

## 5. What the runtime proof must show (first `wiki-sync` run on `develop` after the merge)
1. **The job ran.** No `WIKI_TOKEN is not set — skipping wiki sync.` line appears, and the job is on a `default.tags` `docker` runner, not the release-gate runner 59129270.
2. **The script line is as committed,** unexpanded: `$ python3 -I scripts/sync-wiki.py --ca-file "${CI_SERVER_TLS_CA_FILE}" --expected-host "${CI_SERVER_HOST}"`. If SEC-T928-05 is fixed, the line carries the literal host instead.
3. **No refusal line appears.** None of these:
   - `--ca-file or CI_SERVER_TLS_CA_FILE is required`
   - `invalid --ca-file: …`
   - `refusing the API TLS context: … is set`
   - `invalid CI_API_V4_URL: …`
   - `invalid CI_PROJECT_ID: …`
   - `--expected-host is required in CI`
   - `invalid --expected-host: …`
   - `plain http refused`
   - (after the SEC-T928-06 fix) `WIKI_TOKEN contains a control character`
4. **The sync completed.** The log shows `Syncing N wiki page(s) to project <digits> via https://gitlab.com/api/v4` and `Done. N ok, 0 failed.`, the job exits 0, and there is no `CERTIFICATE_VERIFY_FAILED` and no traceback (in particular no `ValueError: Invalid header value`).
5. **Nothing secret in the log:** no token value, no CA file path, no `OPENSSL_CONF` value.

**How to read a failure:**
- `must not be empty` on `--ca-file`: the runner provides no CA file. That is the user's to fix, since a runner change is theirs. It shows only as an `allow_failure` warning, so the orchestrator must record it.
- `host does not match`: `CI_SERVER_HOST` and `CI_API_V4_URL` disagree.
- `CERTIFICATE_VERIFY_FAILED`: the runner's file does not anchor the `gitlab.com` chain.

## Findings summary

| ID | Severity | Status |
|----|----------|--------|
| TD-T923-02 | (LOW, tracked) | Fixed |
| SEC-T922-01 | (from T922) | Fixed |
| SEC-T922-02 | (from T922) | Fixed |
| SEC-T928-01 | SECURITY:MEDIUM + Constraint 4 | Fixed |
| SEC-T928-02 | SECURITY:LOW | Fixed (residual: SEC-T928-04) |
| SEC-T928-03 | SECURITY:LOW | Fixed (residual: SEC-T928-07) |
| SEC-T928-04 | SECURITY:LOW | Open, tracked debt |
| SEC-T928-05 | SECURITY:LOW | Open, tracked debt (both scripts) |
| SEC-T928-06 | SECURITY:MEDIUM + Constraint 4 + Logging rule | Open, blocking |
| SEC-T928-07 | SECURITY:LOW | Open, tracked debt |

## VERDICT: FAIL

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 2 | 1 | 1 |
| LOW | 6 | 2 | 4 |

The LOW row counts SEC-T928-02, -03, -04, -05, -07 and TD-T923-02 (resolved: SEC-T928-02 and -03). TD-T923-02 is counted under § 2 and is not repeated here.

### Justification
- **What is fixed.** SEC-T928-01 is fixed, and properly: the logic is identical to `publish-release.py`, the host pin is mandatory in CI, plain http is refused twice, and refusals never echo a value. SEC-T928-02 and SEC-T928-03 are fixed as recommended. Nothing is weakened.
- **Why the verdict is still FAIL.** SEC-T928-06: `WIKI_TOKEN` is used without the control-character check that `publish-release.py` applies, and a CR or LF in it makes the standard library print the whole token in the job's traceback. That is an unvalidated environment input (Immutable Constraint 4), and a gap in the required "do not log tokens" control, in the code under review. § Security Gate Protocol item 2 makes either one `fail` whatever its grade. The gap predates T927, and v1 should have reported it.
- **What remains.** The fix is a two-line refusal plus one test. The four LOWs (SEC-T928-04, -05, -07, and TD-T923-02's tracking) do not block.

### Conditions (if CONDITIONAL_PASS)
- Not applicable. For the next review, these LOWs are tracked as debt for register v38, batch X, owner devops-engineer:
  - SEC-T928-04;
  - SEC-T928-05 (also covers the `release` line);
  - SEC-T928-07.

  They may be fixed together with SEC-T928-06.

### Blockers (if FAIL)
- **B-T928-03:** SEC-T928-06, a token with a control character is not refused and leaks through a `ValueError` traceback.
  - severity: SECURITY:MEDIUM (Constraint 4 and Logging-rule breach, blocking)
  - affected_assets: `scripts/sync-wiki.py` (`main`, `request`), `tests/functional/test_sync_wiki_ca.py`
  - owner: devops-engineer
  - retry attempt: 1 (new finding)
  - escalation: orchestrator; release manager if the finding fails two remediation cycles
- **B-T928-02** (carried from v1): the GitLab CI lint on the final commit.
  - type: external
  - severity: minor
  - owner: orchestrator

### OWASP Coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 0 |
| A02: Cryptographic Failures | Yes | 0 open (SEC-T928-01 fixed) |
| A03: Injection | Yes | 0 (project id now digits-only) |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 1 (SEC-T928-05) |
| A06: Vulnerable Components | Yes (stdlib only, no dependency change) | 0 |
| A07: Auth Failures | Yes | shared with A09 (SEC-T928-06) |
| A08: Data Integrity Failures | Yes | 2 (SEC-T928-04, -07) |
| A09: Logging & Monitoring | Yes | 1 (SEC-T928-06) |
| A10: SSRF | Yes | shared with A05 (SEC-T928-05) |

## Gate Verdict

**Gate:** security
**Verdict:** FAIL
**Scope:** T927 fix commit `46132c93` (base `f024b1bb`), plan-210
**Resolved:** TD-T923-02, SEC-T922-01, SEC-T922-02, SEC-T928-01, SEC-T928-02, SEC-T928-03
**Blocking:** SEC-T928-06 (MEDIUM; Immutable Constraint 4 and the Logging rule); CI lint on the final commit
**Non-blocking, tracked LOW:** SEC-T928-04, SEC-T928-05, SEC-T928-07
**Next:** devops-engineer adds the `WIKI_TOKEN` control-character refusal and its test, then security re-review v3. Run the CI lint, and after merge read the first `wiki-sync` run against § 5.

## Orchestrator addendum (2026-12-05)

- **Reproduced:** with Python 3 and a fake header value `FAKE-tok-123\n` sent through urllib to a local server, the error is `ValueError Invalid header value b'FAKE-tok-123\n'`, so the value is in the message, as the review says.
- **Routing:** T927 continues with SEC-T928-06 (blocking) and the two cheap test-guard residuals in the same module, SEC-T928-04 and SEC-T928-07. SEC-T928-05 (literal host pin, both scripts) stays tracked LOW for register v38: it changes the `release` line too and the portability of the pin, so it is a separate decision. Then T928 v3.
