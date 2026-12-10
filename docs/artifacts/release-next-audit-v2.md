# Artifact: release-next-audit-v2.md

> Immutable once produced; revisions bump `<N>`.

# Release-level audit, `v12.0.0..develop`, for v12.1.0

- **Task:** T962 (plan-232 § Task Decomposition item 1). **Author:** tech-lead (read-only on source). **Date:** 2026-12-09.
- **Range:** `v12.0.0..3fbe4c0b` (develop; tag `v12.0.0` on `514503b0`): 101 commits, 51 of them first-parent merges (`!708`, the merge-back of `release/v12.0.0`, then `!710` to `!759`). 289 files (22859+, 538-); outside `docs/`, `tests/` and the mirrors under `implementation/.<platform>/`, 53 files. The tree read is `45e4c968` (`3fbe4c0b` plus the plan-232 commit); `scripts/`, `implementation/` and `.gitlab-ci.yml` are identical in both (checked with `git diff --quiet`).
- **Based on:** `docs/tasks/task-T962.md`; `docs/plans/plan-232-next-release.md` (all, with Addendum 1); `docs/artifacts/release-next-audit-v1.md` (shape, and § 4 for the short text of the 26 rule items); `docs/artifacts/tracked-debt-register-v45.md` §§ 5 to 7, and through it the § 6.2 chain v44 back to v26 (v26 is the last full restatement: the 26 rules by number, item 8, items 43, 44, 46 to 49 restated in full, 50 and 51 new; then v27 item 52 points 1 to 7, v28 points 8 to 13, v29 and v31 item 17, v30 point 14, v32 point 15, v33 point 16, v37 to v39 point 17, v40 item 53, v41 item 53 point 1 extended, v42 point 18, v44 batch V met, v45 item 54); register v17 (batch Q definitions, by grep); `docs/checkpoints/checkpoint-044-release-v12.0.0.md`; `docs/releases/v12.0.0.md` (headings and K-ids, by grep); `docs/artifacts/security-review-t938-batch-i-v1.md` § 4 (the batch I migration notes); `docs/artifacts/security-review-t925-brave-2-2-0-v2.md` (Brave launch flags, by grep); `docs/wiki/mcp-servers.md:25`; `git diff -U0` of every changed file outside `docs/`, `tests/` and the mirrors, except `scripts/verify-release-docs.py`, `scripts/publish-release.py`, `scripts/sync-wiki.py`, `scripts/check-git-ca-pin.sh`, `scripts/dry-run-publish-release.py`, `scripts/audit-mcp-pins.py` and `CONTRIBUTING.md` (maintainer-only; read by name and by the registers' account).
- **The user's words** (2026-12-09, verbatim): "release preparation go"; plan "Approve (Recommended)"; version "v12.1.0, MINOR (Recommended)"; probe tag "Yes, probe first (Recommended)".
- **Line numbers** are on `45e4c968`. T966 bumps version markers on the release branch, so **T967 re-reads every cited line on `release/v12.1.0`** before writing it into the document (item 4, TD-T723-01).

## 1. The range: every first-parent merge

| Kind | Merges (MR) | Reaches a target? |
|---|---|---|
| Release closeout | `fb116f1f` !708 (merge-back of `release/v12.0.0`; its content is the v12.0.0 tag's), `43b6d3f2` !710 (checkpoint-044) | No (already in v12.0.0, or a record) |
| Registers v26 to v45 | !711, !713, !715, !717, !719, !721, !723, !725, !728, !730, !732, !736, !739, !742, !744, !747, !752, !754, !756, !759 (20) | No |
| Records and decisions | !748 (plan-220, SEC-T702-09 record question), !750 (plan-222, SEC-T932-03 observation decision), !753 (plan-225, close batch AC) | No |
| Batch V, the release gate (`verify-release-docs.py`, `.gitlab-ci.yml`, `CONTRIBUTING.md`) | !712 (plan-184), !714 (plan-186), !718 (plan-190), !722 (plan-194), !755 (plan-227 range, T954/T955) | No: maintainer tooling (B-8) |
| Batch X, CI pins and tag-job trust | !716 (plan-188), !720 (plan-192), !727, !729, !731, !733 (tests only), !734 (plan-206), !735 (plan-207), !738 (plan-210), !740 (plan-212), !741 (plan-213), !749 (plan-221) | No: CI and release scripts (B-8, B-9) |
| Batch Y, shipped text and records | !724 (plan-196: `implementation/SECURITY.md`, `implementation/runtime/memory/README.md`, `.gitlab-ci.yml` header, `CONTRIBUTING.md`) | Yes, text (B-7) |
| TL-T753-05, shipped text | !726 (plan-198, T906; knowledge, mirrors, root refresh) | Yes, text (B-6) |
| Brave 2.2.0 | !737 (plan-209, T924 to T926) | Yes (B-1) |
| Batch I, installer and generator hardening | !743 (plan-215, T936 to T938) | Yes (B-2 to B-5) |
| Batch AC, installer kept names and notice scan | !745 (plan-217, `scripts/authoring-only-paths.py`), !746, !751 (tests only) | Yes, installer (B-2 point 1 as extended) |
| ADR-017 | !757 (plan-229, `release-manager.md`, `validation-gates`), !758 (plan-230, root refresh T960) | Yes, text (B-6) |

51 merges in all: 2 + 20 + 3 + 5 + 12 + 1 + 1 + 1 + 1 + 3 + 2. No direct commit to `develop` in the range (`git log --first-parent` shows merges only).

## 2. Breaking and behaviour changes

| # | Change | Commit / MR | Citation | Reaches |
|---|---|---|---|---|
| B-1 | **Brave pin 2.1.5 → 2.2.0, launched with `--disabled-tools brave_answers`** (SEC-T925-02, the user's choice of 2026-11-29, "Turn it off (Recommended)"). The new Answers tool of 2.2.0 is off. **New refusal on the server's side:** a non-empty `BRAVE_MCP_ENABLED_TOOLS` in the launch environment (or a `.env` of the launch directory, which Brave's dotenv loads) makes Brave 2.2.0 refuse to start, because the enabled and disabled lists may not both be set (T925 v2, `config.js:55-58`; graded no finding, fails closed). Stdio still forced. Reaches every generated MCP config. | `18f3e02a` (!737) | `implementation/knowledge/mcp/servers.yaml:149`; `docs/wiki/mcp-servers.md:25`; `security-review-t925-brave-2-2-0-v2.md:45-52` | targets using `brave` |
| B-2 | **Installer refusals** (item 53 points 1 and 2; T938 § 4; SEC-T725-02, SEC-T725-03, SEC-T762-05, SEC-T938-01): (1) every mode, `--dry-run` included, stops with exit 1 and writes nothing when a selected platform's generated `.generated-manifest.json` **in the source tree** is missing, lacks `authoringOnly` or `files`, holds an entry outside the commands directory, not in `files`, with a `.` component, or under a kept project-local name, or when `platforms/<p>.json` does not name the tree as its `outputDir` (v12.0.0 read this as "withhold nothing"); (2) a symlink at `implementation`, `implementation/registry` or `implementation/registry/index.json` **in the target** is refused in every mode, `--projections-only` included (v12.0.0 followed it or ignored it). | `57f76788` (!743), `b4e3fa76` (!745) | `scripts/install.sh:1581` (`guard_authoring_marker`), `:1630` (`authoring_only_paths`), `:1647` (`verify_authoring_only_lists`), `:1767`; `scripts/authoring-only-paths.py` (new) | forks and hand-built `implementation/` trees (1); a target with a link on the marker path (2) |
| B-3 | **Installer, bind mounts** (item 53 point 3; SEC-T725-01): when the target tree or its commands directory is the source's own directory, withholding skips with a `note:` instead of deleting from the source mirror. The removed-platform notices (Cursor, Pi, Gemini) now share one detection that opens the manifest without following a link or blocking (SEC-T780-04, TL-T780-03); same messages. The `.opencode`/`.cline` kept names are now arrays (`OPENCODE_LOCAL_PATHS`, `CLINE_LOCAL_PATHS`), same names as before. | `57f76788` (!743) | `scripts/install.sh:1241`, `:1302`, `:1328`, `:1661` | every target (no visible change in the normal case) |
| B-4 | **Generator refusals** (item 53 point 4; SEC-T722-01, -03, -05, TL-T819-04): `sync.mjs` stops before the first write on an agent MCP token for a server `servers.yaml` does not define (letter case included); an object-form `tools` map with an `mcp__` key; `{{`/`}}` in any `servers.yaml` string other than a whole `{{platformDir}}` item of `args`; an MCP config or sidecar physically outside ROOT or its `outputDir`; a link whose text has `..` after a missing component (and more than 40 link hops). | `57f76788` (!743) | `implementation/scripts/sync.mjs:273`, `:842`, `:848`, `:1197`, `:1234` | fork authors of knowledge |
| B-5 | **context-retriever startup** (item 53 point 5; SEC-T722-04, SEC-T835-03): with no derivable index directory (no or unusable `origin`), the server prints one redacted stderr line and exits **2**, instead of an uncaught traceback (exit 1). `git remote get-url` output is read as bytes and only the remote is decoded, so a translated git error in any locale is no longer misread as a non-UTF-8 remote. | `57f76788` (!743) | `implementation/runtime/memory/context_retriever_mcp_server/server.py:139-145`; `implementation/runtime/memory/context_retriever.py:152-173` | targets using context-retriever |
| B-6 | **`merge-mcp-json.py` notices** (item 53 point 6; SEC-T724-01, TD-T724-01): no change to what is written. A retired server entry whose reference form is not the one the generator writes for that client gets the "differs" note; an unedited generated literal (`GITLAB_PERMISSION_MODE: modify`, the context7 and hf-mcp-server URLs) no longer does. | `57f76788` (!743) | `scripts/merge-mcp-json.py:114`, `:147` | targets at `--update` with retired servers |
| B-7 | **Shipped knowledge text, record duties stricter** (ADR-017; item 54 point 3): `validation-gates` § Verdict Rules and `release-manager.md` require the verdict to cite the recorded question (section, commit, date) and leave the comparison to the top-level session's verification. **TL-T753-05** (plan-198): `orchestrator`, `prepare-release`, `release-workflow`, `verification-before-completion` and `release-manager` say `scripts/verify-release-docs.py` is an authoring-repository script that a target lacks. Nothing loosened, no step added for a target. | `0b8b7de0` (!757), `76979ab6` (!758), `93d08065` (!726) | `implementation/knowledge/skills/validation-gates/SKILL.md`; `implementation/knowledge/agents/release-manager.md`; `implementation/knowledge/agents/orchestrator.md`; `implementation/knowledge/commands/prepare-release.md`; the two other skills | targets (text) |
| B-8 | **Shipped records text (batch Y):** `implementation/SECURITY.md` says the harness ships no `.vscode/settings.json` (only `.vscode/mcp.json`), so the auto-approve warning applies to a list the user keeps; `implementation/runtime/memory/README.md` replaces the project's own id with `<org>/<repo>` placeholders; `implementation/docs/wiki/README.md` and `home.md` mark the release-docs step as authoring-repository only. | `a1af3b58` (!724), `93d08065` (!726) | `implementation/SECURITY.md:9-13`; `implementation/runtime/memory/README.md:47-56` | targets (text) |
| B-9 | **Maintainer tooling, not installed into targets** (batches V and X): the release gate (`verify-release-docs.py`: link, look-alike heading, table and raw-HTML rules, batch V met in v44); `publish-release.py`, `dry-run-publish-release.py` (fetches and API calls trust only the runner CA file, `--expected-host gitlab.com`, `OPENSSL_CONF` refusal, URL-specific TLS keys refused); `sync-wiki.py` (CA file, expected host; `wiki-sync` no longer `allow_failure`); `check-git-ca-pin.sh` (new); `audit-mcp-pins.py` (future publication time refused, apk pairing); `.gitlab-ci.yml` (CA pins, five observation lines, no job added or renamed, no image digest change, `ci_images_reviewed_on: 2026-11-19` at `.gitlab-ci.yml:25`); `CONTRIBUTING.md` § Cutting a release (no `main` move between tag and drift gate; tag jobs on `release-gate` only). | the batch V and X merges in section 1 | `.gitlab-ci.yml`; `scripts/`; `CONTRIBUTING.md` | maintainers and the release author only |

**No change in the range to:** `implementation/platforms/`, `implementation/PREREQUISITES.md`, `AGENTS.md`, `implementation/AGENTS.md`, `README.md`, `implementation/README.md` (diff stat empty), or any Opencode permission map (the generated `.opencode/agents/` diffs are text lines of `orchestrator.md` and `release-manager.md` only; the two `permission` hits in the `sync.mjs` diff are a comment). No new `mcp-agent-denials-evidence` run in the range. The `server-filesystem` pin is unchanged (2.4.0).

## 3. Version finding

**v12.1.0 (MINOR) is right; nothing here requires MAJOR, and the user's choice stands. No return to the user is needed on the version.**

By the flowchart of skill `release-workflow`, the question is whether a public contract changed in a breaking way. `release-next-audit-v1.md` § 2 counted as breaking a capability removed from generated, documented output (Opencode denies) and a documented CLI invocation now refused (`build.py --project-id`). Measured against that standard:
- **B-1, Brave:** `brave_answers` never existed at 2.1.5, so nothing a target had is taken away. The `BRAVE_MCP_ENABLED_TOOLS` refusal is the third-party server's own rule for its own variable, which the generated entry never sets; it fails closed and needs a migration note (MI-1), not a major version.
- **B-2, installer refusals:** they refuse inputs that no supported setup produces. Point (1) is about the **source** tree, which `make sync` always generates correctly (T941's shipped-manifest test); point (2) is about a link on the authoring-checkout marker path, which is not documented as a setup and was the hole SEC-T725-03 closed (a link could switch the authoring-only filter off). A normal `--update` from a v12.0.0 target is not affected; T969 proves that on a throwaway target.
- **B-4, generator refusals:** each refused input was already invalid and produced wrong output (a dangling server reference, unexpanded braces, a file outside the tree); only fork authors see them.
- **B-5:** a failure case changes exit code 1 to 2 and loses its traceback; the success path is unchanged.
- **B-6 to B-9:** notices and text, or tooling not installed into targets.

**Said plainly, the arguments for MAJOR** are B-2 (2), B-4, and, more weakly, B-1's environment refusal: each makes something that ran on v12.0.0 stop. I judge them as hardening against inputs outside the documented contract, so MINOR. If the user reads semver as "any input v12.0.0 accepted and v12.1.0 refuses", B-2 (2) and B-4 would argue for v13.0.0; that reading would also have made several earlier MINOR-sized hardening rounds MAJOR, and it is not the standard this repository has applied (`CONTRIBUTING.md` § Versioning; the v12.0.0 precedent was about documented behaviour). This is offered to the orchestrator as context, not as a ruling the user must make.

## 4. Migration items for the release document

| # | Item | Source | What a target keeps / must do |
|---|---|---|---|
| MI-1 | **Brave 2.2.0, Answers off** | B-1; plan-209; SEC-T925-02; T925 v2; `docs/wiki/mcp-servers.md:25` | Nothing beyond `--update`: the generated `brave` entry moves to 2.2.0 with `--disabled-tools brave_answers`. **If you set `BRAVE_MCP_ENABLED_TOOLS` (environment, or a `.env` in the launch directory), unset it: Brave 2.2.0 then refuses to start.** An empty value is harmless. Whether 2.1.5 honoured the variable is **(unverified here)**. K-40 (young pins) lapses: Brave 2.2.0 was published 2026-11-19 and pinned 2026-11-29. Batch P stays open (MI is silent on issue #377 unless T963 finds it fixed). |
| MI-2 | **Installer refusals** | B-2; item 53 points 1, 2 (v40, v41 § 6.2); T938 § 4 | Forks and hand-built `implementation/` trees: run `make sync` before installing. A target with a symlink at `implementation`, `implementation/registry` or `implementation/registry/index.json`: replace the link with a real directory or file, or remove it; the installer says so and writes nothing. |
| MI-3 | **Installer, bind mounts** | B-3; item 53 point 3 | No action. A target tree that is the source's own directory now gets a `note:` and no deletion. |
| MI-4 | **Generator, for fork authors** | B-4; item 53 point 4 | Fix the refused input: define the server in `servers.yaml` (exact case), use a `tools` array for MCP tokens, keep `{{platformDir}}` as a whole `args` item only, keep MCP files inside ROOT. |
| MI-5 | **context-retriever without an index** | B-5; item 53 point 5 | No action; the client log shows one line and exit 2 instead of a traceback. A wrapper that tested for exit 1 must test for non-zero. |
| MI-6 | **`merge-mcp-json.py` notices** | B-6; item 53 point 6 | No action; only notices change. |
| MI-7 | **Shipped text: stricter record duties; release-docs script is authoring-only** | B-7, B-8; ADR-017; item 54 point 3; TL-T753-05 | A changes-list note is enough (item 54 point 3, my reading as in v45): the `validation-gates` and `release-manager` text now requires the verdict to cite the recorded question; a target's own release check replaces `verify-release-docs.py`; `SECURITY.md` and the memory README text. No migration step. |
| MI-8 | **Carried from v12.0.0, unchanged** | `docs/releases/v12.0.0.md` M-1 to M-3, M-8, K-23, K-43 (item 51) | The Opencode permission maps, the client range 1.0.224 to 1.x, the built-in and own agents (K-23) and the `filesystem` Node 24 note (K-43) are unchanged; a target coming from v11.x reads the v12.0.0 Migration Guide first. The document should point to it, not restate it. |
| MI-9 | **Release authors and maintainers of this repository** (not for a target) | B-9; items 35, 44, 46, 52 | The release gate's new refusals (run `verify-release-docs.py --tag` before the tag); CI and release scripts trust only the runner CA file; `wiki-sync` turns the develop pipeline red on failure; the `main` and runner rules of `CONTRIBUTING.md`. |

## 5. The next-release checklist: 38 numbers

Text: the 26 rule items as `release-next-audit-v1.md` § 4 and v26 § 6.2 carry them; 43, 44, 46 to 49 as v26 restated them; 50, 51 (v26); 52 (v27, v28, v30, v32, v33, v37 to v39, v42; batch V met in v44); 53 (v40, v41); 54 (v45). Status: **due** (an action in a plan-232 task), **rule** (holds; checked in the named task), **n/a** (no trigger in the range), **open**, **watch**, **after**.

| # | Item (short) | Status | Who, task |
|---|---|---|---|
| 3 | `Issued at commit`, `Independent check` fields | due | release-manager T972 |
| 4 | TD-T723-01: cite current `install.sh` lines, re-read on `release/v12.1.0` (B-2 to B-3 moved many) | due | release-manager T967; tech-lead T970 |
| 6 | D-T710-2: `CHANGELOG.md` only `[Unreleased]` | rule | release-manager T967 |
| 7 | Gate rules of batches G, S, T (and now V's fifth round) | rule; the gate changed in the range, so the document must pass the current gate | release-manager T967; qa-engineer T969 |
| 8 | npm step in a tag pipeline; musl lock | open **(unverified)**, watch | orchestrator, publishing step 3 |
| 9 | Conditions block (`release-manager.md`, now with ADR-017's record) | due | release-manager T967, T972 |
| 10 | SEC-T735-09: drop the template pointer sentence before the independent check | due | release-manager T967 |
| 11 | Independent checker `@tech-lead` | due | tech-lead, within T972 |
| 12 | Closed list after the check; hotfix eligibility | due | release-manager T972 |
| 14 | Watch `release-docs-gate` at the tag (`.gitlab-ci.yml` lines moved: re-read) | watch | orchestrator T968 (probe), publishing step 3 |
| 15 | Tag jobs without `allow_failure` (`wiki-sync` lost its `allow_failure`; tag jobs unchanged) | rule | tech-lead T970 |
| 16 | A local gate run needs the parser | rule | release-manager T967; qa-engineer T969 |
| 17 | `ci/requirements-ci.txt` full regeneration (six pins, SEC-T881-02 header) | on hold (the user, "Keep the lock (Recommended)") | none in plan-232; after the release |
| 18 | A new CI job needs a `NOT_TAG_CONDITIONS` `if` (no job added or renamed in the range) | rule | tech-lead T970 |
| 19 | Digest bump vs `apk`/Python minor; header recipe | n/a unless T963 leads to a bump | devops-engineer, only if a bump task is created |
| 20 | UTF-8; strict `check-version-consistency.py` | due | release-manager T966; qa-engineer T969 |
| 21 | Allowlisted gate commands | watch | orchestrator, publishing step 3 |
| 22 | No HTML other than comments in the document | due | release-manager T967 |
| 23 | Release script edit needs `RELEASE_COMMAND` (`publish-release.py` changed; whether its command line changed: T970 checks) | rule | tech-lead T970 |
| 24 | A probe tag proves the gates only | rule | orchestrator T968 |
| 25 | Gate limits (131072 chars, nesting 20) | due | release-manager T967 |
| 26 | `run-allowlisted.py` has no pin (no diff in the range) | n/a | — |
| 27 | Placeholders | due | release-manager T967 |
| 28 | `CONTRIBUTING.md` first-tag list; `main` does not move between tag and drift gate; runner checks | due | orchestrator, publishing steps 2 and 3 |
| 29 | No `docker` in briefs | rule | orchestrator, all tasks |
| 30 | No second verdict heading | due | release-manager T967, T972 |
| 35 | Both CA-chain jobs pass on the release commit | due | devops-engineer T963 (current images); qa-engineer T969 reads on the release commit; orchestrator publishing |
| 43 | SEC-T660-01, SEC-T665-01: accepted for v12.0.0 only; fix or new acceptance; Security Engineer's dated statement for v12.1.0 first; ask as SEC-T735-08 says (release, plan, deadline ahead); a passed 2027-01-28 is stated | due | security-engineer T964; orchestrator records the question in plan-232 and asks; release-manager T967, T972; security-engineer T971 |
| 44 | Release-gate runner: `allowed_images` with any tag-job digest (none moved, B-9); all three tag jobs on runner #59129270 (`gitlab-runner-16028`); patching rule | due | orchestrator T968, publishing step 3; the user (patching) |
| 46 | Probe tags (QA-T818-04 open): delete `v12.1.0-gate.1` remote (the user, web UI) and local; `git ls-remote --tags origin` shows no `gate` ref before and after the tag push | due | orchestrator T968; the user; orchestrator publishing step 2 |
| 47 | Dates (section 8); each acceptance shown has its deadline ahead at the tag | due | orchestrator (question after T964); publishing step 2 |
| 48 | K-15 reopen condition (K-20, A-7, SEC-T658-02) stays in the document | due | release-manager T967; security-engineer T971 |
| 49 | SEC-T660-01's Opencode scope (a) to (d), K-42; counts re-checked if the permission maps change (batch AB) | due; maps unchanged in the range, so v24/v26 counts stand | security-engineer T964 restates; orchestrator asks; release-manager T967; security-engineer T971 |
| 50 | MCP pin age: no young-pin exception needed (Brave 2.2.0 published 2026-11-19; the other pins older); any bump voids an exception | due | devops-engineer T963 (`age` with no `--allow-young`) |
| 51 | K-43: do not claim `filesystem` 2.4.0 runs on Node 22 | due | release-manager T967; security-engineer T971 |
| 52 | The first `v*` tag pipeline shows points 1 to 18 (runner, gates, `release` job, CA-file trust, the five observation words) | due; split below | orchestrator T968 (gate points) and publishing step 3 (all points); point 18.2 after the release |
| 53 | Batch I migration notes, six points | due | release-manager T967 (MI-2 to MI-6); qa-engineer T969 (fresh install and `--update`) |
| 54 | ADR-017 record and SEC-T959-01 interim | due; section 7 | section 7 |

**Item 52, split:** points 1 to 3, 5, 6, 13 to 16, the gate parts of point 17 (hook before the clone, `check-git-ca-pin.sh` under `run-allowlisted.py`, the drift gate's fetches) and point 18.1 (the five words) can show on the probe T968, which runs the two gate jobs on the dedicated runner; points 4, 8 to 12 and the `release` parts of point 17 (`--git-ca-file`, `--expected-host gitlab.com`, the pinned API opener, `OPENSSL_CONF` refusal, `refuse_url_specific_tls_keys`) show only at the real tag (item 24). Point 7 is the user's recorded check of `GIT_STRATEGY`/`CI_PROJECT_DIR` variables, before the tag. **Whether the probe counts as "the first `v*` tag pipeline" for point 18.1 is the orchestrator's call:** the probe is a `v*` tag; I suggest reading the words on both and recording both. Point 18.2 (one silent fail-closed check replacing the five lines) is a separate plan **after the release** (plan-232 § Not in scope).

**Counts:** 26 rule numbers (3, 4, 6, 7, 9 to 12, 14 to 30, 35), of which 17 is on hold and 19, 26 n/a; item 8 open; 43, 44, 46 to 49 due; 50 to 54 due. Total 38.

## 6. Batch Q (5 ids): routes in this release

Members (register v17 § 5, carried to v45 § 5): TD-T723-01, SEC-T735-08, SEC-T735-09, TL-T780-09, TL-T821-01. All five stay tracked after the release: each recurs at every release.

| Id | Route |
|---|---|
| TD-T723-01 | T967 cites current `install.sh` lines, re-read on `release/v12.1.0` (item 4); T970 checks. The batch I and AC changes moved most lines after `:1239`. |
| SEC-T735-08 | After T964, the orchestrator records the acceptance question verbatim in a section of plan-232 and commits it before asking (ADR-017 R2); the question names v12.1.0, shows the plan and a deadline still ahead (2027-01-28) (item 43). T967 and T972 cite it; T971 confirms. |
| SEC-T735-09 | T967 drops the template pointer sentence from `v12.1.0.md` before T972's independent check (item 10). |
| TL-T780-09 | T970 reviews the migration items by hand: the gate checks a migration item only for lines that mention "Cursor" (`scripts/verify-release-docs.py:16-28`, unchanged in kind by batch V), so MI-1 to MI-9 are unchecked by any script. No check is added (plan-232 § Not in scope). |
| TL-T821-01 | T967: each Conditions line attributes the swap and hibernation clause to the confirming review (T964's dated statement, and through it T871 if T964 says it still holds), not to "the plan as shown"; T972's independent check confirms. |

**User rulings needed from batch Q: none.** The only user decision on findings in this release is the SEC-T660-01/SEC-T665-01 question after T964 (item 43), already in plan-232.

## 7. Release checks and conditions

- **Item 54 (ADR-017, SEC-T959-01).**
  1. **Point 1, the record:** T964's dated statement for v12.1.0 comes first (a review that names no release counts for the first release asked about after its date); the orchestrator records the question verbatim in a plan-232 section, commits it, then asks; the user's answer is recorded next to it. T967 writes the `mitigation` slot naming that section, its commit and the question date, and, for "none possible in the harness", the confirming review's artifact and date and T964's statement and date; the Release gate inputs list both. T972's verdict cites them. **Before the merge of `release/v12.1.0` (publishing step 1), the top-level session's recorded verification** compares the verdict's record (the user's words, the release version, the plan) with the cited section; a missing section or a mismatch voids the acceptance (fail closed).
  2. **Point 2, SEC-T959-01 interim (release condition):** the same verification also compares **each finding's id and grade, and the question date**, with the cited section, for SEC-T660-01 and SEC-T665-01 **separately**. Owner: orchestrator, after T972, before publishing step 1.
  3. **Point 3, release notes:** T967 adds a changes-list note on the stricter record duties (MI-7). No migration step.
- **Batch P (SEC-T702-08, issue #377; SEC-T925-01):** release check. T963 reads issue #377's status and whether a Brave release after 2.2.0 carries the fix; a bump is not in plan-232 (it would need the full pin checklist and the 7-day rule). SEC-T925-01 holds while `brave_answers` stays disabled; the document must not suggest enabling it. T971 confirms the document's Brave claims.
- **Batch AB (SEC-T856-02, SEC-T867-03, TL-T876-02):** release check. **Its trigger was not met in the range**: no change to the Opencode permission generator or its maps, and no new evidence run (section 2). So item 49's scope and counts stand as v24/v26 state them; T964 restates them, T971 confirms. No AB work in plan-232.
- **Batch X at the tag pipeline:** SEC-T932-03, SEC-T947-01, -02: the five words (item 52 point 18.1) at T968 and publishing step 3; if any word differs, confirm the runner's executor first, then bring it to the user before the replacement plan.
- **Batch N, QA-T818-04:** open (T965 not created, Addendum 1), so item 46's delete procedure applies to `v12.1.0-gate.1`.

## 8. Dates

- **2027-01-28:** review of SEC-T660-01 and SEC-T665-01, and the GitLab token's renewal. **The tag must come before it**; otherwise the user decides again and the document states the passed date with the release (items 43, 47).
- **2027-01-29:** TD-T697-07 ends (MEDIUM, not shipped, not accepted). The document does not list it as accepted.
- **2027-03-20:** the CI image review fails (`ci_images_reviewed_on: 2026-11-19`, `.gitlab-ci.yml:25`; 2027-03-19 the last passing day). A tag pipeline on or after that date fails `test_ci_hash_pins`.
- **2027-11-30:** `WIKI_TOKEN` expires; renew with the same role.
- **Young pins:** none; K-40 can close (MI-1).

## 9. What the release document must not assume

1. That SEC-T660-01/SEC-T665-01 are carried over from v12.0.0, or accepted before T964's dated statement, the recorded question and the user's answer exist; or that the acceptance holds before the top-level session's comparison (item 54 points 1, 2).
2. That the batch V and X changes to the tag jobs have run in a `v*` tag pipeline: the probe T968 shows the gate jobs; the `release` job's new lines (item 52 points 4, 8 to 12, 17's `release` parts) show only at the real tag. That the five observation words read "yes/no" as expected before they are read.
3. That `BRAVE_MCP_ENABLED_TOOLS` is harmless (it stops Brave 2.2.0 when non-empty), that `brave_answers` is available, or that Brave issue #377 (batch P) is fixed, unless T963 shows it.
4. That the Opencode denies are observed refusing a live call (K-20 open), that they reach built-in or own agents (K-23), or that the token directory is protected at a non-default path (item 49 (d)).
5. That `server-filesystem` 2.4.0 runs on Node 22 (K-43, item 51).
6. That targets receive `scripts/verify-release-docs.py`, `publish-release.py`, `dry-run-publish-release.py`, `sync-wiki.py`, `check-git-ca-pin.sh`, `audit-mcp-pins.py`, `.gitlab-ci.yml`, `docs/wiki/` or `CONTRIBUTING.md` (B-9; the shipped text now says so itself).
7. That the installer's new refusals touch a normal `--update` (they do not; T969's throwaway `--update` from v12.0.0 is the evidence), or, conversely, that a fork's hand-built tree passes without `make sync`.
8. That `main` is an ancestor of `develop`: it is not (`git merge-base --is-ancestor ba17bda6 3fbe4c0b` exits 1); `main`'s tree equals `v12.0.0`.
9. That any Opencode permission map, client range, `PREREQUISITES.md` or `AGENTS.md` text changed in this release (none did).
10. That `install.sh`'s Pi/Gemini pointers should name the new document: they name `docs/releases/v11.0.0.md`, correctly.
11. That `CHANGELOG.md` holds the release entry (it holds `[Unreleased]`; the release job regenerates it, K-10).

## 10. Findings of this audit

- **TL-T962-01 (LOW, tracked; route: T967):** MI-1's `BRAVE_MCP_ENABLED_TOOLS` refusal is documented in `docs/wiki/mcp-servers.md:25` and the pin checklist, but not in any shipped target file (`implementation/PREREQUISITES.md` has no diff in the range). The release document is then the only target-facing place; T967 puts it in the Migration Guide. Whether `PREREQUISITES.md` should also carry it is a later text change, not a release condition.
- **TL-T962-02 (info):** item 52's split between probe and real tag (section 5) and the reading of point 18.1 on the probe are the orchestrator's to settle before T968.
- **No change found blocks the release. No new HIGH. No expired acceptance** (SEC-T660-01/SEC-T665-01 were accepted for v12.0.0 only and are due for a new decision by design, not expired).

## 11. Method and limits

- Read: the inputs above, by section; diffs by `git diff -U0`; line numbers by `grep -n` on `45e4c968`. Not read: the maintainer scripts' diffs in full (B-9 rests on the registers' account and the merge subjects), the mirrors, `tests/`, the full plan bodies of plans 183 to 231. No test, install or pipeline was run beyond the three acceptance checks. The batch I notes are T938 § 4's, checked against the `install.sh`, `sync.mjs`, `server.py` and `merge-mcp-json.py` diffs here, not by running them.
- MR numbers from the merge commits' bodies in the range.
- Review mode: read-only; no source modified; only this artifact created.
- Decision IDs referenced: ADR-011, ADR-015, ADR-016, ADR-017.
