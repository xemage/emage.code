# Security Audit Report: Batch AD, CI image and GitLab MCP pin bumps (T978)

**Created:** 2026-12-12 by the security-engineer (T978, plan-234)
**Reviewed tree:** `agent/devops-engineer/T976` at `cef0898c` (base develop `fe9b8d7a`); diff without generated mirrors and registry (1389 lines), and the worktree files named below.
**Based on:**
- `docs/plans/plan-234-batch-ad-image-and-pin-bumps.md` (Upstream facts, Task Decomposition, Addenda 1 and 2)
- `docs/tasks/task-T978.md`
- `docs/artifacts/security-review-t973-t963-findings-v1.md` (SEC-T973-01 to -03)
- `docs/artifacts/security-review-t904-batch-y-v1.md` (SEC-T904-01; SEC-T904-03 for an observation)
- `docs/artifacts/release-next-audit-v2.md` § 10 (TL-T962-01)
- `docs/artifacts/gitlab-mcp-3-1-2-named-tool-review-v1.md` (T976)
- `docs/artifacts/tracked-debt-register-v46.md` § 3, § 5 (AD, Y), § 6.2 items 19, 35, 50
- The user's words (2026-12-12), verbatim: "AD go"; "Approve (Recommended)"; "3.1.2 (Recommended)"; "Refresh the root in this MR (Recommended)".

**Review mode:** read-only. No file was modified, no `docker` was run, and no secret, `.env` file, user settings file or `tests/golden/held-out/` was opened. The npm tarballs were not unpacked here. **Read here** means a file read, a grep, or one of these public metadata reads made on 2026-12-12:
- `registry.npmjs.org/@zereight%2Fmcp-gitlab/3.1.2`
- `nodejs.org/dist/index.json`
- the README of `@zereight/mcp-gitlab@3.1.2` on unpkg

Anything not traced is marked **(unverified)**.

## Summary
- **Risk Level**: LOW
- **Findings**: 0 CRITICAL, 0 HIGH, 0 MEDIUM, 3 LOW (SEC-T978-01 to -03)
- **Status**: CONDITIONAL_PASS. Merge conditions C1 to C3 are in the VERDICT. C1 is the CA-chain rule of the pin-bump checklist § 3: if either CA-chain job fails, the verdict becomes FAIL.

## 1. SEC-T973-01: `@zereight/mcp-gitlab@3.1.2`

**Pin.** `servers.yaml:75` is `["-y", "@zereight/mcp-gitlab@3.1.2"]`, and the four generated root configs match: `.cline/mcp.json`, `.mcp.json`, `.opencode/opencode.json` and `.vscode/mcp.json` (worktree diff). These tests carry the same pin:
- `APPROVED_NPX_PINS`
- `test_the_launcher_pin_is_unchanged`
- `test_audit_mcp_pins` (the provenance URL and the `list` line)

**Checklist steps (`mcp-pin-bump-checklist.md` § 1).**
- **Registry metadata (read here):** `engines.node` is `>=20.0.0`. `dist.attestations` carries SLSA provenance v1. It was published by GitHub Actions through a trusted publisher. The single maintainer is unchanged. `re2js` is pinned at exactly 2.10.0.
- **Install scripts (read here):** there is no `preinstall`, `install` or `postinstall` key in `scripts`. `prepare` runs only for a git install.
- **Age:** the publication time 2026-12-03T13:47:16Z is T976's reading. That makes the pin 8 to 9 days old on 2026-12-12, over the 7-day minimum (SEC-T860-01).
- **Audit and integrity:** these are recorded by T976 and were not re-run here:
  - audit before the bump: exit 1, GHSA-5xhm-p3jx-2fmc, range `>=2.2.5 <=2.3.6`;
  - audit after: exit 0;
  - `--signatures`: exit 0;
  - the tarball's sha512 equals `dist.integrity`.

  3.1.2 is outside the advisory's range.
- **Log row:** the § 5 log row is present. **Met.**

**Named-tool review.** I checked the T976 artifact's method against the test code in the worktree:
1. `EXPECTED_GITLAB_GRANTS` and `GITLAB_EXPECTED_WRITES` (`test_mcp_package_pins.py:539-606`) are unchanged. No role gains a tool. The only writes are the same ten: `create_issue`, `create_issue_note`, `create_issue_link`, `update_issue`, `create_label`, `update_label`, `create_milestone`, `edit_milestone` (scrum-master, and qa-engineer for the two issue writes), and `create_merge_request` (orchestrator, poc-orchestrator, release-manager).
2. `GITLAB_FORBIDDEN_NAME` gains `update_file_patch|reorder_issue|(create|update)_group_iteration`. It is used with `.search`, so the `_cadence` variants are covered too. The other new tools are already covered by existing alternatives:
   - `delete_group_iteration*` by `delete`;
   - `update_protected_branch` by `protect`;
   - `rebase_merge_request` by `rebase`.
3. `MUTATING_VERBS` gains `rebase` and `reorder`, and `READ_VERBS` gains `help`. Three tests guard the classification:
   - `test_every_verb_of_the_registry_is_classified_read_or_mutating` requires every verb in the 291 names to be classified, with no stale entries;
   - `test_the_forbidden_pattern_covers_every_mutating_tool_except_the_pinned_writes` requires the uncovered set to equal the pinned writes exactly;
   - `test_the_forbidden_pattern_matches_no_granted_name` keeps that check.

   None of these tests was loosened. The added `assertNotEqual` in `test_mutation_an_image_without_digest_is_detected` makes that test stricter.
4. That `help` is a read rests on T976's reading: the server answers it from its own text, with no GitLab call. It is not granted to any role, so a wrong class could only remove a pattern requirement for a name no role holds **(unverified here)**.
5. The snapshot `tests/_baselines/gitlab-mcp-tool-names.json` declares version 3.1.2. The test asserts 291 names, sorted. The 16 added names in the diff match the artifact's list. I did not derive the 291 names again from the tarball **(unverified here)**.

Result: no role holds, or gains, a tool that merges, approves, pushes, writes files, deletes, creates branches, tags or releases, or controls pipelines. **The tests are honest and not weakened.**

**The generated entry under 3.x.**
- The entry sets exactly four keys: `GITLAB_PERSONAL_ACCESS_TOKEN`, `GITLAB_PERSONAL_ACCESS_TOKEN_FILE`, `GITLAB_API_URL` and `GITLAB_PERMISSION_MODE: modify` (`servers.yaml:89-93`).
- None of the five settings removed in 3.0.0 is set.
- The 3.1.2 README (read here) confirms that an active legacy setting stops startup and that empty or false values do not. It also confirms that `modify` blocks the delete tools plus `cancel_pipeline`, `cancel_pipeline_job`, `stop_environment`, `stop_stale_environments`, `unprotect_branch` and `unprotect_tag`.
- The user-facing text matches the README:
  - `PREREQUISITES.md` "Server-side limits" and its "Removed in 3.0.0" paragraph, with the replacements;
  - `docs/wiki/mcp-servers.md`;
  - `docs/wiki/cline-setup.md`;
  - both `AGENTS.md` copies.
- It has one gap: `update_protected_branch` (SEC-T978-01).
- The removed settings must also be a migration item in the next release document. Plan-234 and the T976 artifact already say so.

**Ruling: SEC-T973-01 is fixed** when this MR merges.

## 2. SEC-T973-02 and SEC-T973-03: CI images

**Node image and pins.**
- The default image is `node:24-alpine3.24@sha256:0a86784c21bb…3a89f0`.
- The orchestrator re-read the digest (Addendum 2). The registry facts in the header (Node 24.24.0, Alpine 3.24.4, ca-certificates-bundle 20261020-r0, libssl3 3.5.9-r0) are T976's readings. I did not re-hash them here **(unverified here)**.
- Pinning the Alpine branch in the tag is correct: `24-alpine` has moved to Alpine 3.25, whose `nodejs` 26.15 and `git` 2.56 would break the `nodejs~=24.24` and `git~=2.54` pins.
- The pin is still by digest, so moving the tag changes nothing (A08).
- `unit-tests` installs `nodejs~=24.24`. That resolves only to 24.24.x, so the job cannot fall back to an older 24.x.

**Node floors.** `PREREQUISITES.md` now gives Node 22.24.0, 24.24.0 and 26.15.0. Read here in `nodejs.org/dist/index.json`: all three are dated 2026-12-07, flagged `security: true`, and bundle OpenSSL 3.5.10. The floors are correct, and the stale `@zereight/mcp-gitlab@2.2.5` `>=18.17.0` line was replaced with `3.1.2` `>=20.0.0`.

**Python image.**
- `python:3.12-alpine@sha256:e064671c…` is unchanged in every job.
- The three tag jobs (`release-docs-gate`, `main-develop-drift-gate`, `release`) each set this python image explicitly (read here). The node digest bump therefore does not touch the release-gate runner's `allowed_images`, and no user action is needed.

**Other header facts.**
- The `.gitlab-ci.yml` header and `ci_images_reviewed_on: 2026-12-12` match the checklist § 3 record and its § 5 log row.
- The EOL table now treats Python 3.10 as end of life (`<= (3, 10)`), which is stricter. `EOL_TABLE_DATE` moved together with a real review of the table.

**Rulings.**
- **SEC-T973-02: fixed** on merge, subject to C2. The proof that Node 24.24.0 actually ran is the MR pipeline's `node --version` line in `verify-knowledge-drift` (checklist § 3).
- **SEC-T973-03: partly fixed.** Both pinned images still ship libssl3/libcrypto3 3.5.9-r0. There is no Alpine 3.24 image with 3.5.10 yet, and I accept that reading. The claim that jobs which `apk add 'openssl~=3.5'` "get OpenSSL 3.5.10" has not been shown (SEC-T978-02).
  - **What remains:** move both digests to builds whose own libssl3/libcrypto3 is 3.5.10 or later. That means either an Alpine 3.24 rebuild, or a move to Alpine 3.25 with new `nodejs`/`git` pins. Moving the python digest needs the user's `allowed_images` change on the release-gate runner before the next tag.
  - **Owner:** devops-engineer.
  - **Deadline:** stays **2027-03-19**. The review date is now 2026-12-12, so `test_ci_hash_pins` would not fail until 2027-04-11. The deadline is a fixed date and must not drift with the review date.
  - **Batch:** stays in AD, tracked LOW.

**Items 19, 35 and 50 (register v46 § 6.2).**
- **Item 19** (the digest-bump recipe) applies now, because the node digest moved. The record follows the checklist § 3 method: registry API only, every body hashed, no docker. The proof of the running Node is outstanding (C2).
- **Item 35** (both CA-chain jobs) applies now. The checklist § 3 makes a CA-chain failure a merge block, so both jobs must pass on this MR's pipeline (C1). They must also pass again on the release commit of the next release.
- **Item 50** (pin age) applies. 3.1.2 meets the 7-day rule without an exception, and no young-pin exception existed for gitlab that the bump would void. Re-run `age` at the next release.

## 3. Root refresh in the same MR

The diff changes exactly the five declared root paths: `.cline/mcp.json`, `.mcp.json`, `.opencode/opencode.json`, `.vscode/mcp.json` and `AGENTS.md`.
- Each config changes only the pin line.
- `AGENTS.md` changes only the GitLab grants paragraph, which is identical to the `implementation/AGENTS.md` source.

`tests/_baselines/root-install-drift.json` ends with `"drift": []`. Its two new comments record the declaration and the emptying, with the user's words. No other root path from `.claude/`, `.github/`, `.clinerules/`, `.cline/` or `.opencode/` appears in the diff. I ran no git command myself, so C3 asks the orchestrator to confirm. **Met, subject to C3.**

## 4. SEC-T904-01: the printed `docker` command

The printed command is `tar c ci | env -u DOCKER_HOST docker --context <local context> run --rm -i python:3.12-alpine@sha256:<pinned digest> sh -c '…'`.

**As printed, it cannot reach any host.**
- Bash reads `<local` as an input redirection from a file named `local`, and `context> run` as an output redirection to a file named `run`.
- If `./local` does not exist, bash stops with an error before it starts `docker`.
- If a file named `local` does exist, the command becomes `docker --context context --rm -i …`, and the docker CLI rejects `--rm` as an unknown global flag. The only side effect is an empty file named `run`.

The page's sentence "the command cannot run until you replace the placeholder" therefore holds. The reason is the shell's parsing, not docker's.

**With the placeholder filled in:**
- `env -u DOCKER_HOST` removes the variable that would otherwise turn even the `default` context into the production host. That explanation is correct.
- `--context <name>` overrides `DOCKER_CONTEXT` and the current context.
- The command can reach a remote host only if the named context itself points at one. The page says to check that with `docker context inspect <name>` (Endpoints → docker → Host), and correctly says that `docker context show` prints only a name.
- The claim that Docker's documentation does not say whether `DOCKER_HOST` or `--context` wins is fair, and the command does not rely on either one alone.
- One more point in the safe direction: if `docker context inspect default` is run while `DOCKER_HOST` is still set, it shows the production host, so the reader stops.

All three of T904's remediation points are met: the context is in the printed command, `inspect` is named, and the `DOCKER_HOST` handling is kept. **Ruling: SEC-T904-01 is fixed.** This also satisfies Y's due point, "at the latest before the next image bump", because the fix lands in the same MR as the image bump.

## 5. TL-T962-01: `BRAVE_MCP_ENABLED_TOOLS`

`PREREQUISITES.md` (Core, `BRAVE_API_KEY`) now:
- names the pin `@brave/brave-search-mcp-server@2.2.0`, which matches `servers.yaml:149`;
- names the launch flags `--transport stdio --disabled-tools brave_answers`;
- says that a non-empty `BRAVE_MCP_ENABLED_TOOLS` in the launch environment or in a `.env` of the launch directory stops Brave, that an empty value is harmless, that the refusal fails closed, and not to enable `brave_answers` (SEC-T925-01).

This matches MI-1 and A-01 of `docs/releases/v13.0.0.md`, B-1 of `release-next-audit-v2.md`, and the checklist's "Brave launch flags" paragraph (read here). The version in the Node-floor line changed from 2.1.5 to 2.2.0, and its "no `engines`" reading is T977's **(unverified here)**. **Ruling: TL-T962-01 is fixed.**

## 6. Other OWASP review of the diff

- **A01:** No change to agent sources or grants, so no new tool and no new write. The Opencode built-in agents and the user's own session were already able to reach every GitLab tool (the accepted gap of 2026-10-16). 3.x adds tools to that reachable set. One of them, `update_protected_branch`, is not blocked by `modify` (SEC-T978-01).
- **A05:** `GITLAB_PERMISSION_MODE=modify` is still valid. The token-file handling is unchanged: T976 reports `config-personal-access-token.js` byte-identical to 2.2.5's, and `scripts/check-gitlab-token.py` changes only a docstring.
- **A06:** Node, the GitLab MCP server and the EOL table moved forward. The OpenSSL residue is SEC-T973-03. The Python floor in `PREREQUISITES.md` is out of step with the EOL table (SEC-T978-03).
- **A08:** Images stay pinned by digest. The npm pin has provenance and a matching integrity hash. There is no install script. 3.1.2 adds `safe-redirect-fetch` (credentials are withheld on a redirect to an untrusted host), which is an improvement.
- **A09:** The records are dated and sourced. One claim is not shown (SEC-T978-02).
- **A02, A03, A04, A07, A10:** nothing in the diff bears on them. The 3.1.2 redirect fix narrows A10 exposure for the server's own GitLab calls.

## Findings

### [SEC-T978-01] `update_protected_branch` (new in 3.x) is not blocked by `GITLAB_PERMISSION_MODE=modify`, and the docs do not say so
- **Severity**: SECURITY:LOW
- **Category**: OWASP A01 / A05 (defence in depth, documentation)
- **Location**:
  - `implementation/PREREQUISITES.md` "Server-side limits" (the `GITLAB_PERMISSION_MODE` row);
  - `docs/wiki/mcp-servers.md` "Server-side limit";
  - the `implementation/AGENTS.md` GitLab grants paragraph.
- **Description**: Per the 3.1.2 README (read here), `modify` blocks delete tools and a teardown list that includes `unprotect_branch` and `unprotect_tag`, but not `update_protected_branch`, which 3.0.0 added. In GitLab's API this tool can change the access levels or force-push setting of a protected branch **(GitLab API semantics; the tool's handler was not read here)**. No agent of the seven holds it, and `GITLAB_FORBIDDEN_NAME` covers it. It is reachable, however, by every session without a tool allowlist once its toolset is active: the user's own session, and Opencode's built-in agents and the user's own agents (the accepted gap). It needs a token with Maintainer rights on the project. The docs say `modify` blocks "teardown tools such as `unprotect_branch`", which a reader may take to cover all protection weakening.
- **Impact**: Protection on `main`/`develop` could be weakened through MCP from an unrestricted session if the token has Maintainer rights. A shell holding the same token can already do this through the API (SEC-T660-01), and the recommended token is low-role, which keeps this LOW.
- **Remediation**: Add one sentence to the `GITLAB_PERMISSION_MODE` row (and the wiki line): `modify` does not block `update_protected_branch`, `rebase_merge_request` or `update_file_patch` (all new in 3.x); keep the harness token below Maintainer, or deny those tools with `GITLAB_DENIED_TOOLS_REGEX` (syntax unverified; test it on a scratch project first). Repeat it in the next release document's migration item for 3.x. Owner: technical-writer. Due: the next edit of `PREREQUISITES.md`, and at the latest in the next release document (MI for 3.x).
- **Code Example**:
  ```
  // Before
  `modify` allows create and update, blocks every delete tool and the teardown tools it lists (...)
  // After
  `modify` allows create and update, blocks every delete tool and the teardown tools it lists (...); it does not block
  `update_protected_branch` (new in 3.0.0), which can lower a protected branch's access levels: keep the token below
  Maintainer, or add it to `GITLAB_DENIED_TOOLS_REGEX` (syntax unverified)
  ```

### [SEC-T978-02] The claim that jobs which `apk add 'openssl~=3.5'` get OpenSSL 3.5.10 has not been shown
- **Severity**: SECURITY:LOW
- **Category**: OWASP A06 / A09 (record accuracy)
- **Location**: the `.gitlab-ci.yml` header (the T976 block, "so every job that runs `apk add 'openssl~=3.5'` gets OpenSSL 3.5.10"); `docs/wiki/mcp-pin-bump-checklist.md` § 3 / § 5 row; plan-234 Addendum 2.
- **Description**: `apk add` installs the `openssl` CLI at 3.5.10-r0. Whether it also upgrades the already-installed `libssl3`/`libcrypto3` 3.5.9-r0, which git, libcurl and the CLI load, depends on the package's dependency constraints. Nobody has shown that it does **(unverified)**. If the libraries stay at 3.5.9, the 13 vendor-Low CVEs of SEC-T973-03 still apply in those jobs.
- **Impact**: The record may overstate SEC-T973-03's partial fix. No control is affected.
- **Remediation**: Read the `apk add` lines in the MR pipeline's `unit-tests`, `ca-chain-check-*` or `main-develop-drift-gate` logs, looking for "Upgrading libssl3 (3.5.9-r0 -> 3.5.10-r0)" or its absence. If the libraries are not upgraded, change the sentence to say that only the CLI is 3.5.10 and the libraries stay 3.5.9 until the image moves. Owner: devops-engineer. Due: with the SEC-T973-03 residue (2027-03-19) or the next edit of the header, whichever is first.

### [SEC-T978-03] `PREREQUISITES.md` still requires "Python 3.10+" although this MR treats Python 3.10 as end of life
- **Severity**: SECURITY:LOW
- **Category**: OWASP A06
- **Location**:
  - `implementation/PREREQUISITES.md` § Required ("Python 3.10+") and the verification block (`python3 --version  # ≥ 3.10`);
  - `docs/wiki/mcp-pin-bump-checklist.md` § 2 (`--python-version 3.10` for the MCP-server locks);
  - against this MR's `eol_problems_of` (Python `<= 3.10` is end of life, "3.10 ended in October 2026").
- **Description**: This is pre-existing text, but this diff brings out the conflict. Users are told that an end-of-life interpreter is supported, and the runtime locks resolve for it.
- **Impact**: A target may run the harness scripts and the `security-audit`/`memory` MCP servers on an interpreter that gets no security fixes.
- **Remediation**: Raise the user floor to 3.11, after checking that the scripts and locks work there, or state that 3.10 is end of life and unsupported. At the next lock regeneration (SEC-T676-14), compile with `--python-version 3.11`. Owner: technical-writer (text) and devops-engineer (locks). Due: on trigger, the next edit of `PREREQUISITES.md` § Required or the next lock regeneration; not a release condition.

## Observations (no grade)
- **O-1 (SEC-T904-03):** Its trigger, "the next edit of the `.gitlab-ci.yml` header", fires in this MR, but the id is not fixed. `EOL_TABLE_DATE`'s comment in `tests/functional/test_ci_hash_pins.py` still says "the table in eol_image_problems", while the table lives in `eol_problems_of`, which this MR edits. Fix the comment here (one line) or record in register v47 that the trigger fired and the id carries.
- **O-2:** The review diff contains `tracked-debt-register-v46.md`, plan-233, `task-T975.md` and the T975 ledger row, because its base is `fe9b8d7a` and develop is now `b1ee7412`. Before merging, confirm that the MR diff against current develop holds only the plan-234 changes.
- **O-3:** In the user's main checkout, `.vscode/mcp.json` has uncommitted changes, and this MR changes that file in develop. The user should handle the pull; nothing should stash or overwrite it without asking.
- **O-4:** SEC-T904-01's wording: the placeholder blocks the command because of shell redirection, not because docker refuses it (§ 4). It can stay as it is; optionally say "the shell refuses it until you replace the placeholder".
- **O-5:** The official `node` Alpine image's own `node` binary may carry its bundled OpenSSL (3.5.10 in 24.24.0) and not the system libssl3 **(unverified)**. If confirmed, SEC-T973-03's residue in the default image is limited to the system tools (apk, git, libcurl, the openssl CLI).

## Recommendations
1. Before merging, meet C1 to C3. If a CA-chain job fails, do not merge, and report to the Security Engineer which chains validate (checklist § 3).
2. Record in register v47:
   - SEC-T973-01, SEC-T973-02, SEC-T904-01 and TL-T962-01 as fixed;
   - SEC-T973-03 as partly fixed, tracked LOW in AD, deadline 2027-03-19;
   - SEC-T978-01 to -03 as tracked LOW;
   - O-1.
3. Add a migration item for 3.x to the next release document: the five removed settings and their replacements, and SEC-T978-01's `update_protected_branch` note.
4. At the next release: item 35 on the release commit, item 50 `age`, and the python image move together with the user's `allowed_images` change, if an Alpine 3.24 rebuild with libssl3 3.5.10 has appeared.

## Compliance Checklist
- [x] OWASP Top 10 reviewed
- [x] Authentication secure (token handling unchanged; same loader per T976)
- [x] Authorization enforced (grants unchanged; forbidden pattern stricter; SEC-T978-01 is documentation)
- [x] Input validation complete (no input path changed)
- [x] Secrets management verified (no secret in the diff; entry values are references and one literal mode)
- [x] Dependencies audited (T976 audit before and after; npm metadata and Node releases re-read here)
- [x] Security headers configured (n/a)
- [x] Logging appropriate (records dated and sourced; SEC-T978-02)

## VERDICT: CONDITIONAL_PASS

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 3 | 0 | 3 |

Prior ids ruled in this review:
- SEC-T973-01: fixed.
- SEC-T973-02: fixed, subject to C2.
- SEC-T973-03: partly fixed, stays tracked LOW in AD, deadline 2027-03-19.
- SEC-T904-01: fixed.
- TL-T962-01: fixed.

### Justification
- No CRITICAL or HIGH finding. No Immutable Security Constraint is breached. No required control is omitted or weakened.
- The grants and the forbidden-name test are unchanged or stricter.
- Both images stay pinned by digest. The tag jobs' image and the runner's `allowed_images` are untouched.
- The CA-chain check that the checklist requires for every image bump has not yet been observed for this digest. That is why the verdict is conditional (C1) rather than PASS.
- The three LOW findings are tracked as debt with owners and due points.

### Conditions (if CONDITIONAL_PASS)
- **C1** (item 35, checklist § 3), owner @orchestrator, before merge: on the MR pipeline at the final sha, `ca-chain-check-node` and `ca-chain-check-python` both pass. Every store run must print `compromised chains and certificates validating: 0 of 19; controls validating: 1 of 1` and `RESULT: PASS`, and `--ca-release` must pass. A failure turns this verdict into FAIL.
- **C2** (item 19, SEC-T973-02), owner @orchestrator, before merge: `verify-knowledge-drift` prints `node --version` = `v24.24.0`, and `unit-tests` is green (its `nodejs~=24.24` resolves).
- **C3** (root refresh), owner @orchestrator, before merge:
  - the suite and both drift gates are green at the final sha;
  - `--print-drift` prints `[]`;
  - `git diff --name-only <develop>..<final sha>` limited to the root projection paths lists only `.cline/mcp.json`, `.mcp.json`, `.opencode/opencode.json`, `.vscode/mcp.json` and `AGENTS.md`;
  - O-2 is checked.
- SEC-T978-01: owner=@technical-writer, remediation=the `modify` / `update_protected_branch` sentence plus a release migration note, deadline=the next `PREREQUISITES.md` edit and at the latest the next release document.
- SEC-T978-02: owner=@devops-engineer, remediation=read the apk upgrade lines and correct the header and checklist sentence if needed, deadline=2027-03-19 or the next header edit, whichever is first.
- SEC-T978-03: owner=@technical-writer with @devops-engineer, remediation=a Python floor of 3.11 or an EOL statement, and a 3.11 lock target, deadline=on trigger (the next `PREREQUISITES.md` § Required edit or the next lock regeneration).
- SEC-T973-03 (residue): owner=@devops-engineer, remediation=both digests to builds with libssl3/libcrypto3 3.5.10 or later (the python move needs the user's `allowed_images` change), deadline=2027-03-19 (fixed; it does not move with `ci_images_reviewed_on`).

### Blockers (if FAIL)
- None. If C1 fails: blocker `T978-B1`, a CA-chain job failing on the new node digest, severity=critical, affected_assets=[`.gitlab-ci.yml` default image, the MR], escalation=orchestrator, then the user.

### OWASP Coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 1 (SEC-T978-01) |
| A02: Cryptographic Failures | Yes | 0 |
| A03: Injection | Yes | 0 |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 0 new (SEC-T978-01 also; SEC-T904-01 fixed) |
| A06: Vulnerable Components | Yes | 2 (SEC-T978-02, SEC-T978-03); SEC-T973-03 residue |
| A07: Auth Failures | Yes | 0 |
| A08: Data Integrity Failures | Yes | 0 |
| A09: Logging & Monitoring | Yes | 0 new (SEC-T978-02 also) |
| A10: SSRF | Yes | 0 |

## Orchestrator's addendum (2026-12-12)

Extracted verbatim from the T978 report and committed by the orchestrator. O-2 checked: the branch is based on develop `b1ee7412` (register v46 merged), so the MR diff against develop holds only plan-234 changes; the review patch's base `fe9b8d7a` was the orchestrator's error in the brief. C1 to C3 are checked on the MR pipeline before the merge and recorded in plan-234.
