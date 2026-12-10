# Artifact: qa-gate-release-v13-v1.md

> Immutable once produced; revisions bump `<N>`.

## Metadata

- **Executor**: qa-engineer, worktree `agent/qa-engineer/T969`. A detached worktree of tag `v12.0.0`, install targets, a copied source tree for the A-02 refusals and a virtual environment for the release parser lived under one fresh directory in `/tmp/claude-1000/` and the session scratch folder, and were removed afterwards. Only this artifact was written to the repository.
- **Gate**: integration (T969). **Date**: 2026-12-10.
- **Target**: `release/v13.0.0` at `b9d3cdfc` (`docs(plan-232): gate briefs name the dispatched commit`), the head of the branch on `origin` at gate time. QA did not run later commits. If the release files change after this gate, the gates are re-run on the final tree.
- **Based on**: `docs/tasks/task-T969.md`; `docs/plans/plan-232-next-release.md` (§ Task Decomposition item 8; Addenda 1 to 10); `docs/releases/v13.0.0.md` at the target; `docs/artifacts/release-next-audit-v2.md` (T962; A-01 to A-05, B-1 to B-9, MI-1 to MI-9, checklist items 7, 16, 20, 35, 53 routed to T969); format model `docs/artifacts/qa-gate-release-v12-v1.md`.
- **Credentials**: every installer, golden, scorecard and release-script run had `GITLAB_PERSONAL_ACCESS_TOKEN`, `GITLAB_PERSONAL_ACCESS_TOKEN_FILE`, `GITLAB_TOKEN`, `BRAVE_API_KEY`, `GITHUB_PERSONAL_ACCESS_TOKEN` and the four `CWSO_*` variables unset (`env -u`), under `timeout`; installs also under `ulimit -v 4000000`. **The full suite ran in the session environment, with those variables set** (names checked, no value read), as the orchestrator's baseline runs; see § Gates for its effect on the skip count. No MCP server or assistant was launched (Brave and `context-retriever` included), no `docker` command was run, no job log was read (job status only), `tests/golden/held-out/` was not opened.

## Gate Verdict

- **Gate:** integration
- **Verdict:** CONDITIONAL_PASS

No critical, high or medium finding. The full suite is green: 3100 tests, `OK (skipped=24)`, one skip fewer than the `develop` baseline, explained below. Every other executable gate is green. A v12.0.0 install updated by this tree equals a fresh v13.0.0 install except for the two project-wiki templates, which `--update` seeds but does not overwrite (QA-T969-01). The A-02 and A-03 refusals hold in every mode tried, write nothing, and do not touch a normal `--update` from v12.0.0. MI-1 matches the generated `brave` entry in all four MCP configs. One Low finding on the release document's wording (QA-T969-01). Two conditions are not defects of this tree: the branch pipeline on `b9d3cdfc` was still running at gate time (C2), and the probe-tag deletion of K-32 carries over (C3). This gate does not grade security findings: they are a T971 matter.

## Gates

| # | Check | Command | Exit | Result |
|---|---|---|---|---|
| 1 | CI JavaScript dependencies | `npm ci --ignore-scripts --prefix ci/js` | 0 | installed from the lock file |
| 2 | Full suite | `CI=true timeout 1800 python3 tests/run.py`, in the worktree at `b9d3cdfc` | 0 | `Ran 3100 tests in 1166.497s`, `OK (skipped=24)`, no `FAIL:` or `ERROR:` line; afterwards `git status` showed only this artifact (the suite left the tree unchanged) |
| 3 | Golden contract tests | `python3 -m unittest` over the ten `tests.functional.test_golden_*` modules and `test_scorecard_artifact_no_drift` (the repository has no separate golden runner) | 0 | `Ran 173 tests`, `OK`; includes `test_golden_held_out_isolation` |
| 4 | Scorecard | `python3 scripts/scorecard.py --check` | 0 | `OK — committed content matches a fresh run (34 cases, 30 pass, 0 regressions). Wrote nothing.` The four non-passing cases are the `known_failing` ones of K-2 |
| 5 | Release parser | `python3 -m venv <scratch>/venv`; `<venv>/bin/python -m pip install --require-hashes --only-binary=:all: -r ci/requirements-release.txt` | 0 | locked `markdown-it-py` installed (checklist item 16) |
| 6 | Release docs | `<venv>/bin/python scripts/verify-release-docs.py --tag v13.0.0` | 1 | **16 lines, every one `unfilled verdict ... value is still pending`**: 5 under `## Gate Verdicts`, 11 under `## RELEASE VERDICT`. No other error (`grep -vc "still pending"` = 0). As expected until T972 (checklist item 7) |
| 7 | Version consistency | `python3 scripts/check-version-consistency.py` | 0 | `canonical version is v13.0.0; no older version references found outside the exclusion list`, `VERSION CONSISTENCY: PASS` (checklist item 20) |
| 8 | Main/develop drift | `git fetch -q origin main develop` (exit 0); `python3 scripts/check-main-develop-drift.py` | 0 | `main=v12.0.0 develop=v12.0.0 releases_behind=0`, `MAIN-DEVELOP DRIFT: PASS`. `origin/main` `ba17bda6` (merge of `release/v12.0.0`), `origin/develop` `1cfdf154`. `origin/develop` is an ancestor of `b9d3cdfc`, `origin/main` is not (`git merge-base --is-ancestor`: 0 and 1). Neither ref holds the release commits, so this PASS **says nothing about v13.0.0** (next section) |
| 9 | CA-chain jobs on the release commit (checklist item 35) | GitLab API, job status only: pipeline `3178385178` (`release/v13.0.0`, `push`, sha `b9d3cdfc`) | — | `ca-chain-check-node` **success**, `ca-chain-check-python` **success**, `markdown-links` success; `unit-tests` running, `sync-no-diff`, `validation-super-gate`, `verify-knowledge-drift` created; the pipeline was **running** at gate time (C2) |

### The suite's test and skip counts

The orchestrator's `develop` baseline at `1cfdf154` is 3100 OK (skipped=25) (plan-232 Addendum 6). The test count is the same. The one skip fewer is `tests/performance/test_team_health.py` `test_every_active_task_has_a_plan`, which calls `skipTest("no real (non-example) tasks in active queue ...")` only when `docs/tasks/active-tasks.md` holds no task row: on `develop` at `1cfdf154` it holds 0 rows, on `b9d3cdfc` 3 (the in-progress gate tasks), so the test runs and passes here. The CWSO live tests (`test_cwso_client_live`, `test_pattern_a_integration_live`, `test_cwso_mcp_contract_snapshot`, `test_t223_sia_harness_capture`) did not exercise a live CWSO: the run logged `CWSO not reachable at http://localhost:8080 ... Full T223 functional tests will be skipped` and `CWSO_JWT_SECRET not set; merge attachment skipped (testing mode)` from the reward-attachment path. Because the CWSO variables were set in the session, the CWSO test classes were counted and their tests skipped one by one, as in the baseline (the v12 gate, run with the variables unset, counted 16 fewer tests and 12 fewer skips; `qa-gate-release-v12-v1.md` § Gates). Per-test skip reasons were not listed (the runner prints dots); the attribution of the remaining 24 skips is by the v12 gate's reading and is **unverified** for this run.

## What the drift check and the changelog say before the release merges

`git ls-remote --tags origin` at gate time holds `v12.0.0` and no `gate` ref: the probe tag `v13.0.0-gate.1` (T968) did not exist yet. A stale local `v11.0.0-gate.1` remains in this clone (gone from `origin`); CI clones fresh, so it does not matter there. The pure functions were run in memory with the real remote tag list plus `v13.0.0`, each list sorted by the script's own order (`sorted_valid_tags`; `tag_sort_key`, newest first):

| State | `releases_behind` (drift script) | Previous tag of `v13.0.0` (`publish-release.py`, `resolve_previous_tag`) |
|---|---|---|
| No probe tag, main v12 / develop v13 | 1: PASS with grace | `v12.0.0` |
| No probe tag, v13 / v13 | 0: PASS | `v12.0.0` |
| Probe tag present, v12 / v13 | 2: **FAIL** (grace is 1) | `v13.0.0-gate.1` (the `CHANGELOG.md` artifact would say "Commits since v13.0.0-gate.1") |
| Probe tag present, v13 / v13 | 0: PASS | `v13.0.0-gate.1` |

QA-T818-04 holds as before; the release document records it as K-32, which says what to do. Condition C3.

## Install and upgrade replay

All installer runs in fresh `git init` targets under one `mktemp -d /tmp/claude-1000/qa-T969.XXXXXX` directory. The v12.0.0 source was `git worktree add --detach <dir>/v12src v12.0.0` (exit 0, `514503b0`, tag `v12.0.0`).

| Step | Command | Exit | Result |
|---|---|---|---|
| Fresh install | `bash scripts/install.sh --target <fresh> --platform all` | 0 | 364 files |
| v12.0.0 install, plus an own file `.opencode/agents/qa-own.md`, committed | `bash <v12src>/scripts/install.sh --target <up> --platform all` | 0 | 365 files |
| Update from this branch | `bash scripts/install.sh --target <up> --platform all --update` | 0 | the five `rsync --delete` warnings and no error or refusal; **25 modified, 1 deleted** (`qa-own.md`). Modified: `orchestrator` and `release-manager` agents and the `release-workflow`, `validation-gates` and `verification-before-completion` skills in each of `.claude`, `.github`, `.opencode` (`.cline`: the three skills); `.mcp.json`, `.vscode/mcp.json`, `.cline/mcp.json`, `.opencode/opencode.json`; `implementation/runtime/memory/{README.md,context_retriever.py,context_retriever_mcp_server/server.py}`. The new refusals do not touch a normal `--update` (release-next-audit-v2 § 7 item 7) |
| Updated target vs fresh install | `diff -rq --exclude=.git <fresh> <up>` | 1 | **only `docs/wiki/README.md` and `docs/wiki/home.md` differ**: the updated target keeps the v12.0.0 text (QA-T969-01) |
| A second `--update` | same command | 0 | 0 changes (idempotent) |
| Rollback, not asked for, run because the Rollback Plan says it was not tested | `bash <v12src>/scripts/install.sh --target <rb> --platform all --update` on a committed copy of the fresh v13 target | 0 | 25 files changed; the result equals the v12.0.0 install except the own file (not restored, as step 1 warns) and the two `docs/wiki/` templates, which keep the v13.0.0 text (QA-T969-01); `.mcp.json` back to Brave 2.1.5 without `--disabled-tools`. Forward again with this tree's `--update`: exit 0, `diff -rq` against the fresh install empty. Steps 2 to 5 of the Rollback Plan hold |

### A-03: a symlink on the authoring-checkout marker path of the target

| Target | Mode | Exit | Written |
|---|---|---|---|
| `<up>` (a v13 install) with `implementation/registry` -> a directory outside the target | plain, `--update`, `--projections-only`, `--dry-run` | 1 each | nothing (`git status` empty; link target empty). `error: refusing a symlink on the authoring-checkout marker path: <up>/implementation/registry` |
| same target | `<v12src>/scripts/install.sh ... --update --dry-run` | 0 | v12.0.0 did not refuse, as A-03 says |
| new target with `implementation` -> a directory outside | plain | 1 | nothing; `error: refusing to write through a symlink: <s1>/implementation` |
| new target with `implementation/registry/index.json` -> a file outside | plain | 1 | nothing; `error: refusing a symlink on the authoring-checkout marker path: <s2>/implementation/registry/index.json` |

### A-02: a missing or malformed generated manifest in a copied source tree

Source: `rsync -a` of the worktree into `<dir>/src` without `.git`, `ci/js/node_modules`, `tests/` and the top-level `.claude/` and `.vscode/`. Only the copy's `implementation/.opencode/.generated-manifest.json` or `implementation/platforms/opencode.json` was changed; each case used its own committed copy of the fresh target, `--platform opencode`.

| Case | Modes | Exit | Written | Message |
|---|---|---|---|---|
| truncated JSON | plain, `--update`, `--dry-run` | 1 each | nothing | `cannot read the authoringOnly list of ... is unreadable (JSONDecodeError)` |
| `authoringOnly` key removed | same | 1 each | nothing | `the authoringOnly key is missing; the generator always writes it (authoringOnly check)` |
| entry `commands/../agents/x.md` | same | 1 each | nothing | `authoringOnly entry 'commands/../agents/x.md' is not a plain relative path` |
| manifest missing | same | 1 each | nothing | `... is missing, so its authoringOnly list cannot be read.` |
| `outputDir` of `platforms/opencode.json` changed | `--dry-run` | 1 | nothing | `platforms/opencode.json does not name .opencode as its outputDir (authoringOnly check)` |
| control: manifest restored | plain, `--update`, `--dry-run` | 0 each | only `AGENTS.md` (the single-platform text) | — |

### MI-1: the generated `brave` entry (configs read only; nothing started)

| File (fresh target) | Entry |
|---|---|
| `.mcp.json`, `.cline/mcp.json`, `.vscode/mcp.json` | `npx -y @brave/brave-search-mcp-server@2.2.0 --transport stdio --disabled-tools brave_answers`; env key `BRAVE_API_KEY` only |
| `.opencode/opencode.json` | `["npx", "-y", "@brave/brave-search-mcp-server@2.2.0", "--transport", "stdio", "--disabled-tools", "brave_answers"]`; env key `BRAVE_API_KEY` only |

No other Brave version is in the target, and no file of the target sets `BRAVE_MCP_ENABLED_TOOLS`. `implementation/knowledge/mcp/servers.yaml:149` and `docs/wiki/mcp-servers.md:25` say what MI-1 cites. MI-1 holds. The refusal of Brave 2.2.0 itself was not observed (nothing was started).

### Line references of the Migration Guide

`scripts/install.sh` `:187`, `:192`, `:196`, `:1241`, `:1242`, `:1302`, `:1328`, `:1351`, `:1355`, `:1369`, `:1385`, `:1581`, `:1630`, `:1647`, `:1661`, `:1765`, `:1767`; `context_retriever_mcp_server/server.py:141-145`; `.gitlab-ci.yml:25` (`ci_images_reviewed_on: 2026-11-19`): each is the line the document names.

## Findings

Severity scale: `Critical | High | Medium | Low`.

| ID | Severity | Where | Finding | Evidence | Fix |
|---|---|---|---|---|---|
| QA-T969-01 | Low | `docs/releases/v13.0.0.md` X-09 ("Shipped records text: `implementation/SECURITY.md` ..., authoring-only release-docs step in the project-wiki templates"), MI-7 ("Shipped text"; "`orchestrator`, `prepare-release`, ...") and Rollback Plan step 3; K-7 ("not re-run") | **Three of the "shipped text" changes do not reach a v12.0.0 target that runs `--update`.** (a) `--update` seeds `docs/` templates with `rsync --ignore-existing` (`install.sh` help text "Every other docs/ file is seeded when missing and otherwise left alone", `install_docs`), so an updated target keeps the v12.0.0 `docs/wiki/README.md` and `home.md` without the authoring-only release-docs note; only a fresh install, or a plain install over the target, writes it. A rollback likewise keeps the v13.0.0 text. (b) `implementation/SECURITY.md` is not installed into a target at all. (c) `prepare-release` is an authoring-only command and is not in a target. The release document presents all three as target text. K-7 states the general behaviour as inferred and not re-run; it is now observed. No security or functional effect | `diff -rq` fresh vs updated target: only the two wiki templates; rollback target vs v12.0.0 install: the same two; `find <fresh> -name '*prepare-release*'`: none; `<fresh>/implementation/SECURITY.md`: absent | X-09 and MI-7: say that the `docs/wiki/` template change reaches only a new install (an existing one keeps its files, K-7; copy the two templates by hand to get the note), and that `implementation/SECURITY.md` and `prepare-release` are in the emage.code repository only; K-7: "observed by T969 for `docs/wiki/`"; Rollback step 3/4: the two templates are not restored |

Observations, not findings: the A-03 message for `implementation/registry` does not end in "Nothing was written." as the removed-platform refusals do; nothing was written, as MI-2 says. A plain install (no `--update`) over an existing target overwrites the `docs/wiki/` templates, as the help text implies. The stale local tag `v11.0.0-gate.1` (above).

## Conditions

- **C1 (QA-T969-01): owner `release-manager`.** Fix the X-09, MI-7, K-7 and Rollback Plan wording as in the Fix column, then re-run `verify-release-docs.py --tag v13.0.0` (only the pending verdict lines may remain). Deadline: before T972 issues the verdict.
- **C2: owner `orchestrator`.** Pipeline `3178385178` on `b9d3cdfc` was running at gate time (the CA-chain jobs had passed). It, and the pipeline of any later release commit, is green before the merge. Deadline: the merge of `release/v13.0.0`.
- **C3 (QA-T818-04, K-32, carried over): owner `orchestrator`, with the user's action.** If the probe tag `v13.0.0-gate.1` is created (T968), it is deleted on `origin` and locally, and `git ls-remote --tags origin` shows no `gate` ref, before `v13.0.0` is pushed; merge `release/v13.0.0` to `develop` and `main` before the tag; after the tag, `check-main-develop-drift.py` expects `releases_behind=0` and the `CHANGELOG.md` artifact says "Commits since v12.0.0". Deadline: the v13.0.0 tag push.

## Acceptance criteria (plan-232 § Task Decomposition item 8; task-T969 § 4)

| Criterion | Evidence | Status |
|---|---|---|
| Full suite | § Gates row 2: 3100 OK (skipped=24), difference to 3100 / 25 explained | PASS |
| Golden suite and scorecard | 173 OK; scorecard `--check` OK, 34 cases, 0 regressions | PASS |
| `verify-release-docs.py --tag v13.0.0` | only the 16 pending verdict lines | PASS (until T972) |
| `check-version-consistency.py` | PASS, v13.0.0 | PASS |
| `check-main-develop-drift.py` | PASS, vacuous for v13.0.0 | PASS with C3 |
| Fresh install and `--update` from v12.0.0 on a throwaway target, A-02 and A-03 refusals, MI-1 | § Install and upgrade replay | PASS with C1 |
| Each command with its exit code; verdict with `QA-T969-NN` findings | this artifact | PASS |

## Unverified or not run

- The pipeline on `b9d3cdfc` to its end (C2); the probe tag pipeline (T968, K-36); the `release` job.
- Every live client and MCP server: Brave 2.2.0's refusal of `BRAVE_MCP_ENABLED_TOOLS` (A-01), `context-retriever`'s exit 2 without an index (A-05; the suite covers it), the Opencode maps at call time (K-20).
- A-04 by hand (the suite's generator tests cover it); the network steps of the Migration Guide.
- Windows, macOS, a host without `rsync`.
