# Artifact: tech-lead-release-v13-v1.md

> Immutable once produced; a revision is `tech-lead-release-v13-v2.md`.

## Metadata

- **Executor**: tech-lead, read-only review mode. No source, release document or ledger file was changed; only this file was written. Worktree branch `agent/tech-lead/T970`.
- **Gate**: code review by area (T970, plan-232 § Task Decomposition item 9), the `validation-gates` Implementation gate for the release. **Date**: 2026-12-10.
- **Target**: `release/v13.0.0` at `b9d3cdfc`; range `v12.0.0..b9d3cdfc` (311 files, +24766 / -547). Code and tooling outside `docs/`, `tests/` and the mirrors: 22 files (+1861 / -239).
- **Based on**: `docs/tasks/task-T970.md`; `docs/plans/plan-232-next-release.md` (item 9; Addenda 1 to 10); `docs/releases/v13.0.0.md` (T967, `42222296`); `docs/artifacts/release-next-audit-v2.md` (T962: § 2 B-1 to B-9, § 3, § 4 MI-1 to MI-9, § 6 batch Q routes, § 9 the 11 points, § 10); `docs/artifacts/tracked-debt-register-v45.md` (header counts); `docs/artifacts/tech-lead-release-v12-v1.md` (shape); `.claude/rules/coding-standards.md`.
- **The user's words** (verbatim): "release preparation go"; "Approve (Recommended)"; "Yes, probe first (Recommended)"; "v13.0.0, MAJOR (Recommended)" (2026-12-10); "Accept for v13.0.0 (Recommended)" (SEC-T660-01 and SEC-T665-01, 2026-12-10).
- **Decision IDs referenced**: ADR-011, ADR-015, ADR-016, ADR-017.
- **Basis marker**: **(V)** read or run here. **(read)** read, not run. **(unverified)** neither.

## Verdict: CONDITIONAL_PASS

No blocker. Areas 1 to 6 pass on the code. Every B and A entry of the document matches the code, with one overstatement (TL-T970-02). The release document passes on one condition, as at v12.0.0: K-36, K-32 and the Migration Guide's T969 sentence were written before the probe tag (T968) and the QA gate (T969) ran, and must carry their results before T972 issues the verdict (TL-T970-01). The other findings are LOW. No finding is a security finding above LOW.

## What was run

- `node implementation/scripts/sync.mjs --root implementation --check`: "OK - no drift across 314 files." **(V)**
- `python3 implementation/scripts/generate-registry.py --check`: "registry is up to date". **(V)**
- `python3 scripts/check-version-consistency.py`: PASS, canonical v13.0.0. **(V)**
- `python3 scripts/verify-release-docs.py --tag v13.0.0`: exactly the 16 pending verdict lines (5 Gate Verdicts, 11 RELEASE VERDICT), nothing else. **(V)**
- `python3 implementation/scripts/check-maturity.py`: commands 14 + 5, instructions 4 + 2, skills 7 + 20 pass, 0 fail; with 28 agents, 80 components, as K-1. **(V)**
- `python3 -m unittest` over `test_context_retriever`, `test_context_retriever_mcp_server`, `test_install_command_audience`, `test_install_robustness`, `test_install_removed_platform_v11`, `test_mcp_agent_denials`, `test_mcp_package_pins`, `test_merge_mcp_json_guards`, `test_sync_inline_array`, `test_sync_symlink_hop_limit`, `test_pin_bump_checklist` and `test_ci_hash_pins`: 647 tests, OK (411 s) **(V)**
- A function-size scan (Python `ast`, compared with `v12.0.0`) of the nine changed Python files, and a brace scan of `sync.mjs`. **(V)**
- `git` checks: 51 first-parent merges in `v12.0.0..3fbe4c0b`, MRs `!708` and `!710` to `!759`; job names and image digests of `.gitlab-ci.yml` identical to `v12.0.0`; `origin/main` not an ancestor of `HEAD` and its tree equal to `v12.0.0`; `implementation/PREREQUISITES.md`, `AGENTS.md`, `implementation/AGENTS.md`, `implementation/platforms/` and `CHANGELOG.md` without diff; `README.md` and `implementation/README.md` changed only in the version markers (T966). **(V)**
- No full suite, no golden suite, no install on a throwaway target, no pipeline, no job log: QA runs them (T969). `tests/golden/held-out/` was not opened.

## Area 1. Installer and generator: PASS

- **Installer refusals, A-02 and A-03 (B-2)** **(V)**. `verify_authoring_only_lists` (`scripts/install.sh:1647`) and `guard_authoring_marker` (`:1581`) run in the main flow at `:1765` and `:1767`, before `run mkdir -p "$TARGET"` (`:1772`) and before any mode branch, so `--dry-run` and `--projections-only` (which sets `UPDATE=1` at `:361` and exits at `:1855`) both pass through them. `authoring_only_paths` (`:1630`) fails closed on a missing manifest and delegates to `scripts/authoring-only-paths.py`, which prints nothing unless every check passes: object form, `authoringOnly` and `files` lists of strings, a plain `platform` name, `platforms/<p>.json` naming the tree as `outputDir`, and each entry plain, in `files`, directly in the commands directory and not under a kept name. The guard refuses an existing or dangling link on each of `implementation`, `implementation/registry`, `implementation/registry/index.json` (`AUTHORING_MARKER_COMPONENTS`, `:1568`).
- **Bind mounts and notices, MI-3 (B-3)** **(V)**. `withhold_authoring_only` (`:1661`) compares the tree and each entry's directory with `-ef` and prints a `note:` instead of deleting. `manifest_declares_platform` (`:1302`) opens with `O_NOFOLLOW | O_NONBLOCK`, reads only a regular file, at most 1 MiB; `previous_install_detected` (`:1328`) is the one detection of the three notices. `OPENCODE_LOCAL_PATHS` and `CLINE_LOCAL_PATHS` (`:1241`, `:1242`) carry the same two names each as before.
- **Generator refusals, A-04 (B-4)** **(V)**. In `main`, `loadManifests` (with `assertNoOverlappingTargets`, which now ends in `assertMcpFilesPhysicallyInside`, `sync.mjs:1189`, `:1312`) and `validateAgentMcpTokens` (`:853`, `:1604`) run before the platform loop, so every refusal comes before the first write. Token check case-sensitive (`hasOwnProperty`); object-form `tools` with an `mcp__` key refused (`:842`); the placeholder check now walks every string, key and nested value of each server (`entryStrings`, `:273`), exempting only a whole `args` item in `ARG_PLACEHOLDERS`; `resolveLinkText` refuses `..` after a missing component (`:1234`). The 40-hop refusal is not new (TL-T970-02). Each new function is at most 30 lines and 4 parameters.
- **`merge-mcp-json.py`, MI-6 (B-6)** **(V)**. `differs_from_generated` now judges against the client's own reference form (`_ref_for`) and the `GENERATED_LITERALS` table; it only decides a notice, as the document says. The new functions are within limits.

## Area 2. Release tooling: PASS

- **MI-9's claims** **(V)**: `publish-release.py` and `sync-wiki.py` refuse `OPENSSL_CONF` and `OPENSSL_CONF_INCLUDE` (`publish-release.py:717`, `sync-wiki.py:68`); `publish-release.py` pins `http.sslCAInfo` and `http.sslCAPath` and refuses URL-specific TLS keys other than the pin (`:337-352`); `audit-mcp-pins.py` refuses a publication time in the future (`:555`); `scripts/check-git-ca-pin.sh` is new.
- **Function size** **(V)**: two pre-existing breaches grew: `run_dry_run` in `scripts/dry-run-publish-release.py`, 58 to 74 lines, and `upsert_page` in `scripts/sync-wiki.py`, 17 to 20 lines with 6 parameters as before (TL-T970-03). Maintainer tooling only; no target receives it.

## Area 3. CI: PASS

**(V)** No job added, removed or renamed and no image digest moved (both compared with `v12.0.0`); `ci_images_reviewed_on: 2026-11-19` at `.gitlab-ci.yml:25`, and the test's limit (`MAX_REVIEW_AGE_DAYS = 120`, age 120 passes) makes 2027-03-19 the last passing day, as K-41. `wiki-sync` lost `allow_failure: true`. The fetches of the tag and gate jobs go through `check-git-ca-pin.sh` and `-c http.sslCAInfo=… -c http.sslCAPath=<empty>`; `main-develop-drift-gate` stops without the runner CA file; the `release` job passes `--expected-host gitlab.com`. The five observation lines are in `hooks.pre_get_sources_script`. Whether these lines behave in a `v*` tag pipeline is not shown here (K-36; area 6).

## Area 4. `context-retriever`: PASS

**(V)** `server.py:139-145` catches `RemoteResolutionError` from `default_index_dir`, prints one line `context-retriever-mcp-server: <message>` and returns 2; both entry points `raise SystemExit(main())`, so the exit code is 2. Every message of that exception is redacted at its source (`_redacted`) or names only the workspace path. `derive_project_id` runs git without `text=True` and decodes only `stdout` as strict UTF-8, so git's translated `stderr` is never decoded (MI-5). The success path is unchanged.

## Area 5. Shipped knowledge text and the Brave pin: PASS

- **Knowledge text, MI-7 (B-7, B-8)** **(V)**. `validation-gates` § Verdict Rules and `release-manager.md` add the record duties (section, commit, question date; the confirming review and, at a later release, the dated statement) and say the comparison is the top-level session's; `orchestrator`, `prepare-release`, `release-workflow` and `verification-before-completion` mark `verify-release-docs.py` as authoring-repository only. `implementation/SECURITY.md`, `implementation/runtime/memory/README.md` and the two wiki templates change as B-8 says. Nothing is loosened. The installer copies `implementation/docs/*` only, and `implementation/docs/wiki/` holds exactly `README.md` and `home.md`, as the document's "What a target does not receive" says.
- **Brave pin, MI-1 (B-1)** **(V)**. `servers.yaml:149` is `["-y", "@brave/brave-search-mcp-server@2.2.0", "--transport", "stdio", "--disabled-tools", "brave_answers"]`; the comment above it records the `BRAVE_MCP_ENABLED_TOOLS` refusal. All three generated mirrors (`implementation/.opencode/opencode.json`, `.cline/mcp.json`, `.vscode/mcp.json`) and the root `.mcp.json`, `.cline/mcp.json`, `.opencode/opencode.json` carry `brave_answers`. `docs/wiki/mcp-servers.md:25` states the refusal. Whether 2.1.5 read the variable stays **(unverified)**, as the document says.

## Area 6. The release document, read against the sources: CONDITIONAL_PASS

### B and A entries

A-01 to A-05 match B-1, B-2 (1), B-2 (2), B-4 and B-5 and the code above; the counting rule names B-3 and B-6 to B-9 as the rest, which is all of T962 § 2. Listing a breaking change also under Features or Fixes (A-01/F-01, A-02/X-01, A-03/X-02, A-04/X-04, A-05/X-05) follows the v12.0.0 precedent and the stated counting rule (verdict counts: 5 breaking, 2 features, 10 fixes). One overstatement: A-04 counts "more than 40 link hops" as a new refusal, which v12.0.0 already had (TL-T970-02). The version is the user's (Addendum 7); MAJOR is consistent with five changes that stop something that ran on v12.0.0.

### MI-1 to MI-9, by hand (TL-T780-09)

| Item | Checked against | Result |
|---|---|---|
| MI-1 | `servers.yaml:149`; the generated configs; `mcp-servers.md:25`; K-47, K-48 | Correct. The step comes before the update, as it must. |
| MI-2 | `install.sh:1581`, `:1630`, `:1647`, `:1765`, `:1767`; `authoring-only-paths.py` | Correct. |
| MI-3 | `install.sh:1241`, `:1242`, `:1302`, `:1328`, `:1661` | Correct. |
| MI-4 | `sync.mjs:273`, `:842`, `:848`, `:1197`, `:1234` | Correct for the four steps it asks; it rightly asks nothing for the hop limit. |
| MI-5 | `server.py:141-145`; `context_retriever.py:152-173` | Correct; the "test for non-zero" advice is right. |
| MI-6 | `merge-mcp-json.py` | Correct; notices only. |
| MI-7 | the five knowledge files, `SECURITY.md`, memory README, wiki templates | Correct; "no step added for a target" holds. |
| MI-8 | diffs of `PREREQUISITES.md`, `AGENTS.md`, `implementation/platforms/`, the Opencode agent files (text of two files only) | Correct. |
| MI-9 | area 2 and area 3 | Correct. |

The order in the Migration Guide (MI-1 and MI-2 before, MI-5 after the update) is right. The sentence "Whether a normal `--update` from a v12.0.0 install is untouched by the new refusals is for the QA release gate (T969) to show …; it had not run when this document was written" is true now and must carry T969's result before the verdict (TL-T970-01).

### TD-T723-01: the cited `install.sh` lines, re-read on `release/v13.0.0` **(V)**

`:187` and `:1355` name the Cursor migration item in `docs/releases/v9.0.0.md`; `:1351` names M-9 in `docs/releases/v8.0.0.md`; `:192` and `:1369` (Pi) and `:196` and `:1385` (Gemini CLI) name `docs/releases/v11.0.0.md`. No installer line names `v13.0.0.md`. Every line the document cites (also `:1241`, `:1242`, `:1302`, `:1328`, `:1581`, `:1630`, `:1647`, `:1661`, `:1765`, `:1767`) holds what the document says. TD-T723-01 is met for this release and stays tracked (it recurs).

### The 11 points of T962 § 9

| # | Point | The document |
|---|---|---|
| 1 | SEC-T660-01/SEC-T665-01 not carried, acceptance only after the record and the comparison | Met: Accepted for v13.0.0 only says neither earlier acceptance covers v13.0.0 and that the acceptance holds only after the top-level session's comparison; Conditions cite T974, Addendum 8, `517af016` (on the branch, ancestor of `b9d3cdfc`), 2026-12-10, Addendum 9. |
| 2 | Tag jobs not yet run; observation words unknown | Met (K-36), until T968 reports (TL-T970-01). |
| 3 | `BRAVE_MCP_ENABLED_TOOLS`, `brave_answers`, issue #377 | Met (MI-1, K-47, K-48). |
| 4 | Opencode denies not observed; built-in/own agents; token path | Met (K-20, K-23, K-42, K-16 scope (d)). |
| 5 | `server-filesystem` on Node 22 | Met (K-43). |
| 6 | Targets lack the maintainer scripts, CI, wiki, `CONTRIBUTING.md` | Met ("What a target does not receive"); checked against `install_docs`. |
| 7 | Normal `--update` untouched; a fork needs `make sync` | Met: left to T969, and MI-2 asks forks for `make sync`. |
| 8 | `main` not an ancestor of `develop` | Met (K-30); confirmed with `origin/main`. |
| 9 | No permission map, client range, `PREREQUISITES.md`, `AGENTS.md` change | Met (MI-8). |
| 10 | Pi/Gemini pointers name `v11.0.0.md` | Met (Cursor, Pi and Gemini CLI paragraph). |
| 11 | `CHANGELOG.md` holds `[Unreleased]` | Met (K-10; no diff in the range). |

### Counts **(V)**

51 first-parent merges, `!708` and `!710` to `!759`: correct. 15 Opencode agents with `execute` and 13 without (`bash: deny` in 13 of 28): correct. K-1 (28; 14 + 5; 4 + 2; 7 + 20; 0 of 80 failing): correct. K-18 (832 ids: 704 fixed, 47 accepted, 16 obsolete, 1 open, 64 tracked-LOW): equals the register v45 header and sums to 832. Verdict counts 5, 2 and 10: equal the bullets. K-41's dates: correct.

### Batch Q routes of T962 § 6 given to T970

- **TD-T723-01**: checked above; met.
- **TL-T780-09**: MI-1 to MI-9 reviewed by hand above; no script checks them, as T962 says.
- The other three (SEC-T735-08, SEC-T735-09, TL-T821-01) are T967's, T971's and T972's; I note only that the Conditions lines attribute the swap and hibernation clause to T974, T964 and T871 (TL-T821-01's wording) and that the document holds no pointer sentence to a release template (SEC-T735-09; only three unrelated uses of the word "template"). T972's independent check confirms them.

## Findings

| Id | Severity | Area | Finding | Route |
|---|---|---|---|---|
| TL-T970-01 | Major (condition) | 6 | K-36 and K-32 report the probe tag `v13.0.0-gate.1` (T968) as not yet run and its state as unverified, and the Migration Guide says T969 "had not run". Both gates are pending at `b9d3cdfc`. The published document must not carry a "not known at writing" where a result exists. | Release-manager updates K-36 (the gate jobs' runner and the five observation words), K-32 (the probe tag's state) and the T969 sentence before T972 issues the verdict. If T968 is not run, K-36 and K-32 stay as written and the verdict says so. |
| TL-T970-02 | LOW (tracked) | 6 | A-04 lists "more than 40 link hops" as a new refusal; `sync.mjs` of `v12.0.0` already refused more than 40 hops (`v12.0.0:implementation/scripts/sync.mjs:1158`, `:1184`). The change only moved the constant (`MAX_LINK_HOPS`). The source is T962 B-4. No behaviour claim for a target is wrong, and the count of five breaking changes is not affected. | Optional text correction in A-04 with TL-T970-01; otherwise the next register. |
| TL-T970-03 | LOW (tracked) | 2 | Two pre-existing coding-standard breaches grew in the range: `run_dry_run` (`scripts/dry-run-publish-release.py`), 58 to 74 lines against the 50-line limit; `upsert_page` (`scripts/sync-wiki.py`), 6 parameters against 4 (unchanged count, body grew). Neither is in register v45. Maintainer tooling only. | Next register, owner devops-engineer; split at the next change of either script. |

## Before the tag

1. TL-T970-01 is met (or the verdict states why not).
2. The user deletes the probe tag before `v13.0.0` is pushed, and `git ls-remote --tags origin` shows no `gate` ref (K-32).
3. The tag is pushed before 2027-01-28 (K-16, K-41).

## Gate Verdict: Implementation Review

**Gate:** implementation

### Verdict: CONDITIONAL_PASS

Conditions: C-1 (TL-T970-01). Tracked: TL-T970-02, TL-T970-03.

## VERDICT: CONDITIONAL_PASS

### Reviewed Artifacts

- Implementation: `release/v13.0.0` at `b9d3cdfc`, range `v12.0.0..b9d3cdfc`
- Release document: `docs/releases/v13.0.0.md` (T967, `42222296`)
- Against requirements: `docs/plans/plan-232-next-release.md` (Addenda 1 to 10), `docs/artifacts/release-next-audit-v2.md`
- Against architecture: ADR-011, ADR-015, ADR-016, ADR-017

### Decision IDs Referenced

- ADR-011, ADR-015, ADR-016, ADR-017

### Conditions (for CONDITIONAL_PASS)

- [ ] **C-1** TL-T970-01: update K-36, K-32 and the Migration Guide's T969 sentence in `docs/releases/v13.0.0.md` with T968's and T969's results. Owner release-manager; due before T972 issues the verdict (production track: before the next gate).

### Blocking Issues (for FAIL)

- None.

### Merge Authorization

- Merge permitted: Yes, with conditions tracked. This review merges nothing; the merges, the tag and the Release each keep the user's approval.
- Reviewed by: Tech Lead
- Review mode: read-only (no modifications made to source)

## Not checked (unverified)

- Any live client behaviour (K-20, K-23), and Brave 2.2.0 started under a client.
- Whether `server-filesystem@2.4.0` runs on Node 22 (K-43).
- The probe tag pipeline, the real tag pipeline and any job log (T968; K-36, K-38).
- The throwaway-target install, `--update` and rollback (T969).
- `verify-release-docs.py`, `publish-release.py` and `sync-wiki.py` line by line beyond MI-9's claims; their tests were not run here (T969's full suite runs them).
- The mirrors file by file (covered only by the drift gates).
- `tests/golden/`, which was not opened.

[VERDICT] gate=code-review status=CONDITIONAL_PASS target=release/v13.0.0@b9d3cdfc findings=TL-T970-01..03 conditions=C-1
