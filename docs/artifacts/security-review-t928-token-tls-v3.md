# Security Review T928: T927 (TLS trust of the token-bearing Python calls), v3

**Based on:**
- `docs/artifacts/security-review-t928-token-tls-v2.md` (v2, FAIL on SEC-T928-06)
- Change under review: commit `43fbb3ff` on `agent/devops-engineer/T927`. Its parent is `3cc8c94a` (v2 and plan-210 Addendum 2). Earlier fix commits: `46132c93`, `f024b1bb`.
- `docs/plans/plan-210-batch-x-token-tls-follow-ups.md` (with Addenda 1 and 2)
- `docs/artifacts/security-review-t922-api-ca-pin-v1.md`
- The orchestrator's v3 message of 2026-12-05

**Reviewer:** security-engineer (read-only) · **Task:** T928 (second re-review) · **Date:** 2026-12-05

## 1. Scope and what was read

**Scope.** The changes in `43fbb3ff`, which touch `scripts/sync-wiki.py` and `tests/functional/test_sync_wiki_ca.py`, and every token path in `sync-wiki.py`. `.gitlab-ci.yml` is unchanged since `46132c93`, which v2 reviewed.

**Read in the worktree at `43fbb3ff`:**
- `scripts/sync-wiki.py`, lines 128-337. That covers `validate_api_target`, `resolve_expected_host`, `resolve_ca_file`, `configure_opener`, the new `refuse_unsafe_token`, `request`, `upsert_page` and `main`. Lines 1-127 were read in v1 and v2.
- `tests/functional/test_sync_wiki_ca.py`:
  - lines 42-61 (`TOKEN_MARK`, `BAD_TOKENS`);
  - lines 246-365 (the `main()` refusal tests, the token tests and the `http.client` control);
  - lines 430-580 (the equivalence tests, `_Normalise`, `_normalised_body`);
  - lines 660-758 (the proxy-structure test, its control, `_serving_sites`, `_module_str_constants`, `_binds_loopback`).
- `publish-release.py` `resolve_token`, lines 231-256, was read in v2.

**Not read:** `test_sync_wiki_ca.py` lines 62-245, 366-429 and 581-659, except as v2 had already read them.

**Not run:** nothing was executed (no shell). Nothing under `tests/golden/held-out/` was opened. No secret, token file or settings file was read.

**Token paths in `sync-wiki.py`, all read.** The token enters at `main()` line 297. It is presence-checked (302-304), then passed to `refuse_unsafe_token` (306), then to `upsert_page` (328), then to `request` (279/284). There it is used only as the `PRIVATE-TOKEN` header (258). No `print` or exception message in the script carries it.

## 2. Status

| ID | Severity | Status in v3 |
|----|----------|--------------|
| TD-T923-02 | (LOW, tracked) | **Fixed**. The runtime proof is still open (§ 5). |
| SEC-T922-01 | (from T922) | **Fixed** (unchanged since v1) |
| SEC-T922-02 | (from T922) | **Fixed** (unchanged since v2) |
| SEC-T928-01 | MEDIUM | **Fixed** (v2; unchanged) |
| SEC-T928-02 | LOW | **Fixed** (v2) |
| SEC-T928-03 | LOW | **Fixed** (v2) |
| SEC-T928-04 | LOW | **Fixed**, see 2.2 |
| SEC-T928-05 | LOW | **Open, tracked debt.** Not part of this change. Owner devops-engineer, register v38 batch X; it covers both job lines. |
| SEC-T928-06 | MEDIUM | **Fixed**, see 2.1 |
| SEC-T928-07 | LOW | **Fixed**, see 2.3 |

### 2.1 SEC-T928-06: FIXED

**The check.**
- `refuse_unsafe_token` (`sync-wiki.py:248-253`) raises `WikiSyncError("WIKI_TOKEN contains a control character")` when `CONTROL_CHARS_RE` (`[\x00-\x1f\x7f]`) matches.
- The message is static: it names the variable, never the value.
- The rule is the same as `publish-release.resolve_token`, lines 254-255.
- It refuses every value that `http.client.putheader` would reject with the value in its message: an LF not followed by a space or tab, and any CR. It also refuses the obs-fold forms that `putheader` accepts (`\n ` or `\n\t`), which would otherwise be sent as a folded header.

**The order in `main()`** (lines 305-311). Inside the `try`, `refuse_unsafe_token` runs first, then `validate_api_target`, then `configure_opener`. Every `WikiSyncError` prints `ERROR: <static message>` and returns 2, before any opener is built or any request is made.

**Tests (read):**
- `test_main_refuses_a_token_with_a_control_character_first_and_never_prints_it`:
  - drives LF, CR, ESC, DEL and TAB through `main()`;
  - each case also carries an http API URL and a relative CA file;
  - it asserts exit 2, no opener built and no request made;
  - it asserts the token message is present and `CI_API_V4_URL` absent, which proves the order;
  - it asserts `TOKEN_MARK` is absent from stderr and stdout.
- NUL is skipped there, correctly: `os.environ` refuses NUL. The table test covers NUL.
- `test_control_without_the_check_http_client_raises_with_the_whole_token` proves the hazard is real: `ValueError` with the value, raised before any connection.
- `test_the_same_tokens_are_refused` drives two sets through `SW.refuse_unsafe_token` and `PR.resolve_token`:
  - 6 bad values, which both scripts refuse, and no message contains the value;
  - 4 good values (plain, space, NEL `\x85`, Latin-1 `é`), which both accept.
- The same test pins that the function body uses `CONTROL_CHARS_RE` exactly once. `test_the_shared_constants_are_equal` asserts that both scripts have the same pattern.

### 2.2 SEC-T928-04: FIXED
- `_Normalise` (lines 533-554) replaces only message text:
  - the string or f-string arguments of `raise E(...)`;
  - string `return` values.
- It renames the two error classes. Every other literal stays in the comparison.
- The control `test_the_normalisation_still_sees_a_changed_literal` proves that `"https"`→`"http"`, `"@"`→`"!"` and `"CI"`→`"CI_X"` are each detected. It first asserts that each original literal occurs exactly once.
- The earlier control (a dropped `isabs` check) remains.
- `test_the_shared_constants_are_equal` asserts equal `API_PATH_RE.pattern`, `CONTROL_CHARS_RE.pattern` and `OPENSSL_CONFIG_ENV`.
- **Informational:** the docstring of `_normalised_body` (lines 558-559) still says "every str constant and f-string replaced by "S"". That no longer describes `_Normalise`. It is a stale comment with no security effect; correct it at the next edit.

### 2.3 SEC-T928-07: FIXED
- `_serving_sites` (lines 718-728) resolves module-level `NAME = "text"` bindings (`_module_str_constants`). It scans module-level functions as well as class methods.
- The real test and the control use this same scan.
- The real test requires:
  - for a serving method: the helper in `setUp`/`setUpClass` (own or inherited) or in the method;
  - for a serving module-level function: the helper in its own body.
- The control (lines 687-711) covers:
  - `(HOST, 0)` in a function and in a method;
  - `localhost`;
  - a literal host with a variable port;
  - a non-loopback name that must not match;
  - a helper-less class;
  - the same function without name resolution, which is missed, so the resolution is shown to matter.
- **Accepted residual, no id:** class attributes, instance attributes, imported names and functions nested under module-level `if` blocks are not resolved. This concerns test hygiene only, and no binding site uses those forms today.

### 2.4 Weakening and new issues
- No control or test is weakened. Every v2 assertion that this commit touches has a stricter replacement, and the orchestrator checked the two replaced loopback assertions.
- **The non-Latin-1 residue: no finding.** A token holding a character above U+00FF makes `putheader`'s `encode('latin-1')` raise `UnicodeEncodeError`. Its message is `'latin-1' codec can't encode character '\uXXXX' in position N…` (or `characters in position N-M`).
  - The message shows only the offending character and its index. That character cannot belong to a valid GitLab token. The index reveals at most a token length, and GitLab token lengths are public.
  - The error is raised while the header block is being built, before `endheaders()` connects. Nothing is sent, and the job fails closed.
  - Both scripts behave the same way.
  - **Optional hardening (not required):** refuse `not token.isascii()` in both scripts and both tables. That would also refuse NEL and Latin-1, which no valid token contains.
- Nothing new is introduced in the production code.

## 3. New findings
None. SEC-T928-08 is not used.

## 4. Verified and not verified

**Verified by reading (this review):**
- `refuse_unsafe_token` and its position in `main()`;
- every token path in `sync-wiki.py`, and that no message carries the token;
- that the rule matches `publish-release.resolve_token`;
- the four `BAD_TOKENS`/table/control tests;
- the narrowed `_Normalise`, its literal control, and the shared-constants test;
- `_serving_sites` with name resolution and module-level functions, and its control.

**Verified by the orchestrator, not re-checked here:**
- the `main()` order;
- the replacement of the two loopback assertions;
- the six test modules exiting 0 in the worktree;
- the reproduction of the SEC-T928-06 leak before the fix.

**Claimed by T927, not verified:**
- 17 of 17 mutations caught;
- the full clean suite at `43fbb3ff` (running at the orchestrator).

**Not done:**
- **The GitLab CI lint on the final commit** (B-T928-02 since v1, external). This is a pre-merge verification step for the orchestrator, not a security finding.

**Not verified at runtime:**
- whether the `docker` runner provides `CI_SERVER_TLS_CA_FILE`, and whether that file anchors `gitlab.com`;
- whether `WIKI_TOKEN` is masked, hidden or protected;
- whether project variables can override `CI_API_V4_URL` and `CI_SERVER_HOST` (SEC-T928-05).

## 5. What the runtime proof must show (first `wiki-sync` run on `develop` after the merge)
1. **The job ran on a `default.tags` `docker` runner,** not the release-gate runner 59129270, and the `WIKI_TOKEN is not set — skipping wiki sync.` line is absent.
2. **The script line is as committed,** unexpanded: `$ python3 -I scripts/sync-wiki.py --ca-file "${CI_SERVER_TLS_CA_FILE}" --expected-host "${CI_SERVER_HOST}"`.
3. **No refusal line appears.** None of these:
   - `WIKI_TOKEN contains a control character`
   - `invalid CI_API_V4_URL: …`
   - `invalid CI_PROJECT_ID: …`
   - `--expected-host is required in CI`
   - `invalid --expected-host: …`
   - `--ca-file or CI_SERVER_TLS_CA_FILE is required`
   - `invalid --ca-file: …`
   - `refusing the API TLS context: … is set`
   - `plain http refused`
4. **The sync completed.** The log shows `Syncing N wiki page(s) to project <digits> via https://gitlab.com/api/v4` and `Done. N ok, 0 failed.`, the job exits 0, and there is no traceback: no `CERTIFICATE_VERIFY_FAILED`, `ValueError` or `UnicodeEncodeError`.
5. **Nothing secret in the log:** no token value, no CA file path, no `OPENSSL_CONF` value.

**How to read a failure:**
- `invalid --ca-file: must not be empty`: the runner provides no CA file. That is the user's to fix, since a runner change is theirs. The failure is fail-closed, not a security regression. It shows only as an `allow_failure` warning, so the orchestrator must record it. TD-T923-02 then stays fixed in code but unproven at runtime.
- `host does not match`: `CI_SERVER_HOST` and `CI_API_V4_URL` disagree.
- `CERTIFICATE_VERIFY_FAILED`: the runner's file does not anchor the `gitlab.com` chain.

## VERDICT: PASS

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 2 | 2 | 0 |
| LOW | 6 | 5 | 1 |

The MEDIUM row is SEC-T928-01 and -06. The LOW row is SEC-T928-02, -03, -04, -05, -07 and TD-T923-02; only SEC-T928-05 remains, as tracked debt.

### Justification
- **SEC-T928-06 is fixed.** The token is refused for any control character, first, by name only, before any target check, opener or request. This is the same rule as `publish-release.py`, and the tests prove both the hazard and the order.
- **SEC-T928-04 and -07 are fixed** as recommended, each with a control that shows the check is not vacuous.
- **The three target findings stay fixed:** TD-T923-02, SEC-T922-01 and SEC-T922-02.
- **No gate condition applies.** No CRITICAL, HIGH or MEDIUM finding remains. No Immutable Security Constraint is breached: the environment inputs `CI_API_V4_URL`, `CI_PROJECT_ID`, `CI_SERVER_HOST`, `CI_SERVER_TLS_CA_FILE` and `WIKI_TOKEN` are all validated before use. No required control is omitted or weakened in the code under review.
- **The one remaining LOW, SEC-T928-05,** has an owner and is tracked as technical debt (register v38, batch X). § Security Gate Protocol item 3 therefore gives `pass`.
- **The non-Latin-1 residue is not a finding** (§ 2.4).
- **Before merge,** the orchestrator must still run the GitLab CI lint and the clean suite as its own verification. These are not security conditions.

### Conditions (if CONDITIONAL_PASS)
- Not applicable. Tracked LOW: SEC-T928-05, owner devops-engineer, register v38 batch X; the fix is a literal host pin on the `wiki-sync` and `release` lines.

### Blockers (if FAIL)
- None. B-T928-01 (SEC-T928-01) and B-T928-03 (SEC-T928-06) are closed.

### OWASP Coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 0 |
| A02: Cryptographic Failures | Yes | 0 open |
| A03: Injection | Yes | 0 (header injection now refused) |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 1 tracked LOW (SEC-T928-05) |
| A06: Vulnerable Components | Yes (stdlib only, no dependency change) | 0 |
| A07: Auth Failures | Yes | 0 open |
| A08: Data Integrity Failures | Yes | 0 open |
| A09: Logging & Monitoring | Yes | 0 open (SEC-T928-06 fixed) |
| A10: SSRF | Yes | shared with A05 (SEC-T928-05) |

## Gate Verdict

**Gate:** security
**Verdict:** PASS
**Scope:** T927 commits `f024b1bb`, `46132c93`, `43fbb3ff`; plan-210
**Resolved:** TD-T923-02, SEC-T922-01, SEC-T922-02, SEC-T928-01, -02, -03, -04, -06, -07
**Tracked debt:** SEC-T928-05 (LOW, owner devops-engineer, register v38 batch X)
**Orchestrator's pre-merge verification (not security conditions):** GitLab CI lint and clean suite on the merge commit
**After merge:** read the first `wiki-sync` run on `develop` against § 5
