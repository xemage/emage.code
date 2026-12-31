# Artifact: mcp-pin-audit-next-v3.md

> Immutable once produced; revisions bump `<N>`.

## Metadata

- **Author**: devops-engineer (T1015). **Date**: 2026-12-23. **Owner**: devops-engineer.
- **Task**: T1015 (`docs/tasks/task-T1015.md`), plan `docs/plans/plan-241-release-v14.md` (row T1015), release v14.0.0 (MAJOR; the user's words of 2026-12-22: "start preparing v14.0.0").
- **Based on**: `docs/artifacts/mcp-pin-audit-next-v2.md` (form and commands); `docs/wiki/mcp-pin-bump-checklist.md` § 1 to § 5; `docs/tracked-debt.md` (checklist items 17, 19, 35, 43, 44, 47, 50, 56; batches P and AB; § Dates); `implementation/knowledge/mcp/servers.yaml`, `.gitlab-ci.yml`, `ci/requirements-*.txt`, `ci/js/`, `implementation/runtime/{security,memory}/requirements-mcp-server.lock.txt` at `ccf59c61` (branch `agent/devops-engineer/T1015`, clean).
- **Scope**: report only. No pin, `servers.yaml` entry, lock, image, CI file, script, acceptance or test was changed. No `docker` command was run (DOCKER_HOST is a remote production host). No MCP server was started and no audited package was executed; packages were only listed, resolved (`--package-lock-only`, `--ignore-scripts`) or unpacked as text (`browsers.json`). Registry layers were read by HTTP and only `etc/ssl/*`, `etc/alpine-release` and `lib/apk/db/installed` were taken from them; nothing from an image was executed. Outside services got a generic client name and no name, e-mail address, project name or host name of this repository. No `.env`, token or settings file was read.
- **Two reading days.** The first pass was on 2026-12-22 (22:26 to 22:34 UTC). It was interrupted by a usage limit. Every advisory and digest check was then **repeated on 2026-12-23 (12:29 to 12:33 UTC)**. A row below carries the time of the run it reports; rows marked "12-22" were not repeated (the reason is in the row).

## 0. Blockers and candidates for the release gate (read first)

No new HIGH or CRITICAL advisory in an npm or Python package that the release ships, **and no expired acceptance** (none exists: no `--accept` is in use). Three findings need a decision before the tag; I rank F-1 first.

| Id (proposed) | What | Why it may block | Needs |
|---|---|---|---|
| **F-1** | `@playwright/mcp@0.0.83` installs **Chrome for Testing 155.0.8059.12**. CVE-2026-125350 (Chromium XML use-after-free, remote code execution inside the sandbox through a crafted page, Chromium High, **exploited in the wild**, in the CISA KEV catalog since 2026-11-10) is fixed in Chrome 157.0.8103.50 (Stable, 2026-11-09; Extended Stable 156.0.8078.96) per secondary sources. The pin's browser is older than both. It is not in `docs/`, `implementation/` or the debt file. | Checklist § 1 step 6 treats "a Stable release that fixed an exploited-in-the-wild Chrome vulnerability after the bundled version" as a blocker **for a bump**, and records the delay and a decision with the Security Engineer when no newer `@playwright/mcp` exists. A newer one exists (0.0.87, 13 days old; 0.0.88, 6 days). The same rule says the browser may not be more than one major behind Stable: Stable is **159.0.8154.112** today, the pin's browser is four majors behind. | Security Engineer grade (T1021/T1016 scope) and a decision: bump through the full checklist, or record the delay. Section 5.1 |
| **F-2** | `@modelcontextprotocol/server-memory@1.0.0` is in range of **three published repository advisories** that neither `npm audit` nor the GitHub Advisory Database list: GHSA-48j5-hj63-c82c (medium, `>= 1.0.0, < 2.2.2`), GHSA-72p8-6x4x-6673 (medium, `< 2.2.3`) and GHSA-8qfg-5898-h84g (low, `< 2.2.3`). All three need a local account that can write the memory file's directory. v2 of this audit (2026-12-09) wrote "none" for this package because it read only the global database. | Below HIGH, so not a blocker by the plan's wording. Listed because it is a security fix that matters and a pin bump is cheap now (2.2.3 is 18 days old). | Grade (proposed `SECURITY:LOW`) or bump to `>= 2.2.3`. Section 3.2 |
| **F-3** | Docker Engine **HIGH** published 2026-12-21: GHSA-7cfq-22r6-qp73 / CVE-2026-92543 (insecure-registry fallback through malicious DNS answers; fixed in Docker Engine **29.8.2**). On the user's CI hosts, not in the repository. | A new HIGH in what we run. Not a container escape, so the out-of-cycle trigger of item 44 does not fire by its words. The pinned image digests limit the effect (a substituted manifest would not match the pinned digest), and the CI pulls from Docker Hub without registry credentials. | User step: record the Docker Engine version of the runner hosts (checklist § 5, item 44); `>= 29.8.2` is fixed. I cannot read the version. Section 6.3 |

If the Security Engineer grades F-1 HIGH, an acceptance cannot cover it (ADR-011); the remedy is the bump of `@playwright/mcp` to 0.0.87 or later, which changes `servers.yaml`, `APPROVED_NPX_PINS`, the mirrors and the registry (checklist § 1 step 5). That is a decision for the orchestrator, not a release-prep edit of mine.

## 1. Summary

- **Release-gate command passes** (12-23 12:30:05Z): `audit --audit-level high --signatures` with no `--accept` exits 0; 156 packages with verified registry signatures, 32 with verified attestations. `audit --audit-level low` exits 0 as well (the v2 moderate GHSA-5xhm-p3jx-2fmc is gone with GitLab MCP 3.1.2). `age` exits 0, no `--allow-young`. 5 npm pins, no PyPI pin, no docker pin.
- **Removed servers**: no pin, entry or launcher of `filesystem`, `git`, `sequential-thinking` or `supabase` is left in a shipped configuration (section 2.2).
- **pip-audit 2.10.1**: both runtime locks and the three `ci/requirements-*.txt` report no known vulnerabilities (12-23 12:30:17Z). `npm audit` of `ci/js` (acorn 8.19.0): 0 vulnerabilities.
- **Images**: both pinned digests still exist and hash to their digests. The node pin is the current `24-alpine3.24` index; the python pin's amd64 manifest is the one the `3.12-alpine3.24` tag still serves. Newer tags (`24-alpine`, `3.12-alpine`) are Alpine 3.25.1 builds that the `apk` pins cannot use. CA question of item 35: **not affected** (section 6).
- **Vendor severity items that do not block**: Node.js 24.24.0 (pinned, carries the four Node-high fixes of 2026-12-09); the critical Node.js 26 `JSON.parse` flaw of 2026-12-17 does not affect 24.x; OpenSSL has three new Low entries of 2026-12-22 (two apply to 3.5.x, fixed in 3.5.11) (section 6.2).
- **Brave #377 (batch P)**: still open, 0 comments; PR #382 open and unmerged; no release after v2.2.0 (section 4).
- **Dates before 2027-01-28**: none stops a tag by itself, but the review on 2027-01-28 (item 43) is 36 days away (section 7).

## 2. Commands run

Worktree `/home/emage/Code/emage/worktrees/agent-devops-engineer-T1015`; scratch `/tmp/claude-1000/s/670097500169/scratchpad/p241/t1015/`. npm ran through `audit-mcp-pins.py` (empty user and global config, `https://registry.npmjs.org/`), or with empty config files and a scratch cache.

| # | Command (shortened) | Time (UTC) | Exit | Result |
|---|---------|------|------|--------|
| C1 | `python3 scripts/audit-mcp-pins.py list` | 12-23 12:29:55Z | 0 | 5 npm pins: `@zereight/mcp-gitlab` 3.1.2, `@playwright/mcp` 0.0.83, `@modelcontextprotocol/server-memory` 1.0.0, `@brave/brave-search-mcp-server` 2.2.0, `toolradar-mcp` 2.1.0; no PyPI, no docker pin |
| C2 | `python3 scripts/audit-mcp-pins.py provenance` | 12-23 12:29:55Z | 0 | "pinned versions without provenance: 1" (`toolradar-mcp@2.1.0`; its latest 2.4.0 has provenance) |
| C3 | `python3 scripts/audit-mcp-pins.py audit --audit-level high --signatures` (no `--accept`) | 12-23 12:30:05Z (first run 12-22 22:26:46Z, same result) | **0** | "156 packages have verified registry signatures", "32 packages have verified attestations", "result: no finding at or above the audit level"; the manual-read notice names `server-memory@1.0.0` (section 3.2) |
| C4 | `python3 scripts/audit-mcp-pins.py audit --audit-level low` | 12-23 12:30:13Z | 0 | "no known vulnerabilities" |
| C5 | `python3 scripts/audit-mcp-pins.py age` (no `--allow-young`) | 12-23 12:30:16Z | 0 | "pins younger than 7 days without an exception: 0"; ages in section 5 |
| C6 | `uvx --from pip-audit==2.10.1 pip-audit -r <file> --no-deps --disable-pip`, five files; `cmp` of the two runtime locks | 12-23 12:30:17Z (12-22 22:27:37Z, same) | 0 (each); `cmp` 0 | "No known vulnerabilities found" (each); section 2.3 |
| C7 | `npm audit --audit-level=low` and `npm audit signatures` on a scratch copy of `ci/js/package.json` and `package-lock.json` (`cmp` equal to the repository's), after `npm ci --ignore-scripts` | 12-23 12:30:21Z (12-22 22:27:56Z, same) | 0 (each) | "found 0 vulnerabilities"; "1 package has a verified registry signature" |
| C8 | GitHub Advisory Database REST API (anonymous), `ecosystem=npm` and `pip`, `affects=<pkg>`, plus `type=malware` for the npm packages (12-22 only) | 12-23 12:30:29Z and 12:30:31Z | HTTP 200 | section 3 |
| C9 | GitHub repository advisories `repos/<repo>/security-advisories?state=published`: `zereight/gitlab-mcp`, `microsoft/playwright-mcp`, `brave/brave-search-mcp-server`, `modelcontextprotocol/servers` (memory only), `acornjs/acorn`, `modelcontextprotocol/typescript-sdk`, `modelcontextprotocol/python-sdk` | 12-23 12:30:43Z | HTTP 200 | section 3 |
| C10 | `POST https://registry.npmjs.org/-/npm/v1/security/advisories/bulk` for the 5 pins, their latest versions and acorn | 12-22 22:28:26Z (not repeated: C8 and C9 cover the same ground, and the result was empty) | HTTP 200 | `{}`: no advisory |
| C11 | Brave: `repos/brave/brave-search-mcp-server` issue 377, pull 382, releases, `compare/v2.2.0...main` | 12-23 12:30:43Z | HTTP 200 | section 4 |
| C12 | Docker Hub registry HTTP API with an anonymous pull token (helper script, `python3 -I`): index of each pinned digest and of each tag, linux/amd64 manifest, config, layers; every body sha256-checked | 12-23 12:30:59Z (12-22 22:29:43Z, same digests) | 0 | section 6.1 |
| C13 | `sha256sum -c SHA256SUMS` in `tests/fixtures/ca-chains`; `sh scripts/check-ca-chains.sh --ca-release <apk db>` and `--cafile <cert.pem> tests/fixtures/ca-chains`, on the stores of the pinned and of the current-tag amd64 images | 12-23 12:31:22Z (12-22 22:30:25Z, same) | 0 (each) | section 6.4 |
| C14 | `nodejs.org/dist/index.json`; `endoflife.date` (python 3.12, alpine-linux); Alpine `v3.24` and `v3.25` `main` and `community` `APKINDEX.tar.gz`; PyPI JSON for `mcp`, `httpx2` | 12-23 12:32:13Z to 12:32:22Z | HTTP 200 | sections 6.2, 6.5, 8 (the first APKINDEX request failed with "network unreachable" and succeeded on the repeat) |
| C15 | Vendor pages read: `nodejs.org/en/blog/vulnerability` (list), `.../december-2026-security-releases`, `.../december-2026-json-parse-vulnerability`; `openssl-library.org/news/vulnerabilities/` (first 100,000 of 479,380 characters, which hold every entry from 2026-12-01 on) | list and OpenSSL 12-23 about 12:32Z; the two Node posts 12-22 22:30Z | read | section 6.2 |
| C16 | OSV API (`api.osv.dev`), Go packages `opencontainers/runc`, `containerd/containerd/v2`, `moby/moby/v2`, `docker/docker`, published since 2026-11-15 | 12-23 12:32:13Z | HTTP 200 | section 6.3 |
| C17 | GitLab Runner changelog `CHANGELOG.md` v19.5.3 to v19.5.6 (public) | 12-22 22:33Z (not repeated; the runner releases page lists nothing newer than 12-16) | read | section 6.3 |
| C18 | `https://www.cisa.gov/.../known_exploited_vulnerabilities.json` (catalog 2026.12.22), entries added since 2026-10-22 for Chromium, Node, Docker, GitLab, OpenSSL; Chrome for Testing `last-known-good-versions.json`; `npm pack playwright-core@<v>` and `browsers.json` of the three versions | 12-23 12:33:14Z and 12:32:50Z | HTTP 200 | section 5.1 |
| C19 | npm registry documents (`time`, `dist-tags`, versions) for the 5 pins and acorn; GitHub releases of `zereight/gitlab-mcp`, `microsoft/playwright-mcp`, `modelcontextprotocol/servers` read for security lines | 12-23 12:32:13Z and 12:32:36Z | HTTP 200 | section 5 |
| C20 | `npm install --package-lock-only --ignore-scripts` of the 5 pins in a scratch folder; transitive versions read | 12-22 22:32Z (not repeated; the pins did not change) | 0 | `@modelcontextprotocol/sdk` 1.32.2, `hono` 4.13.28, `express` 5.2.1, `zod` 4.6.7, `cross-spawn` 7.1.2, `undici` 6.29.2, 157 packages |

Not run: the MR pipeline's `ca-chain-check-node` and `ca-chain-check-python` jobs (only a pipeline runs them, and this task pushes nothing); item 35 still needs them on the release commit. C13 is the local substitute (local OpenSSL 3.0.13, the CI jobs use the image's `openssl~=3.5`).

### 2.1 Pins read

`implementation/knowledge/mcp/servers.yaml` pins five npm packages (C1). `python3 scripts/audit-mcp-pins.py` reports no PyPI pin; `mcp-server-git` left with the `git` server.

### 2.2 Removed servers: no pin left in a shipped configuration

Checked at `ccf59c61`, 12-22 22:2xZ (the tree did not change on 12-23).

- Package-name search (`server-filesystem`, `server-sequential-thinking`, `mcp-server-git`, `mcp-server-supabase`, `@supabase/mcp`) over the whole repository except `docs/`: hits only in `tests/functional/test_audit_mcp_pins.py` and `tests/functional/test_mcp_package_pins.py` (absence guards) and `docs/`, history and fixture text. Nothing under `implementation/` or the top-level platform folders.
- Server keys parsed from every shipped MCP configuration: `.mcp.json` (12 servers), `.vscode/mcp.json` (9), `.opencode/opencode.json` (12), `.cline/mcp.json` (12), `.agents/mcp_config.json` (10), `implementation/.{cline,agents,vscode,opencode}/…` (same sets), `.codex/config.toml` (`[mcp_servers.*]`: gitlab, playwright, memory, brave, hf-mcp-server, context-retriever, security-audit, poc-security-audit, toolradar). None holds `filesystem`, `git`, `sequential-thinking` or `supabase`. `mcp__<name>__` tool references of the four: none outside `docs/` and `tests/`.
- The only mentions in shipped, non-test files are the comment at `servers.yaml` line 53 and the migration text in `implementation/PREREQUISITES.md` line 60 ("are no longer shipped"). Both are intended.

### 2.3 pip-audit per file (C6)

| Scope | File | Exit | Result |
|---|---|---|---|
| security-audit, poc-security-audit, context-retriever | `implementation/runtime/security/requirements-mcp-server.lock.txt` | 0 | No known vulnerabilities found |
| memory runtime (byte-identical to the security lock, `cmp` 0) | `implementation/runtime/memory/requirements-mcp-server.lock.txt` | 0 | No known vulnerabilities found |
| `unit-tests` | `ci/requirements-ci.txt` | 0 | No known vulnerabilities found |
| `validation-super-gate` | `ci/requirements-gate.txt` | 0 | No known vulnerabilities found |
| `release-docs-gate` | `ci/requirements-release.txt` | 0 | No known vulnerabilities found |

pip-audit printed only its usual `--no-deps` hash-advice warnings. `mcp==2.2.0` and the `httpx2` floor are by hand; both are outside every advisory range (section 3.3). **Item 17** (the six pins certifi, pycparser, pydantic, pydantic-core, sse-starlette, starlette; regenerate sooner only if an advisory names one of them): none is named by pip-audit or by the GitHub database since 2026-12-09, so item 17 stays on hold.

## 3. Advisories since 2026-12-09

Read on 2026-12-23 (C8, C9) with a repeat of the 12-22 reads. "New" means published or updated on or after 2026-12-09.

### 3.1 npm pins

| Package (pin) | Global database (C8) | Repository advisories (C9) | Affects the pin? |
|---|---|---|---|
| `@zereight/mcp-gitlab` (3.1.2) | 5 entries, all published 2026-09-15 to 2026-12-01; none new | 35 published; the newest is **GHSA-3fwh-c74v-78v3** (high, 2026-12-03, `<= 3.1.1`, fixed **3.1.2**: Private-Token and JOB-TOKEN headers forwarded to cross-origin redirect targets); nothing after 2026-12-03 | **no.** 3.1.2 is the fix of the newest advisory; every older range ends below it |
| `@playwright/mcp` (0.0.83) | GHSA-6fg3-hvw7-2fwq (high, `< 0.0.40`) | 0 published | no for the package; **yes for its bundled browser** (F-1, section 5.1) |
| `@modelcontextprotocol/server-memory` (1.0.0) | none | **3 published in `modelcontextprotocol/servers`**, section 3.2 | **yes**, F-2 |
| `@brave/brave-search-mcp-server` (2.2.0) | none | 0 published | no (SEC-T702-08 and SEC-T925-01 are project findings, section 4) |
| `toolradar-mcp` (2.1.0) | none | not read (no public repository known to me) | no |
| `acorn` (8.19.0, `ci/js`) | two 2020 entries, `< 8` ranges | 0 published | no |
| malware advisories (`type=malware`, 12-22) | none for any of the six | n/a | no |
| npm bulk endpoint (C10, 12-22) | `{}` | n/a | no |

Transitives: covered by C3, C4, C7. Repository advisories for the SDK in the tree: `@modelcontextprotocol/typescript-sdk` has 10 published, the newest 2026-10-15; the tree holds `@modelcontextprotocol/sdk` **1.32.2**, which is at or above every fix (1.32.0, 1.30.1). Not read for lack of request budget on 12-22: repository advisories of `microsoft/playwright`, `honojs/hono`, `honojs/node-server`, `expressjs/express`, `colinhacks/zod`, `nodejs/undici` (**not checked**; the global database and `npm audit` cover those packages and report nothing).

### 3.2 F-2: `server-memory@1.0.0` and three repository advisories

| Field | Value |
|---|---|
| Ids | GHSA-48j5-hj63-c82c; GHSA-72p8-6x4x-6673; GHSA-8qfg-5898-h84g (no CVE ids). Published in `modelcontextprotocol/servers`; the global database returns 404 for each id and `npm audit` and the npm bulk endpoint do not list them |
| Severity and range | 48j5: medium, base CVSS 4.2 (the text adds a conditional environmental score of 7.8), `>= 1.0.0, < 2.2.2`, published 2026-11-27, fixed 2.2.2. 72p8: medium, `< 2.2.3`, 2026-12-05, fixed 2.2.3. 8qfg: low, `< 2.2.3`, 2026-12-05, fixed 2.2.3 |
| Defects | 48j5: a race on `saveGraph`'s temporary file lets a local account that can write the graph directory make the server apply the graph's mode to another file (symlinked chmod). 72p8: a planted symlink at the memory file leaks its target on save. 8qfg: a `refreshLock` symlink race touches any file the server user owns |
| Source | the advisory pages in `modelcontextprotocol/servers` and the release notes v2.6.0 (2026-11-27) and v2.7.0 (2026-12-05) of that repository, read through the GitHub API |
| Applicability here | Low by my reading, for the Security Engineer to confirm. The entry runs `npx -y @modelcontextprotocol/server-memory@1.0.0` over stdio on the user's own machine, with no `MEMORY_FILE_PATH` set (`servers.yaml` lines 122 to 127). All three need another local account, or a process of the same user, that can write in the memory file's directory. A same-user process already holds the user's rights (the same family as SEC-T660-01, which is accepted). Not checked: where 1.0.0 puts its default file, and whether the 1.0.0 code has the 72p8 and 8qfg paths (the ranges say so; I did not read the 1.0.0 source) |
| Why v2 missed it | v2 read only the global database and the npm bulk endpoint, which carry none of the three. The checklist § 1 step 4 and § 4 do not name the repository advisory list. Proposal: add it to step 4 |
| Proposal | `SECURITY:LOW` (A01/A04 class: local file race), or bump to `>= 2.2.3` (2.2.3 is 18 days old, provenance yes; 2.2.4 is 5 days old). The bump changes the SDK generation (memory 2.x) and v2.2.3 changes read-tool behavior when the memory directory is missing, so it needs the checklist § 1 steps 2 to 5 (`npm diff`, tool-list comparison) and a regeneration. Not a release-prep edit of mine |

### 3.3 Python

| Package | Source | Result |
|---|---|---|
| `mcp==2.2.0` (by hand, runtime locks and `ci/requirements-ci.in`) | GitHub database (12 entries) and `modelcontextprotocol/python-sdk` repository advisories (12, newest 2026-10-05) | none new; every range ends below 2.2.0 (GHSA-84m7, -rwrf, -5h93, -w4fh, -qx49 fixed in 2.2.0) |
| `httpx2` floor `>= 2.12.0` (locked 2.14.0 and 2.16.0) | GitHub database (5 entries, 2026-09-08) | none new; locked versions are above the newest fix (2.12.0) |
| `cryptography`, `certifi`, `pycparser`, `pydantic`, `pydantic-core`, `sse-starlette`, `starlette` | GitHub database | none new since 2026-12-09 |
| every file | pip-audit 2.10.1 (C6) | none |

`encode/httpx` has no repository advisory; `httpx2` is a different project and its repository advisory list was **not checked**.

## 4. Brave issue #377 (batch P)

Read 2026-12-23 12:30:43Z (C11); unchanged from 12-22 22:28Z and from v2.

- https://github.com/brave/brave-search-mcp-server/issues/377: **open**, no `state_reason`, **0 comments**, no labels, last updated 2026-11-19T06:50Z.
- Fix proposal PR #382 ("add a request timeout and response size limit to issueRequest"): **open, not merged**, base `main`, last updated 2026-12-01T07:59Z, one comment (the author asking whether anything is needed). Read from metadata only; the diff was not reviewed.
- Releases: newest **v2.2.0** (2026-11-19), the pin. `main` is 5 commits ahead (CODEOWNERS, `cross-spawn` 7.1.2, Docker image OpenSSL 3.5.10, two HTTP session-eviction fixes); none touches `issueRequest` or the answers path. No release carries a fix. On 12-22 the project closed several unmerged pull requests of one contributor (#336, #338, #344, #347); none concerns #377.
- **SEC-T702-08 and SEC-T925-01 stay open and unchanged.** They close when a Brave release with the fix is published and pinned.

## 5. Pins, age and candidates

Ages on 2026-12-23 from the registry's `time` field (C5, C19). Provenance from C2.

| Pin | Published (UTC) | Age (days) | Provenance | Age status |
|---|---|---|---|---|
| `@zereight/mcp-gitlab@3.1.2` | 2026-12-03T13:47Z | 19 | yes | ok |
| `@playwright/mcp@0.0.83` | 2026-09-28T23:19Z | 85 | yes | ok |
| `@modelcontextprotocol/server-memory@1.0.0` | 2026-10-11T02:42Z | 73 | yes | ok |
| `@brave/brave-search-mcp-server@2.2.0` | 2026-11-19T17:17Z | 33 | yes | ok |
| `toolradar-mcp@2.1.0` | 2026-08-21T12:47Z | 123 | **no** (known) | ok |

Item 50: the two young-pin exceptions have lapsed; no exception is recorded; `age` needs none.

**Candidates only, no bump.** "Newest at least 7 days old" is the newest version that already meets the 7-day rule of checklist § 1 step 1.

| Package | Pin | Latest (age) | Newest >= 7 days old | Fixes a security problem that matters here? |
|---|---|---|---|---|
| `@zereight/mcp-gitlab` | 3.1.2 | 3.4.3 (2026-12-22, 0 d) | 3.3.0 (2026-12-15, 8 d) | **no known one.** The release notes of v3.1.3 to v3.4.3 contain no security line; the repository lists no advisory after GHSA-3fwh (fixed in 3.1.2). 10 newer versions; a bump changes the tool surface and the 44 named-tool grants, so it needs the full § 1 review |
| `@playwright/mcp` | 0.0.83 | 0.0.88 (2026-12-17, 6 d) | 0.0.87 (2026-12-10, 13 d) | **yes, F-1:** 0.0.87 and 0.0.88 bundle Playwright 1.66/1.67-alpha and Chromium **160.0.8195.19** (read from `browsers.json`), which includes the CVE-2026-125350 fix; 0.0.83 has 155.0.8059.12. Checklist § 1 step 6 also needs the flag re-check and the blocked-origins re-check. Note: 160 is above Stable 159, so the "not more than one major behind" rule is met; the step-6 reading of a newer-than-Stable browser is a point for the Security Engineer |
| `@modelcontextprotocol/server-memory` | 1.0.0 | 2.2.4 (2026-12-18, 5 d) | 2.2.3 (2026-12-05, 18 d) | **yes, F-2:** 2.2.2 fixes GHSA-48j5, 2.2.3 fixes GHSA-72p8 and GHSA-8qfg |
| `@brave/brave-search-mcp-server` | 2.2.0 | 2.2.0 | none | n/a (SEC-T702-08 and SEC-T925-01 wait for a release) |
| `toolradar-mcp` | 2.1.0 | 2.4.0 (2026-11-04, 49 d) | 2.4.0 | no advisory; 2.4.0 has provenance, 2.1.0 has none (the only supply-chain gap of the five) |
| `acorn` (`ci/js`) | 8.19.0 | 8.19.2 (2026-12-11, 12 d) | 8.19.2 (no provenance) | no; `ci/js/README.md` asks 14 days, so 8.19.2 is not yet eligible |
| `mcp` (runtime locks, by hand) | 2.2.0 | 2.4.1 (2026-12-23) | not assessed | no advisory against 2.2.0 |
| `httpx2` (locks) | 2.14.0 / 2.16.0 | 2.18.1 (2026-12-07, 16 d) | 2.18.1 | no |

### 5.1 F-1: the browser that `@playwright/mcp@0.0.83` installs

| Field | Value |
|---|---|
| Ids | CVE-2026-125350 (Chromium, use-after-free in the XML component). CISA KEV: added **2026-11-10**, catalog 2026.12.22, read 12-23 12:33Z. Second KEV entry added since 2026-10-22: CVE-2024-3157 (2026-12-16; an old Chromium sandbox-escape bug fixed long before 155, so it does not apply) |
| Severity | Chromium High; "an exploit exists in the wild" (KEV: "a remote attacker to execute arbitrary code inside the sandbox via a specially crafted webpage") |
| Pin | `@playwright/mcp@0.0.83` depends on `playwright-core@1.64.0-alpha-1790635538000`, whose `browsers.json` says chromium revision 1247, **155.0.8059.12** (the number `implementation/PREREQUISITES.md` states). Browser version today: Chrome for Testing Stable **159.0.8154.112** (12-23 12:32Z) |
| Fix | Chrome 157.0.8103.50 on Stable (2026-11-09), Extended Stable 156.0.8078.96, per secondary sources (web search results of 12-23). **Not confirmed against Google's Chrome Releases post**; I could not open it. The KEV entry itself is primary |
| Applicability here | Users who followed PREREQUISITES (`npx -y @playwright/mcp@0.0.83 install-browser chrome-for-testing`) run this browser for the QA, Frontend and Demo roles. The server blocks local and metadata origins but not the open web, so a page a role opens is the attack path. The exploit gives code only inside Chrome's sandbox, so a second flaw is needed to leave it. Not checked: whether the user's setup launches the browser with its sandbox on |
| Tracked? | No (grep of `docs/` and `implementation/` for the CVE: no hit) |
| Proposal | Grade by the Security Engineer. By checklist § 1 step 6 this is a blocker for a bump to a browser that lacks the fix, and it is a delay to record when no newer package exists. Here a newer one exists, so my proposal is the bump of `@playwright/mcp` to 0.0.87 (13 days old, provenance yes) through the full checklist, **or** a dated, recorded decision by the user to ship 0.0.83 with the delay stated in the release document |

## 6. CI images

### 6.1 Registry read, 2026-12-23 12:30:59Z (C12), no docker

Every manifest, config and layer body was hashed against its digest; both pinned index digests were fetched **by digest** and match.

| Pin (`.gitlab-ci.yml`) | Still exists | Tag today (index) | linux/amd64 manifest: pin / tag | Pin contents (amd64) | Age of the pin | Newer one out? |
|---|---|---|---|---|---|---|
| `node:24-alpine3.24@sha256:0a86784c21bb…` (line 65) | **yes**, hash matches | `24-alpine3.24` = same index `0a86784c…` | `87993125b8cd…` / same | created 2026-12-09T17:24Z, Node 24.24.0, Alpine 3.24.4, `libssl3` 3.5.9-r0, `ca-certificates-bundle` 20261020-r0, no hashed `/etc/ssl/certs` entries | image 14 days; pin read 2026-12-12 (11 days) | **No on Alpine 3.24.** `node:24-alpine` is now `sha256:deb5d6677935…` (amd64 `315dfd2667ee…`, created 2026-12-16T02:46Z, Node 24.24.0, **Alpine 3.25.1**, `libssl3` 3.5.10-r0). Not takeable: Alpine 3.25 main has `nodejs` 26.15.1 and `git` 2.56.1, so `nodejs~=24.24` and `git~=2.54` do not resolve (section 6.5) |
| `python:3.12-alpine@sha256:e064671ca452…` (the python-image jobs, from line 95) | **yes**, hash matches | `3.12-alpine3.24` = index `c5ba3deef00c…` (differs only in the riscv64 entry, as noted in the CI header) | `a61cbd76a882…` / **same** | created 2026-11-05T19:31Z, Python 3.12.16, Alpine 3.24.4, `libssl3` 3.5.9-r0, `ca-certificates` and `-bundle` 20261020-r0, 236 hashed entries | image 48 days; first read 2026-11-06 (47 days) | **No on Alpine 3.24** (same amd64 manifest). `python:3.12-alpine` is now `sha256:3ed2b2d6f92e…` (amd64 `8c37df459620…`, created 2026-12-16T02:52Z, Python 3.12.16, **Alpine 3.25.1**, `libssl3` 3.5.10-r0). Python 3.12.16 is still the newest 3.12 (endoflife.date 12-23) |

`ci_images_reviewed_on: 2026-12-12`: `tests/functional/test_ci_hash_pins.py` passes through 2027-04-11 and fails from 2027-04-12 (120 days). Nothing to change for this release.

Item 19: no digest bump is proposed, so no `PYTHON_IMAGE`, `DRIFT_GATE_APK` or `PINNED_IMAGE` edit is triggered. Item 44: the python digest does not move, so no `allowed_images` change on the release-gate runner is due before this tag (the move is due by 2027-03-19 with SEC-T973-03).

### 6.2 Vendor items on the images (12-23 about 12:32Z; the two Node posts 12-22)

| Item | Finding | Applies here? |
|---|---|---|
| Node.js 24 | v24.24.0 (2026-12-07, security) is still the newest 24.x (nodejs.org dist index, 12-23). It carries the four Node-high fixes of the 2026-12-09 release (CVE-2026-143941, -143942, -143943, -143948) and 11 medium, 1 low. The v2 finding F-2 is **closed**: the node pin is 24.24.0 and `unit-tests` installs `nodejs~=24.24` | no further action |
| Node.js critical, 2026-12-17 | CVE-2026-143945, `JSON.parse` memory corruption, **critical**, fixed in 26.15.1. The advisory says **24.x and 22.x are not affected** ("older V8 versions that lack the affected code"). No announcement is newer than 12-17 | Not in CI. For users: someone who runs the `npx` servers on **Node 26 below 26.15.1** is exposed (the servers parse JSON from stdio and from their APIs). `PREREQUISITES.md` says Node 18+; a note to use 26.15.1 or later when on 26 is a documentation point |
| OpenSSL | Three entries of **2026-12-22**, all rated **Low**: CVE-2026-120664 (X.509 RFC 3779 path validation CPU use, only when a verify callback accepts all errors), CVE-2026-95690 (DTLS handshake reassembly memory use), CVE-2026-121481 (4.x only). The first two affect 3.5.0 to 3.5.10 and are fixed in **3.5.11**. CVE-2026-120666 (Low, 2026-12-01) is fixed in 3.5.10. Alpine 3.24 and 3.25 main ship 3.5.10-r0 on 12-23; 3.5.11 is not packaged yet | Proposed `SECURITY:LOW` (A06): the jobs use TLS clients, no DTLS, no RFC 3779 certificates. It is the residue of **SEC-T973-03** (both digests carry `libssl3` 3.5.9; due by 2027-03-19), now with 3.5.11 as the next target. No HIGH or Critical entry for 3.5.x |

### 6.3 Runner hosts (user steps; item 44)

I cannot read any version of the user's hosts. What I found in public sources:

| Item | Source and time | Finding | Action |
|---|---|---|---|
| F-3 Docker Engine | OSV `GHSA-7cfq-22r6-qp73` (CVE-2026-92543), published 2026-12-21, read 12-23 12:32Z | **HIGH.** The insecure-registry check matches when any DNS answer is loopback, so a crafted answer set can disable certificate checks and enable HTTP fallback for a registry connection; impact: registry credentials sent to an attacker host, or a substituted tag. Fixed in **Docker Engine 29.8.2**. Same day-range: GHSA-6m9p-4h64-m6vh (moderate, Swarm overlay frame injection, 2026-12-03) | User: record the Engine version of the runner hosts in checklist § 5 and update if below 29.8.2. The CI pulls anonymously from Docker Hub and by digest, so the credential impact is nil and a substituted manifest would not match the digest; proposed grade `SECURITY:LOW` by applicability, vendor HIGH. The only Engine version in the repository is 29.9.2 (TD-T726-02, the CWSO host, unverified), which would be fixed |
| containerd | OSV `GHSA-vwhp-8p66-mq4f`, 2026-11-19, HIGH, fixed 2.2.10 / 2.3.7 / 2.4.2 | daemon crash (denial of service) when an image with a malformed digest annotation is pulled. No container escape | record the containerd version with the Engine version |
| runc | OSV, since 2026-11-15 | no entry | none |
| GitLab Runner | public changelog, 12-22 22:33Z | The last recorded runner is **19.5.3** (checklist § 5, 2026-11-19). 19.5.4 (2026-11-24) fixes "Apply `allowed_users` to Docker service containers"; 19.5.5 (2026-12-02) fixes cache archive paths and a job-input expression output limit; **19.5.6** (2026-12-16) is maintenance only. The changelog gives no severities. `services_limit = 0` is set, which covers the services fix | User: update to 19.5.6 and record it. Not a container-escape item by the changelog's wording |
| Host kernel | not checked | no source read | user records it |

None of these is a "critical container-escape advisory" by the wording of item 44, so none stops the tag by that rule. They are the recurring record of item 44 and are due at this image review.

### 6.4 CA question of item 35 (C13, 12-23 12:31:22Z)

The fixtures passed `sha256sum -c` first. The stores come from the amd64 layers by the v2 method.

| Image | `cert.pem` / bundle sha256 | `ca-certificates` | `--ca-release` | `--cafile` |
|---|---|---|---|---|
| node pin (`0a86784c…`) | `5961c0a3c654…` | `-bundle` 20261020-r0 | exit 0, PASS | exit 0, PASS: "0 of 19; controls validating: 1 of 1" |
| python pin (`e064671c…`) | `5961c0a3c654…` | both 20261020-r0 | exit 0, PASS | exit 0, PASS: "0 of 19; controls validating: 1 of 1" |
| node `24-alpine` (Alpine 3.25.1) | `5961c0a3c654…` | `-bundle` 20261020-r0 | exit 0, PASS | exit 0, PASS |
| python `3.12-alpine` (Alpine 3.25.1) | `5961c0a3c654…` | both 20261020-r0 | exit 0, PASS | exit 0, PASS |

The bundle is byte-identical in all four, and "0 of 118" store certificates carry a compromised key. **Item 35 is not affected by the pins or by the newer tags.** `--capath` was not re-run (the python hashed directory was not reconstructed); the package version and the bundle hash equal those for which v2 passed it. Item 35's requirement stays open: both CA jobs must pass on the release commit's own pipeline.

### 6.5 `apk` pins against Alpine (C14, 12-23 12:32:22Z)

| Package | Pin | Alpine 3.24 | Alpine 3.25 |
|---|---|---|---|
| `nodejs` | `~=24.24` | 24.24.0-r0 (resolves) | 26.15.1-r0 (does not) |
| `git` | `~=2.54` | 2.54.1-r0 (resolves) | 2.56.1-r0 (does not) |
| `openssl` | `~=3.5` | 3.5.10-r0 | 3.5.10-r0 |
| `docker-cli` | `~=29` | 29.9.3-r1 | 29.10.2-r0 |
| `ripgrep` | `~=15.1` | 15.1.0-r0 | 16.0.0-r0 (does not) |
| `npm` | `~=11` | 11.12.1-r0 | 12.2.3-r0 (does not) |
| `bash` | `~=5.3` | 5.3.9-r1 | 5.3.9-r2 |
| `ca-certificates-bundle` | none | 20261020-r0 | 20261020-r0 |

All pins still resolve on Alpine 3.24, and Alpine 3.24.4 is the newest 3.24 (endoflife.date). A move to Alpine 3.25 needs new `nodejs`, `git`, `ripgrep` and `npm` pins and the user's `allowed_images` step.

## 7. Dates that could stop a tag before 2027-01-28

Today is 2026-12-23; 2027-01-28 is 36 days away.

| Date | What | Effect on a tag before 2027-01-28 |
|---|---|---|
| 2026-12-23 | the three acceptances SEC-T660-01, SEC-T665-01 (v13.0.0 only; item 43) | **They do not cover v14.0.0.** The release needs T1016's dated statement and the user's new acceptance, with a deadline still ahead at the tag (item 47). 2027-01-28 is still ahead |
| 2027-01-28 | GitLab token renewal and the review of SEC-T660-01 and SEC-T665-01 (ADR-015, item 43); the owner records whether a harness fix exists | A tag after this date needs the user's new decision on both, and the release document must say the review date passed. **The only date before which a tag must come** |
| 2027-01-29 | end of TD-T697-07 (the CWSO bearer token expires) | not shipped; one day after the review date; no effect on a tag before 2027-01-28 |
| 2027-03-19 | SEC-T973-03 (both digests to builds with `libssl3` 3.5.10 or later; fixed date) | after the tag; with F-3's OpenSSL note, the target is now 3.5.11 |
| 2027-04-11 / 2027-04-12 | last passing day / failure of `test_ci_hash_pins.py` (`ci_images_reviewed_on: 2026-12-12`) | after the tag; to be moved at the next image review |
| 2027-11-30 | `WIKI_TOKEN` expires | far after |
| (none) | `--accept` expiry | none exists |
| (none) | pin age | all pins at least 19 days old |

Nothing in the dependency, pin or image scope expires before 2027-01-28.

## 8. Findings and follow-ups (not done here)

| Id (proposed) | Severity | Package or image | Pinned | Evidence | Proposed action |
|---|---|---|---|---|---|
| F-1 | vendor High, CISA KEV; project grade for the Security Engineer | `@playwright/mcp` (browser) | 0.0.83 (Chrome 155.0.8059.12) | CVE-2026-125350, KEV 2026-11-10; section 5.1 | Bump to 0.0.87 through checklist § 1 (including step 6), or the user's recorded decision |
| F-2 | medium, medium, low (repository advisories) | `@modelcontextprotocol/server-memory` | 1.0.0 | GHSA-48j5, -72p8, -8qfg; section 3.2 | `SECURITY:LOW` by applicability, or bump to `>= 2.2.3`; add the repository advisory list to checklist § 1 step 4 |
| F-3 | vendor High (user host) | Docker Engine of the runner hosts | not recorded | GHSA-7cfq-22r6-qp73, 2026-12-21; section 6.3 | User records the version; `>= 29.8.2` is fixed; proposed LOW by applicability |
| F-4 | not rated (changelog) | GitLab Runner | 19.5.3 (last record) | 19.5.4 and 19.5.5 security fixes; section 6.3 | User updates to 19.5.6 and records it (item 44) |
| F-5 | Low (OpenSSL) | both CI images | `libssl3` 3.5.9 | CVE-2026-120664, -95690, fixed 3.5.11; section 6.2 | none now; part of SEC-T973-03 (due 2027-03-19) |
| F-6 | critical vendor, not applicable to 24.x | Node.js 26 below 26.15.1 (users) | n/a | CVE-2026-143945; section 6.2 | optional documentation line for users on Node 26 |
| F-7 | known, unchanged | `toolradar-mcp` | 2.1.0 | no provenance; 2.4.0 has it | candidate only |
| P | known, unchanged | Brave | 2.2.0 | issue #377 open, PR #382 open; section 4 | re-read at the next Brave release |

**Release conditions I would set:** (1) F-1: a decision before the tag (bump or the user's recorded delay). (2) F-2: the Security Engineer's grade in T1021, or the bump. (3) F-3 and F-4: the user's record of Engine and Runner versions in checklist § 5 (item 44). Everything else needs no action for v14.0.0.

## 9. Not checked

- Docker Engine, containerd, GitLab Runner and kernel versions of the user's hosts (no access; section 6.3).
- Google's own Chrome Releases post for the fix version of CVE-2026-125350 (secondary sources only).
- The 1.0.0 source of `server-memory` against the three advisories; the `npm diff` of any candidate; the diff of Brave PR #382.
- Repository advisories of `microsoft/playwright`, `honojs/hono`, `honojs/node-server`, `expressjs/express`, `colinhacks/zod`, `nodejs/undici`, `httpx2`, `toolradar-mcp`.
- `--capath` of the python image stores; the MR pipeline's two CA jobs.
- The full OpenSSL vulnerabilities page beyond its first 100,000 characters (older than 2026-12-01).
