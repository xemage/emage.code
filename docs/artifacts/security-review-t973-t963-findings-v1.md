# Artifact: security-review-t973-t963-findings-v1.md

> Immutable once produced; revisions bump `<N>`.

## Metadata

- **Author**: security-engineer (T973). **Date**: 2026-12-09. **Owner**: security-engineer.
- **Task**: T973 (`docs/tasks/task-T973.md`), plan `docs/plans/plan-232-next-release.md` Addendum 4, release v12.1.0 (MINOR; the user's words of 2026-12-09: "release preparation go", "Approve (Recommended)", "v12.1.0, MINOR (Recommended)").
- **Based on**:
  - `docs/artifacts/mcp-pin-audit-next-v2.md` (T963, `c31d8888`; § 3.1, § 7, § 7.1, § 7.2, § 10).
  - `.gitlab-ci.yml`, `implementation/knowledge/mcp/servers.yaml`, `implementation/PREREQUISITES.md`, `implementation/scripts/*.mjs`, `ci/js/measure-functions.mjs`, and the agent files (`**/agents/**`), all at develop `3fbe4c0b`.
- **Primary sources, read 2026-12-09**:
  - https://nodejs.org/en/blog/vulnerability/december-2026-security-releases
  - https://github.com/advisories/GHSA-5xhm-p3jx-2fmc
  - https://openssl-library.org/news/vulnerabilities/ (first 100,000 characters, which cover every entry of November and December 2026)
- **Mode**: read-only. No code, configuration, pin or image was changed. No secret, token file, `.env*` or user settings file was read. `tests/golden/held-out/` was not opened.

## Summary

- **Risk level**: LOW
- **Findings**: 0 CRITICAL, 0 HIGH, 0 MEDIUM, 3 LOW (SEC-T973-01 to -03)
- **Status**: CONDITIONAL_PASS. Nothing blocks opening the release branch (plan-232 Addendum 4: "otherwise the three are tracked LOW for the next register and the release proceeds").

Grading rule used: the `SECURITY:*` grade depends on whether the vulnerable code path can be exploited in the way this repository and its install targets actually use the component. The vendor's rating is recorded but does not set the grade. Where a precondition depends on how the user configures their own environment, the grade covers the shipped configuration, and the opt-in case is named.

## Findings

### SEC-T973-01 (T963 F-1): `@zereight/mcp-gitlab@2.2.5` is in the range of GHSA-5xhm-p3jx-2fmc

- **Severity**: SECURITY:LOW
- **Category**: OWASP A01 (Broken Access Control; CWE-862). A06 also applies, because this is a component advisory.
- **Location**:
  - `implementation/knowledge/mcp/servers.yaml` line 75 (`args: ["-y", "@zereight/mcp-gitlab@2.2.5"]`).
  - `.mcp.json` line 19 (generated copy).
  - `implementation/PREREQUISITES.md` lines 199–200.
- **Description**: The advisory (CVE-2026-137187, GitHub "Moderate", CVSS 3.1 5.4, `AV:N/AC:L/PR:L/UI:N/S:U/C:L/I:L/A:N`; affects `>= 2.2.5, <= 2.3.6`, fixed in 2.3.7) covers the tool `gitlab_api_request` (`tools/gitlab-api-request.ts`). There, `assertProjectAllowlist` returns early when no project id can be parsed from the API path. The redirect re-check `assertRedirectedApiPathAllowed` has the same early return. So for group, user and instance paths, the operator's `allowedProjectIds` / `GITLAB_ALLOWED_PROJECT_IDS` is not enforced. The advisory's precondition is that the operator has configured that allowlist.
- **Reasoning against this repository's use**:
  1. The tool is not registered in the shipped configuration. `PREREQUISITES.md` line 200 says `gitlab_api_request` "exists only when `api` is listed" in `GITLAB_TOOLSETS`, and that `discover_tools`, `all` and `GITLAB_TOOLS` do not enable it. The generated entry sets no `GITLAB_TOOLSETS` (T963 § 3.1).
  2. No agent holds the tool. A search for `api_request` over every `**/agents/**` file finds nothing (exit 1). `servers.yaml` line 53 mentions the tool only to explain why the Opencode `gitlab_*: deny` wildcard covers it. On Opencode the seven GitLab holders get `gitlab_*: deny` before their named allows, so the tool stays denied to every generated agent.
  3. The control that gets bypassed is not set in the shipped entry. The entry sets no `GITLAB_ALLOWED_PROJECT_IDS` (T963 § 3.1), so out of the box there is no allowlist to bypass.
  4. Users are already told not to rely on this control. `PREREQUISITES.md` line 199 says the allowlist "is checked only for `/projects/:id` paths", that `/search`, `/users`, `/groups/:id` and `/runners` "are not constrained", and that it "does not replace a token that cannot reach other projects (a project access token)". The real boundary is the token's own scope, and the advisory does not widen it: the bypass only reaches what the configured token can already reach.
  5. Exposure needs two opt-ins together: the user enables `GITLAB_TOOLSETS=api` and also relies on `GITLAB_ALLOWED_PROJECT_IDS` as a boundary, against the documented advice. Even then the impact is limited to the token's own reach (C:L/I:L).
- **Impact**: In the shipped configuration, none. With both opt-ins, an agent or session that holds `gitlab_api_request` could call group, user or instance endpoints outside the operator's project allowlist, within the token's scope.
- **Remediation**: Bump the pin to `>= 2.3.7` in a later plan, together with the named-tool review of all seven GitLab roles. The bump changes the tool surface, so it is not a release-prep edit. Until then, `PREREQUISITES.md` line 199 can drop "(unverified)" for `gitlab_api_request` and cite GHSA-5xhm-p3jx-2fmc.
  ```
  # Before
  args: ["-y", "@zereight/mcp-gitlab@2.2.5"]
  # After (later plan; APPROVED_NPX_PINS in tests/functional/test_mcp_package_pins.py edited together; checklist § 1 to § 4)
  args: ["-y", "@zereight/mcp-gitlab@<reviewed version >= 2.3.7>"]
  ```
- **Route**: tracked LOW (next register). Not a release blocker. The doc sentence may go into T967 if it is cheap, but the gate does not require it.
- **Gate note**: `audit --audit-level low` exits 1 on this advisory. The release gate runs `--audit-level high` and stays at exit 0 (T963 C3, C4).

### SEC-T973-02 (T963 F-2): Node 24.22.3 in the CI default image and in `unit-tests`; Node 24.24.0 fixes four CVEs that Node rates high

- **Severity**: SECURITY:LOW
- **Category**: OWASP A06 (Vulnerable and Outdated Components)
- **Location**:
  - `.gitlab-ci.yml` line 52: `default: image: node:24-alpine@sha256:116b800c…`, which carries Node 24.22.3.
  - Lines 165–167: `verify-knowledge-drift` runs `node implementation/scripts/verify.mjs`.
  - Lines 215–237: `ca-chain-check-node` runs only shell and the `openssl` CLI.
  - Lines 260–266: `sync-no-diff` runs `node implementation/scripts/sync.mjs`.
  - Lines 122 and 129: `unit-tests` installs `nodejs~=24`, which resolves to 24.22.3-r0 on Alpine 3.24 (T963 C13).
  - Lines 135–136: `unit-tests` runs `npm ci --ignore-scripts --prefix ci/js`.
  - Line 153: `unit-tests` runs `python3 tests/run.py`, whose tests run `node … sync.mjs`, `verify.mjs`, `ci/js/measure-functions.mjs` and a blocked-origins matcher script, all on repository data.
- **What Node runs in CI**:
  - A search over `implementation/scripts/*.{mjs,js,cjs}` for `node:http`, `https`, `http2`, `tls`, `net`, `crypto`, `createPublicKey`, `respondWithFD` and `tls.connect` finds only `import { spawnSync } from 'node:child_process'` (`verify.mjs` line 5).
  - `ci/js/measure-functions.mjs` imports only `node:fs` (line 19) and `acorn` (line 20).
  - No job uses Node to start a server, open a TLS connection, or parse key material.
  - The one Node network call is the npm CLI fetching the integrity-locked `acorn` tarball from `registry.npmjs.org`. It connects by host name and does not use the npm client-certificate options.
- **Each Node-high CVE against the CI jobs** (preconditions from the Node advisory):

| CVE | Precondition (Node advisory) | Present in CI? | Assessment |
|-----|------------------------------|----------------|------------|
| CVE-2026-143941 (HTTP/2 use-after-free on a reset `respondWithFD()` stream; remote crash) | A Node HTTP/2 server that uses `stream.respondWithFD()`, and a remote client that sends `RST_STREAM` | No. No job runs `http2.createServer`/`createSecureServer`; no script imports `node:http2` | Not reachable |
| CVE-2026-143942 (TLS renegotiation switches the client certificate and leaves `authorized: true`) | A Node TLS server with `requestCert`, a `ca`, `rejectUnauthorized: false`, and an identity decision based on `socket.authorized`; a client with a trusted-CA certificate | No. No Node TLS server anywhere in CI | Not reachable |
| CVE-2026-143943 (bracketed IPv6 literal skips IP SAN matching) | A Node TLS client connecting to a bracketed IPv6 host (`[::1]`) through `https.request()`/`tls.connect()`, plus a man-in-the-middle with a certificate whose DNS SAN is `[::1]`, usually from a private CA | No. The only Node TLS client is npm, which uses `registry.npmjs.org` by name. The repository scripts open no TLS connection. Git fetches use git/libcurl, not Node | Not reachable |
| CVE-2026-143948 (PEM public key with Proc-Type/DEK-Info headers makes OpenSSL block on a pass-phrase read) | Untrusted PEM passed to `crypto.createPublicKey()`, `crypto.verify()`, `publicEncrypt`/`publicDecrypt` or `crypto.encapsulate()`; idle stdin or a TTY | No. No script imports `node:crypto` or calls those APIs. The CA-chain checks parse PEM with the `openssl` CLI (`scripts/check-ca-chains.sh`), not Node, and their fixtures are checksum-verified first (lines 203, 224) | Not reachable; even if it were, the effect is a hang that the job timeout would end (availability only) |

- **The 11 medium and 1 low CVEs**: every medium needs a Node HTTP/2 or TLS server, server SNI/PSK/CRL/session-cache configuration, `checkServerIdentity` with an explicit agent, a `rejectUnauthorized: false` first connection, `net.Server` Worker transfer, or an unparsable proxy URL with credentials. CVE-2026-143946 affects 26.x only. None of these patterns appears in the CI jobs. CVE-2026-144275 (proxy credentials printed in an error) would need a runner-side proxy URL with embedded credentials and a malformed scheme. That is runner configuration, not this repository, and the npm call does not set `NODE_USE_ENV_PROXY`.
- **Blast radius considered**: `unit-tests` binds the host Docker socket (lines 124–127), so code execution in that job would be severe. None of the four high CVEs gives code execution on a path this job runs. 143941, the only memory-safety bug, is in a server role no job takes. So the socket binding does not raise the grade.
- **Install targets (SEC-T784-01 territory)**: the harness ships no Node runtime. Users run the `npx` MCP servers on their own Node, and `PREREQUISITES.md` line 4 sets the floor to "Node.js 22 (22.23.5 or later), 24 (24.22.3 or later) or 26 (26.13.1 or later)". Since the December release fixes the high CVEs on 22.x, 24.x and 26.x, all three floors are now below the fixed versions. This changes the documentation, not the grade:
  - The shipped servers are stdio servers. None runs an HTTP/2 or TLS server for a remote peer, which rules out 143941 and 143942.
  - They are outbound TLS clients. 143943 needs a bracketed IPv6 literal as host plus a man-in-the-middle certificate from a CA the user trusts with a DNS SAN `[::1]`. Public CAs do not issue those. The only user-set host is the `gitlab` server's GitLab URL, and an IPv6-literal self-hosted GitLab behind a private CA is an edge case the user configures and controls.
  - 143948 needs a server that parses attacker-supplied PEM. I did not read the third-party server sources, so this is unverified, but it is not part of what these servers are for.
  - On the user side the grade is LOW as well. The fix is to raise the stated floors to the December releases (24.24.0 for 24.x, and the matching 22.x and 26.x versions listed on the Node advisory page). It belongs with SEC-T784-01, not as a new blocker.
- **Impact**: none on the CI paths. On user machines, defence in depth only (outdated runtime floor in the docs).
- **Remediation**:
  1. Bump the default image to the current `node:24-alpine` index (T963 § 7.1 option 1: Node 24.24.0, Alpine 3.25.0) with the pin-bump checklist § 3 and the `ca-chain-check-node` job. Tag jobs use the python image, so no `allowed_images` change is needed.
  2. For `unit-tests`: wait until Alpine 3.24 main ships `nodejs` 24.24.x (the SEC-T786-01 pattern), or move the python image to Alpine 3.25 later. The second option needs the user's `allowed_images` step, because it changes the tag jobs' digest.
  3. Update the `PREREQUISITES.md` line 4 floors to the December 2026 releases (under SEC-T784-01).
  ```
  # Before (.gitlab-ci.yml line 52)
  image: node:24-alpine@sha256:116b800c3754b440ee0aa3ed2f20f5bf3d99a554bfd9adeea09ea8017f6e85f5
  # After (next image-bump plan; digest re-read and checked per checklist § 3)
  image: node:24-alpine@sha256:<reviewed index carrying Node >= 24.24.0>
  ```
- **Route**: tracked LOW (next register). Not a release blocker. Do it in the first image-bump plan after v12.1.0, and no later than the `ci_images_reviewed_on` deadline (fails from 2027-03-20; T963 § 7). The `PREREQUISITES.md` floor update may go into T967 if cheap, but the gate does not require it.

### SEC-T973-03 (T963 F-3): OpenSSL 3.5.9 (`libssl3`/`libcrypto3` 3.5.9-r0) in both pinned images

- **Severity**: SECURITY:LOW
- **Category**: OWASP A06 (Vulnerable and Outdated Components)
- **Location**:
  - `.gitlab-ci.yml` line 52 (node image).
  - Lines 81, 122, 174, 194, 244, 282, 308, 344, 396 (python image).
- **Description**: OpenSSL 3.5.10 fixes 13 CVEs that affect 3.5.x. OpenSSL rates all of them Low:
  - QUIC: CVE-2026-84785, -107494, -124709, -88822, -95691
  - AES-SIV and AES-GCM-SIV: CVE-2026-120666, -88823, -95692
  - CMS/PKCS#7 CRL CPU use: CVE-2026-121482
  - Non-SMTP DANE NULL dereference: CVE-2026-84786
  - `PEM_X509_INFO_read_bio_ex` use-after-free when an append fails: CVE-2026-107493
  - Suite B TLS 1.3 key-share out-of-bounds read: CVE-2026-35190
  - `CMS_encrypt` with EC order 1 (only in `enable-ec_explicit_curves` builds): CVE-2026-107496

  The three Moderate entries of 2026-12-01 (CVE-2026-120665, -120667, -123780) affect 4.0.x and 4.1.x only.
- **Reasoning against this repository's use**:
  1. The jobs use OpenSSL as TLS clients of fixed hosts (git/libcurl, Python `ssl`) and through the `openssl` CLI for chain verification against checksum-verified fixtures.
  2. No job uses QUIC, DANE, Suite B mode, AES-SIV or AES-GCM-SIV, or CMS encryption or CMS verification with CRL checking.
  3. The `PEM_X509_INFO_read_bio_ex` bug needs an allocation failure during an append while loading a PEM bundle. The bundles here are the image's own CA store and the vendored fixtures, which are not attacker-controlled.
  4. The jobs that run `apk add 'openssl~=3.5'` pull Alpine 3.24's `openssl` 3.5.10-r0 and its matching libraries: `unit-tests` line 131, `ca-chain-check-python` line 200, `ca-chain-check-node` line 221, and the tag job `main-develop-drift-gate` line 360 (rule at line 391). T963 § 7.2 says the tag jobs add no `openssl`; that is not true for `main-develop-drift-gate`. Only `release-docs-gate`, `release`, `wiki-sync` and the remaining python jobs stay on 3.5.9.
- **Impact**: none reachable on the CI paths.
- **Remediation**: picked up by the next digest bump of either image (both current tags carry 3.5.10, T963 § 7). No separate change is needed.
- **Route**: tracked LOW (next register). Not a release blocker.

## Recommendations

1. Open the release branch. None of F-1 to F-3 blocks v12.1.0 (ADR-011 does not apply: no HIGH or CRITICAL).
2. Next register: add SEC-T973-01, -02 and -03 as tracked LOW with the owners and windows below. Correct the record: CVSS 5.4, not 5.3 (T963 § 1); `main-develop-drift-gate` installs `openssl~=3.5` (T963 § 7.2).
3. Optional for T967, cheap and not required by the gate: (a) in `PREREQUISITES.md` line 199, drop "(unverified)" for `gitlab_api_request` and cite GHSA-5xhm-p3jx-2fmc; (b) raise the Node floors in `PREREQUISITES.md` line 4 to the December 2026 security releases.
4. After v12.1.0: one image-bump plan for both images (Alpine 3.25), with the `apk` pin check of T963 § 10 item 3, the CA jobs, and the user's `allowed_images` step for the python image. Separately, a `@zereight/mcp-gitlab` bump to `>= 2.3.7` with the named-tool review.

## Compliance Checklist

- [x] OWASP Top 10 reviewed (scoped to the three findings)
- [x] Authentication secure (no change; SEC-T660-01 and SEC-T665-01 are covered by T964 and Addendum 3)
- [x] Authorization enforced (SEC-T973-01 assessed)
- [x] Input validation complete (no Node/OpenSSL path takes untrusted input in CI)
- [x] Secrets management verified (no secret read or required)
- [x] Dependencies audited (T963 commands; Node, OpenSSL and GHSA primary sources read)
- [ ] Security headers configured (not applicable: no web server in scope)
- [x] Logging appropriate (not affected)

## VERDICT: CONDITIONAL_PASS

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 3 | 0 | 3 |

### Justification
- **F-2**: none of the four CVEs that Node rates high has its precondition in any CI job. No HTTP/2 server, no Node TLS server, no Node TLS client to an IPv6 literal, and no Node crypto PEM parsing (`verify.mjs` line 5 and `measure-functions.mjs` lines 19–20 are the only module imports). The user-side runtime is the user's own Node: the documented floors are stale, which is a LOW documentation fix under SEC-T784-01.
- **F-1**: the bypassed tool is unregistered in the shipped entry, held by no agent, and the bypassed allowlist is unset and documented as not a boundary (`PREREQUISITES.md` lines 199–200).
- **F-3**: all 13 OpenSSL CVEs are vendor-Low and sit in features the jobs do not use.
- No Immutable Security Constraint is breached, and no control that `security-guidelines.md` requires is removed or weakened. This review changes nothing.
- The verdict is CONDITIONAL_PASS rather than PASS because the three LOWs are not yet in the register (§ Security Gate Protocol item 3).

### Conditions (CONDITIONAL_PASS)
- SEC-T973-01: owner=@devops-engineer. Remediation: pin bump of `@zereight/mcp-gitlab` to `>= 2.3.7` with the named-tool review of the seven GitLab roles, plus the PREREQUISITES citation. Deadline: the next sprint after v12.1.0 (first post-release plan); recorded in the next register.
- SEC-T973-02: owner=@devops-engineer. Remediation: `node:24-alpine` digest bump to Node >= 24.24.0; `unit-tests` `nodejs` to 24.24.x (Alpine 3.24 update or Alpine 3.25 move); PREREQUISITES Node floors raised (with SEC-T784-01). Deadline: the next sprint after v12.1.0, and no later than 2027-03-19 (the `ci_images_reviewed_on` deadline); recorded in the next register.
- SEC-T973-03: owner=@devops-engineer. Remediation: the same image digest bumps (OpenSSL 3.5.10). Deadline: same as SEC-T973-02; recorded in the next register.

### Blockers (if FAIL)
- None. T963's critical blocker candidate (F-2) is resolved by the LOW grade.

### OWASP Coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 1 (SEC-T973-01) |
| A02: Cryptographic Failures | Yes (TLS/PEM CVEs in F-2 and F-3) | 0 |
| A03: Injection | No (out of scope) | 0 |
| A04: Insecure Design | No (out of scope) | 0 |
| A05: Security Misconfiguration | Yes (shipped `gitlab` entry) | 0 |
| A06: Vulnerable Components | Yes | 2 (SEC-T973-02, -03); SEC-T973-01 also |
| A07: Auth Failures | Yes (CVE-2026-143942 mTLS) | 0 |
| A08: Data Integrity Failures | Yes (npm integrity lock, fixture checksums) | 0 |
| A09: Logging & Monitoring | No (out of scope) | 0 |
| A10: SSRF | No (out of scope) | 0 |

## Orchestrator's addendum (2026-12-09)

Checked by the orchestrator with a shell at develop `3fbe4c0b`: the only module imports in `implementation/scripts/*.mjs|*.js` and `ci/js/*.mjs` are `node:fs`, `node:path`, `node:url`, `node:child_process` and `acorn`; `.gitlab-ci.yml` line 360 installs `openssl~=3.5` in `main-develop-drift-gate`, whose rule (line 391) runs on `v*` tags. Both agree with this review. The three LOWs go to the next register with the owners and windows above (CONDITIONAL_PASS condition); the optional PREREQUISITES edits (Recommendations 3) are not taken into this release, so that T967 stays a document-only task.
