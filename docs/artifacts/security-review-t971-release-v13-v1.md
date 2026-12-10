# Artifact: security-review-t971-release-v13-v1.md

> Immutable once produced; revisions bump `<N>`.

# Security Review T971: release-level security re-check, v13.0.0

## Metadata

- **Date:** 2026-12-10
- **Reviewer:** security-engineer. The review was read-only: no shell, no write tool, no GitLab call, no token use, no job log.
- **Task:** T971 (plan-232 § Task Decomposition item 10, wave 3; Addendum 10).
- **Release:** v13.0.0 (MAJOR), branch `release/v13.0.0`, head `b9d3cdfc` per the dispatch.
- **The user's words, verbatim, as recorded in the brief and in plan-232:** "release preparation go"; "Approve (Recommended)"; "Yes, probe first (Recommended)"; "v13.0.0, MAJOR (Recommended)" (2026-12-10); "Accept for v13.0.0 (Recommended)" (SEC-T660-01 and SEC-T665-01, 2026-12-10).
- **Where I read:**
  - **Direct reads in the release worktree** `/home/emage/Code/emage/worktrees/agent-tech-lead-T970` (head `b9d3cdfc`):
    - `docs/tasks/task-T971.md`;
    - `docs/plans/plan-232-next-release.md`, all of it (Addenda 1 to 10);
    - `docs/releases/v13.0.0.md`, all of it;
    - `docs/artifacts/security-confirmation-t974-sec-t660-t665-v1.md`, all of it;
    - `docs/decisions/ADR-017-medium-acceptance-record-provenance.md:54-143` (Decision, R1 to R5);
    - `docs/decisions/ADR-016-security-engineer-confirmation-as-validity-condition.md:60-89` (conditions 1 to 4, O-A to O-D);
    - `implementation/knowledge/mcp/servers.yaml:68-162` (`gitlab`, `brave`);
    - `scripts/install.sh:1575-1774`;
    - `scripts/authoring-only-paths.py`, all of it;
    - `scripts/check-git-ca-pin.sh`, all of it;
    - `scripts/publish-release.py:715-794`;
    - `implementation/runtime/memory/context_retriever_mcp_server/server.py:100-153`;
    - `implementation/runtime/memory/context_retriever.py:104-183`;
    - `.gitlab-ci.yml:20-29` and `:236-259`;
    - `.opencode/agents/scrum-master.md:1-60`;
    - `docs/artifacts/security-review-t877-release-v12-v1.md:1-45`, the model for this review.
  - **Searches with `grep_content`** ran on the main checkout at develop `1cfdf154`. Per the dispatch, that tree equals the release head apart from the version markers, `docs/releases/v13.0.0.md`, the T974 artifact, and the `docs/plans` and `docs/tasks` files. The tool does not search hidden directories. The searches covered:
    - `validation-gates` § Verdict Rules and § Release Gate inputs (`SKILL.md:62-121`);
    - `release-manager.md:43` and `:183`;
    - register v45 (SEC-T959-01, batch AB, § 6);
    - T962 (`release-next-audit-v2.md`; batch AB, item 49, permission maps);
    - T963 (`mcp-pin-audit-next-v2.md`; summary, Brave #377, CA table);
    - T973 (findings, verdict, conditions);
    - T959 (SEC-T959-01);
    - the `tools:` frontmatter of `implementation/knowledge/agents/*.md`;
    - `.gitlab-ci.yml`, for the TLS flags, `allow_failure` and runner tags;
    - the TLS code of the release and wiki scripts;
    - a secret-pattern scan of `implementation/`, `scripts/`, `docs/` and `ci/`.
- **Read in part:** T964 only as T974 and plan-232 Addendum 2 cite it; T974 says it relies on T964, and I rely on T974.
- **Facts from records, not checked by this review:**
  - T962's history diff `v12.0.0..3fbe4c0b`: no Opencode permission map changed; the two `permission` hits in the `sync.mjs` diff are a comment.
  - The orchestrator's `git diff --name-only 1cfdf154 a2c9a733` (T974 addendum).
  - Addendum 10: T966 changed only the version markers; T967 is the release document.
  - T963's command results; T969's suites.
- **Not run by me:**
  - `npm audit`, `pip-audit`, `audit-mcp-pins.py`, `verify-release-docs.py` and the test suites;
  - `git log` or `git diff` of any range;
  - a `poc-security-audit` secret scan (I have no such tool in this session).
- **Not opened:** `tests/golden/held-out/`, secrets, credential and token files, `.env*`, and the user's `.claude/settings*.json` and `.vscode/*.json`.

## 1. Scope

1. The security of the delta `v12.0.0..release/v13.0.0`:
   - the Brave pin;
   - the installer and generator refusals;
   - the release tooling;
   - CI CA pinning;
   - `context-retriever`.

   Read from the source at the head, and from T962, T963, T973, T964 and T974.
2. The security claims of `docs/releases/v13.0.0.md`.
3. The SEC-T660-01 and SEC-T665-01 Conditions lines, checked against ADR-011, ADR-016 and ADR-017 R1 to R5.
4. That SEC-T973-01 to -03 are listed as tracked LOW.
5. Batch AB's release check (register item 49).
6. That no secret was added.

I made no history diff, so "no control weakened" rests on the source read at the head, the records, and the spot checks below **(unverified as history)**.

## 2. The delta since v12.0.0

### 2.1 Brave 2.2.0 with `brave_answers` disabled (B-1; SEC-T925-02)

- `servers.yaml:149`: `["-y", "@brave/brave-search-mcp-server@2.2.0", "--transport", "stdio", "--disabled-tools", "brave_answers"]`.
- The variadic option is last, so it takes exactly one name. `--transport stdio` still pins the transport against `BRAVE_MCP_TRANSPORT` (comment `:139-148`).
- `BRAVE_API_KEY` is `secret: true` (`:151`).
- `denyUnlessGranted: false` (`:136`) is the user's decision of 2026-10-16. It is unchanged.
- The `BRAVE_MCP_ENABLED_TOOLS` refusal fails closed (Brave does not start). That is an availability effect, not a security weakening.
- SEC-T925-01 holds only while the tool stays disabled. Brave #377 and PR #382 are still open (T963 § 5, read 2026-12-09). The document says both (MI-1, K-48).
- **No finding.**

### 2.2 Installer refusals (B-2, B-3; SEC-T725-01/-02/-03, SEC-T762-05, SEC-T938-01)

- `install.sh:1764-1769` runs `verify_platform_maps`, `verify_authoring_only_lists`, `guard_managed_paths`, `guard_authoring_marker`, `guard_stale_swap_siblings` and `validate_existing_mcp_configs`. All run before the first `mkdir -p "$TARGET"` (`:1772`). So "writes nothing" holds in every mode, `--dry-run` included.
- `guard_authoring_marker` (`:1581-1593`) refuses a link, existing or dangling (`-L`), on each component of the marker path.
- `authoring-only-paths.py` fails closed. It exits 1 with nothing on stdout when any of these is true:
  - the manifest is missing or not a JSON object;
  - `authoringOnly` or `files` is missing or not a list of strings;
  - the `platform` name is not plain;
  - `platforms/<p>.json` does not name the tree as its `outputDir`;
  - an entry is not plain (the `SAFE` regex; `.` or `..`), is not in `files`, is not directly in the commands directory, or has any component that is a kept name.
- It runs under `python3 -I`. A missing `python3` also fails closed (`|| exit 1`).
- `withhold_authoring_only` (`:1661-1681`) compares directories with `-ef`, so nothing is removed from the source mirror on a bind mount. It calls `refuse_unsafe_path` before each `rm -f --`.
- **No finding.** K-14 (the Python merge scripts check only the final component) is carried and unchanged.

### 2.3 Generator refusals (B-4; SEC-T722-01/-03/-05, TL-T819-04)

- I did not re-read `sync.mjs`. Its refusals are fail-closed hardening, and they add input checks.
- T962 § 2 records that the only `permission` hits in the `sync.mjs` diff are a comment. So the Opencode permission generation did not change.
- **No finding** (relies on T962 and its reviews).

### 2.4 Release tooling and CI CA pinning (B-9; batches V and X)

- `publish-release.py:737-766`:
  - the TLS context uses `PROTOCOL_TLS_CLIENT`, `CERT_REQUIRED` and `check_hostname=True`, and loads only `--git-ca-file` (no default paths);
  - redirects are refused;
  - the opener is `_UnconfiguredOpener` until it is built from the validated file, so there is no fallback to a default context;
  - `refuse_openssl_config_env` refuses `OPENSSL_CONF` and `OPENSSL_CONF_INCLUDE`, even empty, and names only the variable.
  - `VERIFY_X509_PARTIAL_CHAIN` lets a certificate inside the pinned file anchor the chain. That is deliberate and documented (plan-206), and acceptable because the file is the runner's pinned CA file.
- `sync-wiki.py:208-225` does the same, with `--expected-host`, and requires it in CI.
- `.gitlab-ci.yml:419`: the release job passes `--expected-host gitlab.com` and `--git-ca-file "${CI_SERVER_TLS_CA_FILE}"`, with `JOB-TOKEN`.
- `.gitlab-ci.yml:298`: wiki-sync passes `--ca-file` and `--expected-host gitlab.com`. Its comment at `:292` records that it is no longer `allow_failure`.
- The two remaining `allow_failure: true` (`:82`, `:256`) are advisory jobs; `:256` is `main-develop-drift-check` on `develop` pushes. The tag-time `main-develop-drift-gate` is not among them.
- The three tag jobs carry `tags: ["release-gate"]` (`:309`, `:345`, `:397`).
- `check-git-ca-pin.sh` runs before every pinned fetch (`:146`, `:252`, `:381`). It fails closed on any of these:
  - an empty or irregular CA file, or a non-empty CA directory;
  - a non-https URL or one with userinfo;
  - a URL-specific `sslCAInfo` or `sslCAPath` that outranks or differs from the pin;
  - any of the six `GIT_SSL_*` variables being set (tested by name only);
  - any `sslVerify` that is not literally `true` (stricter than git's boolean parsing).

  Its messages print no path, URL or value.
- The document's claim "no image digest moved; `ci_images_reviewed_on: 2026-11-19`" matches `.gitlab-ci.yml:25`.
- **No finding.** The tag-job lines have not yet run in a `v*` tag pipeline. The document says so (K-36), and the five observation words go to the probe and the real tag pipelines (batch X, item 52 point 18.1).

### 2.5 `context-retriever` (B-5; SEC-T722-04, SEC-T835-03)

- `server.py:139-145` catches `RemoteResolutionError` and prints one line with the already-redacted message, then exits 2.
- `_redacted` (`context_retriever.py:110-120`):
  - replaces userinfo with `***@`;
  - drops the query and fragment, falling back to scheme plus `***` when a `?` or `#` comes before the last `@`;
  - truncates to 200 characters.
- `derive_project_id` (`:147-173`):
  - runs `git -C <root> remote get-url origin` as an argv list with a timeout;
  - captures bytes and decodes only stdout, strictly as UTF-8;
  - its error messages print the workspace path, never git's stderr.
- The dot-segment and `@`-in-path refusals are in place (`:139-143`).
- **No finding.**

### 2.6 Shipped knowledge text (B-7, B-8; ADR-017)

- `validation-gates` `SKILL.md:70` carries R1 (both sentences) and R2 (both sentences); `:121` carries R4.
- `release-manager.md:43` carries R5, and `:183` carries R3 with both insertions.
- Each is the ADR's text. Nothing was loosened: fail closed, one release only, and "an acceptance never covers …" all stand.
- **No finding.** SEC-T959-01 (LOW, batch R) is the known residue; its interim measure is a condition below.

### 2.7 Dependencies and images (T963, T973)

- `audit --audit-level high --signatures` with no `--accept` exits 0. No `--accept` entry exists, so none can be expired or void. `age` exits 0. `pip-audit` is clean on every lock.
- The CA jobs pass on both pinned images.
- T973 graded all three of T963's findings `SECURITY:LOW` (SEC-T973-01 to -03). I agree with those grades, based on T973's reasoning (not re-derived).
- **No HIGH:** ADR-011 does not block.

## 3. The release document's security claims

Checked against the source and the records above:

| Claim (location) | Result |
|---|---|
| Brave 2.2.0, `--transport stdio --disabled-tools brave_answers` (MI-1, F-01; `servers.yaml:149`) | Matches. |
| `BRAVE_MCP_ENABLED_TOOLS` refusal fails closed; "do not enable `brave_answers`; SEC-T925-01 holds only while it is disabled" (MI-1, K-48) | Matches T925/T963. |
| Installer exits 1, writes nothing, in every mode (A-02, A-03, MI-2; `install.sh:1581`, `:1630`, `:1647`, `:1765`, `:1767`) | Matches; line numbers exact. |
| Bind-mount withholding skips with a `note:` (MI-3; `:1661`) | Matches. |
| `context-retriever` exits 2 with one redacted line; remote read as bytes (A-05, MI-5; `server.py:141-145`) | Matches. |
| CA-file trust, `--expected-host gitlab.com`, `OPENSSL_CONF` and URL-specific TLS key refusals, `check-git-ca-pin.sh` new, `wiki-sync` not `allow_failure` (MI-9) | Matches (§ 2.4). "`audit-mcp-pins.py` refuses a future publication time" **not re-read**. |
| ADR-017 record duties in the shipped text, "Nothing was loosened" (MI-7, X-07) | Matches (§ 2.6). |
| "No Opencode permission map changed since v12.0.0" (MI-8, K-16, Rollback step 4) | Consistent with T962 § 2, T974's addendum and my spot checks (§ 6). Not diffed by me. |
| K-17: no npm advisory at or above high, no `--accept`, `pip-audit` clean | Matches T963. |
| K-44 to K-46: SEC-T973-01 to -03, `SECURITY:LOW`, tracked, owner devops-engineer | Listed. Deadlines re-based from "after v12.1.0" to "after v13.0.0" without saying so (SEC-T971-01). |
| K-18: "No open or tracked id is above LOW; the MEDIUM that ships is under Accepted for v13.0.0 only" | Matches register v45 § 5 plus the new ids. |
| K-24, K-42, K-23, K-20: token at rest, Opencode denies are defence in depth, built-in agents uncovered, live checks open | Honest disclosure; carried. |
| K-32: the probe tag must be deleted before `v13.0.0` is pushed | Correct and necessary (QA-T818-04 open). |
| K-36: the tag-job lines have not run in a `v*` tag pipeline | Correct. |

The document makes no security claim the source contradicts, and it marks unverified items as such.

## 4. SEC-T660-01 and SEC-T665-01: the Conditions lines

Checked against ADR-011, ADR-016 conditions 1 to 4 with O-A to O-D, and ADR-017 R1 to R5 as applied in `validation-gates` § Verdict Rules (`SKILL.md:70`, `:121`) and `release-manager.md:43`, `:183`:

| Requirement | SEC-T660-01 | SEC-T665-01 |
|---|---|---|
| User's words verbatim, with the date (R1) | "Accept for v13.0.0 (Recommended)", 2026-12-10. Matches Addendum 9. | Same. Matches Addendum 9. |
| Finding id and grade, stated per finding (R1; SEC-T959-01 interim, item 54 point 2) | `SEC-T660-01`, `grade=SECURITY:MEDIUM`, on its own line. Addendum 9 has one row per finding. | `SEC-T665-01`, `grade=SECURITY:MEDIUM`, on its own line. |
| Release version asked about (R1) | `release=v13.0.0`; the question says v13.0.0, and that the v12.1.0 acceptance does not cover it. | Same. |
| Plan as shown (owner, fix, deadline) | Owner the user (isolation) and devops-engineer (documentation), current owner unchanged; fix none possible in the harness; deadline the review on 2027-01-28. Matches the Addendum 8 question. | Same, with encrypted or disabled swap and hibernation. Matches. |
| Cited section, commit, question date (R1, R3 insertion 1) | "plan-232 Addendum 8, recorded in commit `517af016` on `release/v13.0.0`, question put on 2026-12-10", with § Question for v13.0.0: SEC-T660-01. | Same, with § Question for v13.0.0: SEC-T665-01. |
| ADR-016 conditions 1 to 3: outside closer, plain "no harness fix", review date | Present. | Present. |
| ADR-016 condition 4 with O-B and O-C, ADR-017 R2: dated statement made for this release before the user is asked | T974, 2026-12-10, "made for v13.0.0 before this question". T974 names v13.0.0, so it is "made for" v13.0.0 (R2 (b)). T964 (v12.1.0) and T871 (v12.0.0) are earlier reviews, confirmed through T974. | Same. |
| R3 insertion 2: confirming review's artifact and date, and the dated statement with its date | T871 `…t871…`, 2026-11-19; T974 `…t974…`, 2026-12-10; T964 as intermediate. | Same. The swap and hibernation clause is traced to T974 § SEC-T665-01 (TL-T821-01). |
| O-A: the question cites the review | The Addendum 8 question cites T974, T964 and T871 by name and date. | Same. |
| Deadline still ahead; passed-deadline statement | 2027-01-28, ahead on 2026-12-10. "No plan deadline … has passed since v11.0.0", with the v8.0.0 history kept (ADR-015 Rule 2). | 2027-01-28; "no passed deadline applies". |
| ADR-011: one release only; not CRITICAL or HIGH; no Immutable Constraint breach; no weakened required control | Covers v13.0.0 only; MEDIUM. Addenda 2 and 3 (v12.1.0) are history and not cited. | Same. |

**Result:** both lines are in the form the rules require.

The acceptance holds only after the top-level session's recorded verification compares the record with Addendum 8, fail closed (R1, item 54 points 1 and 2). That is not this review's job, and I could not do it from git:
- I did not check that `517af016` is an ancestor of `b9d3cdfc`;
- I did not check that Addendum 8's text at the head is the same as at `517af016`.

What I did check: Addendum 8's text at the head matches the document's record in words, version, plan, id, grade and date.

**One point about order:** Addendum 8 cites T974 by name and date, so T974 existed when the question was recorded. I could not check the commit order **(unverified)**.

## 5. SEC-T973-01 to -03

Listed under "Tracked `SECURITY:LOW` findings new in this release" as K-44, K-45 and K-46. Each has its grade, OWASP category, owner (devops-engineer), remediation and deadline, and none blocks (ADR-011). K-18 names them for the next register. **Met.**

## 6. Batch AB release check (register item 49)

- **Trigger:** the next change to the Opencode permission generator or its docs, or the next `mcp-agent-denials-evidence` run.
  - T962 § 2 and § 6: not met in `v12.0.0..3fbe4c0b`; no evidence run.
  - T974's orchestrator addendum: `1cfdf154..a2c9a733` touches no code, `servers.yaml`, `PREREQUISITES.md` or agent file.
  - Addendum 10: `a2c9a733..b9d3cdfc` holds T966 (markers) and T967 (the document).
- **My spot checks at the head:**
  - 15 source agents hold `execute` (frontmatter `tools:` grep): orchestrator, poc-orchestrator, release-manager, qa-engineer, devops-engineer, poc-devops-engineer, backend-developer, frontend-developer, database-engineer, integration-agent, scaffolding-agent, tech-lead, feasibility-agent, data-mockup-agent, poc-qa-engineer. This is the same as T871, T964 and T974.
  - `.opencode/agents/scrum-master.md:4-54` reads as T974 recorded:
    - `gitlab_*: deny` before the named allows;
    - `bash: deny` (`:45`) and `task: deny` (`:47`);
    - the four `read` denies for `gitlab-mcp` (`:48-52`);
    - `external_directory` `"*/gitlab-mcp/*": deny` (`:53-54`).
- **Result:** nothing changed the Opencode permission maps in the range, as far as the records and these checks show. Item 49's scope (a) to (d) and its counts stand, so the Conditions lines' scope is correct. The other 12 non-`execute` agent files and the history were not read by me **(unverified as history)**.

## 7. Secrets

- I ran a pattern scan (GitLab, Anthropic, GitHub and Hugging Face tokens, AWS keys, private-key headers, JWTs) over `implementation/`, `scripts/`, `docs/` and `ci/`, plus a keyword scan of `.gitlab-ci.yml` and `ci/`. It found only two known placeholders:
  - `docs/checkpoints/checkpoint-003-tests.md:47` (`glpat-xxxxxxxxxxxxxxxxxxxx`);
  - `docs/artifacts/security-review-t686-release-job-token-v1.md:35` (`glpat-FAKE-not-a-real-token`).
- The new code reads tokens only from named environment variables (`--token-env CI_JOB_TOKEN`), and `ApiCredential` never shows the value.
- The `brave` and `gitlab` entries take secrets by `fromEnv`, with `secret: true` or an empty default.
- Hidden directories and `tests/` were not scanned (`tests/golden/held-out/` never opened). No range diff was made.
- **No secret found.**

## 8. Findings

### SEC-T971-01: T973's remediation deadlines name v12.1.0; the release document re-bases them to v13.0.0 without saying so

- **Severity:** SECURITY:LOW
- **Category:** OWASP A09 (record of tracked security debt); A06 for the underlying items
- **Location:**
  - `docs/artifacts/security-review-t973-t963-findings-v1.md:98`, `:162-164` ("the next sprint after v12.1.0");
  - `docs/releases/v13.0.0.md:186-188` (K-44 to K-46, "the first plan after v13.0.0").
- **Description:** T973 was written before the version changed (plan-232 Addendum 7), so its routes and deadlines name v12.1.0. That version was never tagged. The release document restates them as "after v13.0.0". The meaning is the same, but neither the document nor a record says that the due point was re-based. The register has no entry for these ids yet (K-18: "for the next one").
- **Impact:** a reader of T973 alone could read the due point as already passed, or as tied to a release that will never exist. That makes a missed deadline harder to spot. No security control is affected.
- **Remediation:** the next tracked-debt register records SEC-T973-01 to -03 with their deadlines against v13.0.0: the first plan after v13.0.0; for -02 and -03 no later than 2027-03-19. It should note that T973's "after v12.1.0" means the release now named v13.0.0 (plan-232 Addendum 7).
- **Code example:**
  ```
  // Before (T973 :163)
  Deadline: the next sprint after v12.1.0, and no later than 2027-03-19
  // After (next register row)
  Deadline: the first plan after v13.0.0 (T973's "v12.1.0", renamed by plan-232 Addendum 7), no later than 2027-03-19
  ```
- **Owner:** tech-lead (next register). Tracked as technical debt.

No other finding. I raise none of the following:
- SEC-T660-01 and SEC-T665-01: existing, accepted, graded `SECURITY:MEDIUM`, unchanged (T974).
- SEC-T959-01: LOW, tracked in batch R.
- SEC-T973-01 to -03: LOW.

## 9. Recommendations

1. The top-level session's recorded verification before the first publishing step (R1; item 54 points 1 and 2) compares the verdict's record for SEC-T660-01 and SEC-T665-01, each separately, against plan-232 Addendum 8 as committed in `517af016`:
   - the user's words, the version, the plan, the id, the grade and the question date;
   - also that `517af016` is an ancestor of the release tip, and that Addendum 8 at the tip is the same as at `517af016`.

   On a mismatch it fails closed.
2. Tag v13.0.0 before 2027-01-28. Otherwise the acceptance needs the user's new decision.
3. Delete `v13.0.0-gate.1` on the remote and locally before pushing `v13.0.0` (K-32). Confirm all three tag jobs on runner #59129270 and record the five observation words (K-36).
4. The next register records SEC-T971-01, SEC-T973-01 to -03 (re-based to v13.0.0), TL-T962-01 and TL-T962-02.
5. Keep `brave_answers` disabled. Re-read Brave #377 and PR #382 at the next Brave release (batch P).

## Compliance Checklist

- [x] OWASP Top 10 reviewed (delta scope)
- [x] Authentication secure: token handling unchanged; SEC-T660-01 and SEC-T665-01 accepted for v13.0.0
- [x] Authorization enforced: Opencode maps unchanged (item 49 spot checks)
- [x] Input validation complete: installer, generator and context-retriever refusals fail closed
- [x] Secrets management verified (pattern scan; no range diff)
- [x] Dependencies audited (T963, T973; not re-run)
- [x] Security headers configured: n/a (no HTTP server in the delta); TLS client pinning verified
- [x] Logging appropriate: messages redact remote userinfo and name no CA path, URL, key or value

## Gate Verdict

**Gate:** security
**Verdict:** CONDITIONAL_PASS
**Executor:** security-engineer (T971)
**Issued for:** `release/v13.0.0` at `b9d3cdfc`

## VERDICT: CONDITIONAL_PASS

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 2 (SEC-T660-01, SEC-T665-01; carried, not new) | 0 | 2, accepted by the user for v13.0.0 only |
| LOW | 1 new (SEC-T971-01); plus SEC-T973-01 to -03 graded in T973 | 0 | 4, tracked |

### Justification
- The delta since v12.0.0 adds fail-closed refusals and narrower TLS trust, and keeps Brave's new tool disabled (§ 2). No control was omitted, removed, disabled or weakened in the code read. No Immutable Security Constraint is breached, and no secret was found (§ 7).
- No CRITICAL or HIGH exists.
- Two `SECURITY:MEDIUM` findings, SEC-T660-01 and SEC-T665-01, ship. The user accepted each for v13.0.0 on a question recorded in plan-232 Addendum 8 (`517af016`, 2026-12-10), after T974's dated statement made for v13.0.0. The Conditions lines meet ADR-011, ADR-016 and ADR-017 R1 to R5 (§ 4).
- An accepted MEDIUM allows CONDITIONAL_PASS at best (`validation-gates` § Verdict Rules). The acceptance holds only after the top-level session's fail-closed comparison.
- SEC-T971-01 is LOW and tracked.

### Conditions (CONDITIONAL_PASS)
- SEC-T660-01: risk_accepted_by=@user, "Accept for v13.0.0 (Recommended)", 2026-12-10; grade=SECURITY:MEDIUM; release=v13.0.0; owner=the user (isolation) and @devops-engineer (documentation); fix=none possible in the harness (T871, 2026-11-19; T974, 2026-12-10); cited section=plan-232 Addendum 8, commit `517af016`, question put on 2026-12-10; deadline=the review on 2027-01-28. Valid only after the top-level session's recorded comparison with Addendum 8 (R1; item 54 points 1 and 2), fail closed, and only if v13.0.0 is tagged before 2027-01-28.
- SEC-T665-01: as SEC-T660-01, with the swap and hibernation part (T974 § SEC-T665-01); cited section=plan-232 Addendum 8, § Question for v13.0.0: SEC-T665-01, commit `517af016`, 2026-12-10; deadline=the review on 2027-01-28. Same validity condition.
- SEC-T971-01: owner=@tech-lead; remediation=record SEC-T973-01 to -03 with deadlines re-based to v13.0.0 in the next register; deadline=the next register after v13.0.0. LOW: tracked as technical debt.
- SEC-T973-01 to -03: owner=@devops-engineer; remediation as T973; deadline=the first plan after v13.0.0, and no later than 2027-03-19 for -02 and -03. LOW: tracked.

### Blockers (if FAIL)
- None.

### OWASP Coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 0 new (item 49 unchanged; SEC-T660-01 accepted; SEC-T973-01 LOW) |
| A02: Cryptographic Failures | Yes | 0 (CA-file-only TLS, hostname check, `OPENSSL_CONF` refusal) |
| A03: Injection | Yes | 0 (argv-only `git`; installer path checks) |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 0 (`brave_answers` disabled; `allow_failure` only on advisory jobs) |
| A06: Vulnerable Components | Yes | 0 new (SEC-T973-02, -03 LOW via T973) |
| A07: Auth Failures | Yes | 0 new (SEC-T665-01 accepted) |
| A08: Data Integrity Failures | Yes | 0 (signatures verified, T963; git CA pin; tag jobs on `release-gate`) |
| A09: Logging & Monitoring | Yes | 1 (SEC-T971-01, LOW) |
| A10: SSRF | Yes | 0 (expected-host pin; redirects refused) |

## Blockers

None.

## Orchestrator's addendum (2026-12-10)

The two points the reviewer could not check from git, checked by the orchestrator at `release/v13.0.0` `b9d3cdfc`: `git merge-base --is-ancestor 517af016 b9d3cdfc` succeeds, and the text of plan-232 Addendum 8 (from its heading to the Addendum 9 heading) is byte-identical at `517af016` and at `b9d3cdfc`. T974's artifact was committed in `517af016` together with Addendum 8, which cites it; the question was asked after that commit was pushed. This is not the recorded verification before the first publishing step (R1; item 54); that comparison is repeated against the verdict's record at T972.
