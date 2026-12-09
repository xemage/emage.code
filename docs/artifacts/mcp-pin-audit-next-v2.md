# Artifact: mcp-pin-audit-next-v2.md

> Immutable once produced; revisions bump `<N>`.

## Metadata

- **Author**: devops-engineer (T963). **Date**: 2026-12-09. **Owner**: devops-engineer.
- **Task**: T963 (`docs/tasks/task-T963.md`), plan `docs/plans/plan-232-next-release.md` (wave 1, item 2), release v12.1.0 (MINOR; the user's words of 2026-12-09: "release preparation go", "Approve (Recommended)", "v12.1.0, MINOR (Recommended)").
- **Based on**: `implementation/knowledge/mcp/servers.yaml`, `scripts/audit-mcp-pins.py`, `scripts/check-ca-chains.sh`, `.gitlab-ci.yml`, `ci/requirements-{ci,gate,release}.txt` and `implementation/runtime/{security,memory}/requirements-mcp-server.lock.txt` at `45e4c968` (develop `3fbe4c0b` plus the plan-232 commit); `docs/wiki/mcp-pin-bump-checklist.md` § 1 to § 4; `docs/artifacts/tracked-debt-register-v45.md` § 5 batch P and § 6.3; `docs/artifacts/security-review-t925-brave-2-2-0-v1.md` (SEC-T702-08, SEC-T925-01); `docs/artifacts/mcp-pin-audit-next-v1.md` (shape and method).
- **Scope**: report only. No pin, `servers.yaml` entry, lock file, CI image, CI file, script, acceptance or test was changed. No `docker` command was run, no MCP server was started, no audited package was executed, nothing extracted from an image was executed, and no GitLab job log was read.

## 1. Summary

- **Release-gate command passes.** `audit --audit-level high --signatures` with no `--accept` exits 0: no npm finding at or above high, 194 packages with verified registry signatures, 41 with verified attestations. No `--accept` entry exists, so no acceptance can be expired or void.
- **Vendor-HIGH item for the orchestrator (section 7.1, F-2).** The pinned CI default image `node:24-alpine@sha256:116b800c…` carries Node 24.22.3. The Node.js December 2026 security release (v24.24.0, 2026-12-07 in `nodejs.org/dist/index.json`) fixes **four CVEs that Node rates high** and that affect 24.x, plus 11 medium and 1 low. The `unit-tests` job's Alpine `nodejs~=24` also still resolves to 24.22.3-r0. The three node-image jobs and the `unit-tests` Node step only run local scripts: no HTTP/2 server, no Node TLS client, no PEM key from untrusted input. **My proposed project grade is `SECURITY:LOW` by applicability.** Plan-232 says "A new HIGH from T963 blocks the release", so the Security Engineer must confirm or overrule that grade before the release proceeds. Section 9 reports it as a critical blocker candidate.
- **New moderate finding below HIGH (section 3.1, F-1).** `@zereight/mcp-gitlab@2.2.5` is in range of `GHSA-5xhm-p3jx-2fmc` / `CVE-2026-137187` (GitHub medium, CVSS 3.1 5.3, published 2026-12-01; affects `>= 2.2.5, <= 2.3.6`, fixed in 2.3.7). The `gitlab_api_request` project allowlist is skipped for paths without a project id. The shipped entry does not register that tool, no agent holds it, and the entry sets no `GITLAB_ALLOWED_PROJECT_IDS`. `PREREQUISITES.md` already documents this limitation as unverified; it is now confirmed. Proposed grade: `SECURITY:LOW` (A01). Because of it, `audit --audit-level low` now exits 1; the high-level release gate is unaffected.
- **Pin age**: every pin is at least 20 days old; `age` exits 0 with no `--allow-young`. The filesystem 2.4.0 exception of checklist § 1 is no longer needed.
- **Provenance**: 7 of 8 pins have it; `toolradar-mcp@2.1.0` still has none (known).
- **Python**: `mcp-server-git`, both runtime locks and all three `ci/requirements-*.txt` report no known vulnerabilities (pip-audit 2.10.1, exit 0 each).
- **Images**: both tags have moved since the pins, to **Alpine 3.25.0** with OpenSSL 3.5.10. node now has Node 24.24.0; python was rebuilt with the same 3.12.16. The pins carry Alpine 3.24.4 with OpenSSL 3.5.9. The 13 OpenSSL CVEs fixed in 3.5.10 are all rated Low by OpenSSL (section 7.2, F-3, proposed `SECURITY:LOW`). Alpine 3.24 main already ships `openssl`/`libssl3` 3.5.10-r0, so CI jobs that `apk add 'openssl~=3.5'` get the fix.
- **CA chains**: `--ca-release`, `--cafile` and (python) `--capath` PASS on the pinned stores and on the current-tag stores. The `cert.pem` is byte-identical in all four (`5961c0a3…`, `ca-certificates` 20261020-r0).
- **Brave #377 (batch P)**: **still open**, 0 comments, last updated 2026-11-19. A fix PR from a non-member, brave/brave-search-mcp-server#382 ("add a request timeout and response size limit to issueRequest", opened 2026-11-24), is open and unmerged. The newest Brave release is still v2.2.0 (the pin). SEC-T702-08 and SEC-T925-01 stay open and unchanged (section 5).

## 2. Commands run

All runs on 2026-12-09 from 21:57 UTC, in the worktree `/home/emage/Code/emage/worktrees/agent-devops-engineer-T963`. Downloads went to the scratch directory `/tmp/claude-1000/t963/`, and the helper script was kept apart from it. npm ran through `audit-mcp-pins.py`, which sets the empty user and global configuration and `https://registry.npmjs.org/`.

| # | Command | Exit | Result |
|---|---------|------|--------|
| C1 | `python3 scripts/audit-mcp-pins.py list` | 0 | 8 npm pins, 1 PyPI pin (`mcp-server-git==2026.10.10`), no docker pin |
| C2 | `python3 scripts/audit-mcp-pins.py provenance` | 0 | "pinned versions without provenance: 1" (`toolradar-mcp@2.1.0`) |
| C3 | `python3 scripts/audit-mcp-pins.py audit --audit-level high --signatures` (no `--accept`) | **0** | "194 packages have verified registry signatures", "41 packages have verified attestations", "result: no finding at or above the audit level" |
| C4 | `python3 scripts/audit-mcp-pins.py audit --audit-level low` | **1** | "moderate @zereight/mcp-gitlab (direct: True): … Project allowlist is silently skipped … [>=2.2.5 <=2.3.6] https://github.com/advisories/GHSA-5xhm-p3jx-2fmc"; "result: FINDINGS" (section 3.1) |
| C5 | `python3 scripts/audit-mcp-pins.py age` (no `--allow-young`) | 0 | "pins younger than 7 days without an exception: 0" (section 4) |
| C6 | GitHub Advisory Database REST API, `ecosystem=npm&affects=<pkg>`, each of the 8 npm pins (anonymous); `GET /advisories/GHSA-5xhm-p3jx-2fmc` | HTTP 200 (each) | section 3 |
| C7 | `POST https://registry.npmjs.org/-/npm/v1/security/advisories/bulk` for the three reference servers (probe versions `0.0.1`, a calendar version, the pin) | HTTP 200 | `server-filesystem`: GHSA-hc55-p739-j48w and GHSA-q66q-fx2p-7w4m (`<=0.6.2`) only; memory, sequential-thinking: none |
| C8 | `GET https://registry.npmjs.org/<pkg>` (full document; `time`, `dist-tags`), each npm pin | HTTP 200 (each) | section 5. A first try with `npm view` under `NPM_CONFIG_USERCONFIG=/dev/null` printed no JSON (exit 1, my invocation error, not a registry result) and was replaced by this read |
| C9 | GitHub REST API: `repos/brave/brave-search-mcp-server/issues/377`, its comments, `pulls?state=all` (15 most recently updated), `pulls/382`, `releases` | HTTP 200 (each) | section 5 |
| C10 | `python3 scripts/audit-mcp-pins.py generate /tmp/claude-1000/t963/gen` | 0 | `requirements-uvx.txt` = `mcp-server-git==2026.10.10` |
| C11 | `uvx --from pip-audit==2.10.1 pip-audit -r <file> --no-deps --disable-pip`, six files; `cmp` of the two runtime locks | 0 (each); `cmp` 0 | "No known vulnerabilities found" (each); the locks are byte-identical (section 6) |
| C12 | Docker Hub registry HTTP API (anonymous pull token): index of each pinned digest and of each tag, amd64 manifest, config blob, layers of the pin and of the tag; every body sha256-checked against its digest (helper script, `python3 -I`) | 0 (each image) | section 7 |
| C13 | `https://nodejs.org/dist/index.json`; `https://endoflife.date/api/python/3.12.json`; Alpine `v3.24/{main,community}/x86_64/APKINDEX.tar.gz` | HTTP 200 (each) | Node v24.24.0 2026-12-07 `security`, OpenSSL 3.5.10; Python 3.12 newest 3.12.16; Alpine 3.24: `nodejs` 24.22.3-r0, `openssl`/`libssl3` 3.5.10-r0 (2026-12-01), `ca-certificates` 20261020-r0, `npm` 11.12.1-r0 |
| C14 | Advisory reads: `https://nodejs.org/en/blog/vulnerability/december-2026-security-releases`, `https://openssl-library.org/news/vulnerabilities/` | read | section 7 |
| C15 | `(cd tests/fixtures/ca-chains && sha256sum -c --quiet SHA256SUMS)` | 0 | fixtures intact |
| C16 | `sh scripts/check-ca-chains.sh` `--ca-release <apk db>`, `--cafile <cert.pem> tests/fixtures/ca-chains`, `--capath <certs dir> tests/fixtures/ca-chains`, on the stores of the pinned and of the current-tag amd64 images | see section 8 | PASS everywhere it applies (node `--capath`: exit 2, no hashed directory, as in v1) |

Not run: the MR pipeline's `ca-chain-check-node` and `ca-chain-check-python` jobs, because only a pipeline runs them and this task pushes nothing. C16 is the local substitute (local OpenSSL 3.0.13; the CI job uses the image's `openssl~=3.5`), as in v1.

## 3. Manual advisory read (checklist § 1 step 4) and per-package advisories

Read on 2026-12-09 from the GitHub Advisory Database (C6) and from the npm bulk endpoint (C7). For each advisory, its range and fix were compared with the pinned version and with the pin's publication date.

| Package (pin) | Advisories | Affects the pin? |
|---------------|-----------|------------------|
| `@modelcontextprotocol/server-memory` (1.0.0) | none (GitHub; npm bulk) | no |
| `@modelcontextprotocol/server-sequential-thinking` (1.0.0) | none (GitHub; npm bulk) | no |
| `@modelcontextprotocol/server-filesystem` (2.4.0) | `GHSA-hc55-p739-j48w` high, `GHSA-q66q-fx2p-7w4m` high (2025-07-01; `<= 0.6.2` and `>= 2025.1.14, < 2025.7.1`, fixed 2025.7.1) | no: 2.4.0 (published 2026-11-18) is outside both ranges and was published 16 months after the fix |
| `@zereight/mcp-gitlab` (2.2.5) | **`GHSA-5xhm-p3jx-2fmc` medium (2026-12-01, `>= 2.2.5, <= 2.3.6`, fixed 2.3.7)**; older: `GHSA-cv3r-c5h8-f4g5`, `GHSA-2h44-8472-frjj` (critical, `< 2.1.27`), `GHSA-vmp7-252j-cwp7` (critical), `GHSA-5648-rgj9-v224` (high) (`< 2.1.30`) | **yes, GHSA-5xhm-p3jx-2fmc** (section 3.1); the older ones were fixed below 2.2.5 |
| `@playwright/mcp` (0.0.83) | `GHSA-6fg3-hvw7-2fwq` high, `< 0.0.40` | no |
| `@brave/brave-search-mcp-server` (2.2.0) | none on the package | no (SEC-T702-08 and SEC-T925-01 are project findings, section 5) |
| `@supabase/mcp-server-supabase` (0.13.0) | none | no |
| `toolradar-mcp` (2.1.0) | none | no |

Transitive advisories are covered by C3 and C4. Below `moderate`, only GHSA-5xhm appears.

### 3.1 F-1: `@zereight/mcp-gitlab` 2.2.5, `gitlab_api_request` allowlist bypass

| Field | Value |
|-------|-------|
| Ids | `GHSA-5xhm-p3jx-2fmc`, `CVE-2026-137187`; https://github.com/advisories/GHSA-5xhm-p3jx-2fmc |
| Severity | GitHub medium, CVSS 3.1 5.4 (`AV:N/AC:L/PR:L/UI:N/S:U/C:L/I:L/A:N`; the npm audit line says "moderate") |
| Defect | `assertProjectAllowlist` returns without any check when no project id can be parsed from the path. So `GITLAB_ALLOWED_PROJECT_IDS` does not confine `gitlab_api_request` for group, user, instance or other non-project paths. The same applies on the redirect re-check |
| Range / fix | `>= 2.2.5, <= 2.3.6`; fixed in **2.3.7** (published 2026-10-23T01:12Z, 47 days old, provenance yes). The newest is 3.1.2 (2026-12-03, 6 days old) |
| Applicability here | Low. In the shipped `gitlab` entry (`servers.yaml` line 75), `gitlab_api_request` is registered only through the opt-in `GITLAB_TOOLSETS=api`. No agent holds that tool, and the entry does not set `GITLAB_ALLOWED_PROJECT_IDS`. `implementation/PREREQUISITES.md` (near line 199) already tells users that the allowlist is "checked only for `/projects/:id` paths" and that `/search`, `/users`, `/groups/:id` and `/runners` are not constrained. The advisory confirms that sentence for the raw tool. It is exposed only to a user who turns on the `api` toolset **and** relies on the allowlist as a boundary |
| Tracked? | No. The id is in no register or artifact (grep of `docs/` and `implementation/`) |
| Proposal | `SECURITY:LOW` (A01), for the Security Engineer to confirm. Fix by a pin bump to `>= 2.3.7` in a later plan; the bump changes the tool surface and the named-tool grants, so it is not a release-prep edit. Until then, the PREREQUISITES sentence can drop "unverified" for `gitlab_api_request` and cite the advisory. **Not a release blocker** (not HIGH) |

## 4. Pins and age

`age` (C5), with UTC publication times; provenance from C2.

| Pin | Published (UTC) | Age (days) | Provenance | Age status |
|-----|-----------------|-----------|------------|------------|
| `@zereight/mcp-gitlab@2.2.5` | 2026-10-13T23:10Z | 56 | yes | ok |
| `@playwright/mcp@0.0.83` | 2026-09-28T23:19Z | 71 | yes | ok |
| `@modelcontextprotocol/server-memory@1.0.0` | 2026-10-11T02:42Z | 59 | yes | ok |
| `@modelcontextprotocol/server-sequential-thinking@1.0.0` | 2026-10-11T02:42Z | 59 | yes | ok |
| `@brave/brave-search-mcp-server@2.2.0` | 2026-11-19T17:17Z | 20 | yes | ok |
| `@modelcontextprotocol/server-filesystem@2.4.0` | 2026-11-18T09:19Z | 21 | yes | ok (the T860 exception of checklist § 1 is no longer needed) |
| `@supabase/mcp-server-supabase@0.13.0` | 2026-09-17T13:41Z | 83 | yes | ok |
| `toolradar-mcp@2.1.0` | 2026-08-21T12:47Z | 110 | **no** | ok |
| `mcp-server-git==2026.10.10` (PyPI, `uvx`) | not covered by `age` | n/a | n/a | n/a |

## 5. Newer upstream releases (not bumped) and Brave #377 (batch P)

Newest on npm on 2026-12-09 (C8):

| Package | Pin | Newest (`latest`) | Published (UTC) | Age (days) | Fixes a known advisory of the pin |
|---------|-----|-------------------|-----------------|-----------|-----------------------------------|
| `@zereight/mcp-gitlab` | 2.2.5 | 3.1.2 | 2026-12-03T13:47Z | 6 | **yes**, GHSA-5xhm-p3jx-2fmc (any `>= 2.3.7`; 2.3.7 itself is 47 days old) |
| `@playwright/mcp` | 0.0.83 | 0.0.86 | 2026-11-18T18:54Z | 21 | no |
| `@modelcontextprotocol/server-memory` | 1.0.0 | 2.2.3 | 2026-12-05T09:12Z | 4 | no |
| `@modelcontextprotocol/server-sequential-thinking` | 1.0.0 | 2.2.1 | 2026-12-05T09:12Z | 4 | no |
| `@brave/brave-search-mcp-server` | 2.2.0 | 2.2.0 | (pinned) | 20 | n/a |
| `@modelcontextprotocol/server-filesystem` | 2.4.0 | 2.4.2 | 2026-12-05T09:12Z | 4 | no |
| `@supabase/mcp-server-supabase` | 0.13.0 | 0.21.0 | 2026-11-26T19:57Z | 13 | no |
| `toolradar-mcp` | 2.1.0 | 2.4.0 (has provenance) | 2026-11-04T16:01Z | 35 | no |

**Brave issue #377, batch P (register v45 § 5; SEC-T702-08 and SEC-T925-01)**, read on 2026-12-09 (C9):

- https://github.com/brave/brave-search-mcp-server/issues/377 ("`issueRequest`: Brave API fetch has no timeout and no response size limit"): **state open**, no `state_reason`, **0 comments**, no labels, last updated 2026-11-19T06:50Z.
- Fix proposal: https://github.com/brave/brave-search-mcp-server/pull/382 ("fix(BraveAPI): add a request timeout and response size limit to issueRequest"). It is **open, not merged**, opened 2026-11-24 by a non-member (`author_association` NONE), +151/−15 in 3 files, `mergeable_state` "unstable". The description adds `AbortSignal.timeout` (30 s) and a capped body read (`readTextCapped`) to `issueRequest`. Read from the PR description only; the diff was not reviewed.
- Related: https://github.com/brave/brave-search-mcp-server/pull/376 ("avoid reading error response body twice on non-JSON errors") is open. The project merged three PRs today (2026-12-09: session eviction #387, OpenSSL pin in their Docker image #385, `cross-spawn` 7.1.2 #384), but no release followed.
- Releases: newest **v2.2.0** (2026-11-19), the pin. No Brave release carries a fix.
- **Status: batch P stays open, unchanged.** SEC-T702-08 (9 GET tools: no timeout, unbounded `json()`) and SEC-T925-01 (the `brave_answers` stream and the error path have no size bound; the tool stays disabled by `--disabled-tools brave_answers`) close only when a Brave release with the fix is published and pinned. Re-check at the next Brave release.

## 6. Python pins

| Scope | File | Exit | Result |
|-------|------|------|--------|
| `mcp-server-git` (`uvx`) | `requirements-uvx.txt` from C10 (one line) | 0 | No known vulnerabilities found |
| security-audit, poc-security-audit, context-retriever | `implementation/runtime/security/requirements-mcp-server.lock.txt` | 0 | No known vulnerabilities found |
| memory runtime | `implementation/runtime/memory/requirements-mcp-server.lock.txt` (byte-identical to the security lock, `cmp` exit 0) | 0 | No known vulnerabilities found |
| `unit-tests` job | `ci/requirements-ci.txt` | 0 | No known vulnerabilities found (the v1 `opentelemetry-api` finding stays fixed, T880) |
| `validation-super-gate` job | `ci/requirements-gate.txt` | 0 | No known vulnerabilities found |
| `release-docs-gate` job | `ci/requirements-release.txt` | 0 | No known vulnerabilities found |

pip-audit printed only its usual `--no-deps` hash-advice warnings.

## 7. CI images

Read on 2026-12-09 through the Docker Hub registry API with an anonymous pull token (C12). Every body was hashed against its digest. No Docker.

| Pin | Pinned index | Tag's index today | linux/amd64 manifest: pin / tag | Pin contents (amd64) | Tag contents (amd64) | Stale for amd64? |
|-----|--------------|-------------------|----------------------------------|----------------------|----------------------|------------------|
| `node:24-alpine` | `sha256:116b800c3754…` | `sha256:0b019592717d…` (**moved**) | `sha256:d8d97e479cdc…` / `sha256:f20c17929258…` | created 2026-11-11T20:16Z, `NODE_VERSION=24.22.3`, Alpine 3.24.4, libssl3 3.5.9-r0 | created **2026-12-09T17:24Z** (0 days), `NODE_VERSION=24.24.0`, Alpine 3.25.0, libssl3 3.5.10-r0 | **yes** (F-2, F-3) |
| `python:3.12-alpine` | `sha256:e064671ca452…` | `sha256:f78d4aeebc79…` (**moved**) | `sha256:a61cbd76a882…` / `sha256:fbf2c61c22a9…` | created 2026-11-05T19:31Z, `PYTHON_VERSION=3.12.16`, Alpine 3.24.4, libssl3 3.5.9-r0 | created 2026-12-08T01:28Z (1 day), `PYTHON_VERSION=3.12.16`, Alpine 3.25.0, libssl3 3.5.10-r0, sqlite-libs 3.54.1, zlib 1.4 | base only (F-3); CPython unchanged and still the newest 3.12 |

Package versions are from each image's extracted `lib/apk/db/installed` (section 8 method).

`ci_images_reviewed_on: 2026-11-19` (`.gitlab-ci.yml` line 25): `test_ci_hash_pins` passes through 2027-03-19 and fails from 2027-03-20 (register v45 § 6.3, unchanged).

### 7.1 F-2: Node 24.22.3 in the CI default image and in `unit-tests` (vendor HIGH)

| Field | Value |
|-------|-------|
| Source | https://nodejs.org/en/blog/vulnerability/december-2026-security-releases (page "Last Updated Dec 09, 2026"; it links the v24.24.0 release notes); `nodejs.org/dist/index.json`: v24.24.0, 2026-12-07, `security: true`, OpenSSL 3.5.10 |
| Node-rated **high**, affecting 24.x | CVE-2026-143941 (HTTP/2 use-after-free on a reset `respondWithFD()` stream, remote crash); CVE-2026-143942 (TLS renegotiation that switches the client certificate leaves `authorized: true`); CVE-2026-143943 (incomplete fix of CVE-2026-106072: bracketed IPv6 literal skips IP SAN matching); CVE-2026-143948 (a PEM public key with Proc-Type/DEK-Info headers makes OpenSSL read a pass phrase from stdin/TTY, blocking the event loop) |
| Also | 11 medium (HTTP/2 session limits, TLS/SNI/mTLS session and CRL handling, proxy credential disclosure in an error, `net.Server` blockList on Worker transfer) and 1 low affecting 24.x; the bundled OpenSSL was updated |
| Where | (a) `default: image: node:24-alpine@sha256:116b800c…` (`.gitlab-ci.yml` line 52), used by `verify-knowledge-drift` (`node implementation/scripts/verify.mjs`), `sync-no-diff` (`node implementation/scripts/sync.mjs`) and `ca-chain-check-node` (shell and the `openssl` CLI only). (b) `unit-tests` (python image) runs `apk add 'nodejs~=24'`, which on Alpine 3.24 main resolves to **24.22.3-r0** (C13). It runs `npm ci --ignore-scripts` of the pinned, integrity-locked acorn package and then the function-size guard |
| Reachability in CI (read, not run) | None of these steps runs an HTTP/2 or TLS server, makes a Node TLS client connection, or parses a PEM key from untrusted input. They read repository files. `npm ci` makes the only network call, a TLS fetch of one integrity-checked tarball from the registry by hostname, not by an IPv6 literal |
| User side | Not in the CI images. Users run the `npx` MCP servers on their own Node (SEC-T784-01, tracked LOW: `PREREQUISITES.md` says Node 18+). The brave and gitlab servers are TLS clients of fixed hostnames |
| Fix options | (1) Bump the default image to the current `node:24-alpine` index (`0b019592…`, Node 24.24.0, **Alpine 3.25.0**, 0 days old today). This needs the checklist § 3 steps and the `ca-chain-check-node` job; it does not touch the tag jobs, which use the python image, so no `allowed_images` change is needed. (2) For `unit-tests`: wait until Alpine 3.24 main ships `nodejs` 24.24.x (the SEC-T786-01 pattern), or move the python image to Alpine 3.25 (that changes the tag jobs' digest and needs the user's `allowed_images` step on the release-gate runner). Also consider updating SEC-T784-01's user note to Node `>= 24.24.0` |
| Proposal | `SECURITY:LOW` (A06) for the CI use, by applicability. **Vendor severity is HIGH.** Plan-232 says "A new HIGH from T963 blocks the release", and ADR-011 says no acceptance covers a HIGH. So the Security Engineer must grade this before the release proceeds. If it is graded HIGH, the fix is option (1) plus a decision on (2), not an acceptance |

### 7.2 F-3: OpenSSL 3.5.9 in both pinned images

| Field | Value |
|-------|-------|
| Source | https://openssl-library.org/news/vulnerabilities/ (read 2026-12-09; the page was read only up to the first 100,000 characters, which cover every entry of 2026-11-10 to 2026-12-01) |
| Fixed in 3.5.10 | 13 CVEs, **all rated Low by OpenSSL**: CVE-2026-120666, -84785, -107494, -121482, -84786, -107493, -124709, -35190, -88823, -107496, -88822, -95691, -95692. They cover QUIC (6), AES-SIV and AES-GCM-SIV AAD and IV handling, CMS/PKCS#7 CRL CPU time, non-SMTP DANE NULL dereference, `PEM_X509_INFO_read_bio_ex` use-after-free on a failed append, the Suite B TLS 1.3 server, and `CMS_encrypt` with EC order 1. The three Moderate entries of December affect 4.0/4.1 only |
| Where | Pinned `libssl3`/`libcrypto3` 3.5.9-r0 in both images. Jobs that `apk add 'openssl~=3.5'` (`unit-tests`, `ca-chain-check-python`, `ca-chain-check-node`) pull Alpine 3.24's `openssl` 3.5.10-r0 (2026-12-01) and its matching `libssl3`. The tag jobs and `wiki-sync` add no `openssl` and stay on 3.5.9 |
| Reachability | The jobs are TLS clients of pinned hosts (git and libcurl, Python `ssl`). They use no QUIC, no DANE, no Suite B server, no AES-SIV and no CMS encrypt |
| Proposal | `SECURITY:LOW` (A06); fixed by the next digest bump of either image (both current tags carry 3.5.10). Not a release blocker |

## 8. CA chains, locally, without Docker

Method as in v1. The amd64 layers of the pinned images and of the current tags were downloaded through the registry API, each into its own scratch directory and each checked against its digest. Only `etc/ssl/*`, `etc/alpine-release` and `lib/apk/db/installed` were extracted (`--no-same-owner --no-same-permissions`); nothing from an image was executed. The fixtures passed `sha256sum -c SHA256SUMS` first (C15). Local OpenSSL is 3.0.13, so this is supporting evidence; the MR pipeline's CA jobs remain the gate.

| Image | Store (`cert.pem` sha256) | `ca-certificates` | `--ca-release` | `--cafile cert.pem` | `--capath certs` |
|-------|---------------------------|-------------------|----------------|---------------------|------------------|
| node, pinned | `5961c0a3c654…` | `-bundle` 20261020-r0 | exit 0, PASS | exit 0, PASS | exit 2, "no hashed certificate in the CA directory" (no hashed directory; the CI job skips `--capath` then, SEC-T768-03) |
| python, pinned | `5961c0a3c654…` | both 20261020-r0 | exit 0, PASS | exit 0, PASS | exit 0, PASS |
| node, current tag (Alpine 3.25.0) | `5961c0a3c654…` | `-bundle` 20261020-r0 | exit 0, PASS | exit 0, PASS | exit 2, as above |
| python, current tag (Alpine 3.25.0) | `5961c0a3c654…` | both 20261020-r0 | exit 0, PASS | exit 0, PASS | exit 0, PASS |

So a bump to either current tag does not change the CA store.

## 9. Blockers

- **Critical blocker candidate, for the orchestrator at once (type `external`, severity `critical` until graded): F-2.** It is a vendor-HIGH set (four Node.js CVEs rated high) in the pinned CI default image and in `unit-tests`' Alpine `nodejs`. My proposed project grade is `SECURITY:LOW` by applicability (section 7.1). Under plan-232 ("A new HIGH from T963 blocks the release"), the Security Engineer's grade decides whether this blocks v12.1.0. If it is HIGH, the remedy is a node image bump (section 7.1 option 1) and a decision for `unit-tests`; an acceptance cannot cover it (ADR-011).
- No npm or Python finding at or above high. No `--accept` is in use, so no acceptance is expired or void.

## 10. Findings and follow-ups (not done here)

| Id (proposed) | Finding | Source | Proposed grade |
|---------------|---------|--------|----------------|
| F-1 | `@zereight/mcp-gitlab@2.2.5` in range of GHSA-5xhm-p3jx-2fmc (`gitlab_api_request` allowlist bypass); fix `>= 2.3.7` | https://github.com/advisories/GHSA-5xhm-p3jx-2fmc | `SECURITY:LOW` (A01) |
| F-2 | Node 24.22.3 in `node:24-alpine@116b800c…` and Alpine 3.24 `nodejs` 24.22.3-r0; 4 high, 11 medium and 1 low Node CVEs fixed in 24.24.0 | https://nodejs.org/en/blog/vulnerability/december-2026-security-releases | `SECURITY:LOW` (A06) by applicability; vendor HIGH, so the Security Engineer must grade it before the release |
| F-3 | OpenSSL 3.5.9 in both pinned images; 13 Low CVEs fixed in 3.5.10 | https://openssl-library.org/news/vulnerabilities/ | `SECURITY:LOW` (A06) |

1. Grade F-2 first; it decides whether this release needs a `node:24-alpine` digest bump.
2. Grade F-1 and plan the `@zereight/mcp-gitlab` bump (`>= 2.3.7`) with its named-tool review. Meanwhile, cite the advisory in `PREREQUISITES.md`'s `GITLAB_ALLOWED_PROJECT_IDS` row.
3. At the next image bump: both tags are on Alpine 3.25.0. A python bump changes the tag jobs' digest, so it needs the user's `allowed_images` step and the CA jobs. Check `apk` pins such as `git~=2.54`, `nodejs~=24`, `docker-cli~=29`, `ripgrep~=15.1` and `npm~=11` against Alpine 3.25 before the bump.
4. Batch P: re-read #377 and PR #382 at the next Brave release.
5. Checklist § 1: the filesystem 2.4.0 `--allow-young` exception is no longer needed (21 days old).
