# plan-238 — Due-now debt: SEC-T978-01, SEC-T978-03 and batch AB

**Created:** 2026-12-21
**Based on:**
- `docs/tracked-debt.md` (rows SEC-T978-01, SEC-T978-03, SEC-T856-02, SEC-T867-03, TL-T876-02; checklist items 49 and 55.2);
- `docs/artifacts/security-review-t978-batch-ad-v1.md` (SEC-T978-01, SEC-T978-03);
- `docs/artifacts/security-review-t993-tracked-debt-v1.md` (why the three are "Due now");
- `docs/checkpoints/checkpoint-046-plan-237-lean-harness.md`;
- `docs/decisions/ADR-018-review-depth-by-risk.md`.

**Scopes:** `T998`, `T999`, `T1000`, `T1001`. Merge request E also carries the runbook of `plan-239` (T1002).

## User request (2026-12-21, verbatim)

> SEC-T978-01, SEC-T978-03 and batch AB go

Dialog answer of 2026-12-21 to "Which Python floor should the docs state?", verbatim: "3.11, checked once (Recommended)".

## Goal

The three items that T991 made due are done, and batch AB is cleared as far as it can be. "Done" means: the docs say what `GITLAB_PERMISSION_MODE=modify` does not block and how to deny it; the Python floor is 3.11, checked once on a 3.11 interpreter; the evidence redaction test catches a user name that a quote or space follows; `taskMap` has four parameters; the SEC-T856-02 check of the docs and counts is recorded; `docs/tracked-debt.md` shows the result.

## Facts found while planning (the orchestrator, 2026-12-21)

- **The code of the pinned GitLab server was read** (`@zereight/mcp-gitlab@3.1.2`, tarball from the npm registry, integrity `sha512-jDjp+oUxX7s1/sWHLa10/zNHp+5i8VqWZPWbURF8CPqEB9tuH3NH1DNVxaXQwr/4KyDYmLm+bqz5mnEePknIIA==` checked; nothing was run):
  - `modify` refuses exactly the 40 names of `deleteTools` in `build/tools/registry.js`: 33 `delete_` or `erase_` tools, `purge_dependency_proxy_cache` and six teardown tools (`cancel_pipeline`, `cancel_pipeline_job`, `stop_environment`, `stop_stale_environments`, `unprotect_branch`, `unprotect_tag`). `build/tools/permission.js`: `case "modify": return !config.deleteTools.has(toolName)`. The dispatcher enforces it on every call (`assertToolAllowedByPermissionMode`).
  - Not in `deleteTools`, so allowed under `modify`: `update_protected_branch` (the source comment: "Can loosen protection (force push, wider access)"), `rebase_merge_request` (its description: "Rebase the source onto the target (force-push)"), `update_file_patch`, and also `protect_branch`, `merge_merge_request`, `push_files`, `update_default_branch`.
  - `GITLAB_DENIED_TOOLS_REGEX` (`build/tools/denied-regex.js`, `build/index.js`): `new RegExp(pattern)` without flags, so case-sensitive; tested with `test()` against each tool name, so it matches anywhere in the name unless anchored. A matching tool is left out of the tool list, of `discover_tools` activation and of direct calls (`build/index.js`: "Enforce list-time filtering on direct calls"). At most 200 characters, only `a-zA-Z0-9_|^$().*+?{}[]\:,`, whitespace and `-`, no nested quantifiers. A pattern that breaks a rule is logged with `logger.error(...)` and ignored: the server starts without the deny.
- **`implementation/AGENTS.md` no longer describes `modify`** (plan-237 moved that paragraph to `docs/wiki/mcp-servers.md`). The places now are `implementation/PREREQUISITES.md` (§ Server-side limits, the paragraph and the table) and `docs/wiki/mcp-servers.md` (§ GitLab token, "Server-side limit", and the "GitLab grants" paragraph), plus the comment above the `gitlab` entry in `implementation/knowledge/mcp/servers.yaml`. `PREREQUISITES.md` is not installed into the root, so no root refresh is needed.
- **SEC-T856-02, the check of the docs and the counts:** every count in `docs/wiki/mcp-servers.md` § Opencode matches the generated files in `implementation/.opencode/agents/` (28 agents; 13 with `bash: deny`, 13 with the `read` map, 13 with the `external_directory` map; 8 `edit: deny`, 20 `edit: allow`; 6 `webfetch: deny`, 6 `websearch: deny`; 14 task allows for each orchestrator; 26 with `task: deny`). T999 repeats it after its generator change.
- **Python:** this machine has 3.12 only; `uv` is installed and can fetch 3.11 into a scratch directory. CI runs `python:3.12-alpine`. The MCP server locks are compiled with `--python-version 3.10` (`docs/wiki/mcp-pin-bump-checklist.md` § 2).

## Tasks

| Task | Owner | Model | What |
|---|---|---|---|
| T998 | devops-engineer | Sonnet 5.5 | SEC-T978-01 doc text; SEC-T978-03: check on 3.11, then floor 3.11 and the lock target in the checklist |
| T999 | devops-engineer | Sonnet 5.5 | Batch AB: SEC-T867-03 test fix, TL-T876-02 `taskMap` with four parameters, the SEC-T856-02 recheck after the generator change |
| T1000 | security-engineer | Opus 5.5 | Security review of merge request E (T998, T999 and the runbook T1002 of plan-239) |
| T1001 | orchestrator | — | Review response, `docs/tracked-debt.md`, ledger, checkpoint, merge |

```mermaid
graph TD
  T998 --> T1000
  T999 --> T1000
  T1002 --> T1000
  T1000 --> T1001
```

T998, T999 and T1002 run at the same time in their own worktrees; the orchestrator cherry-picks T999's and T1002's commits onto the branch of T998.

## Review class (ADR-018)

Security-relevant: the merge request closes or narrows open `SEC-` items, and T998 changes security guidance. T1000 reviews the whole diff before the merge.

## Risks

| Risk | Mitigation |
|---|---|
| The CI requirements do not install on 3.11 | T998 reports it; the floor check then rests on the scripts, the two server locks and `compileall`, and the record says so |
| The stricter user-name pattern hits a legitimate line of evidence v4 or later | T999 stops and reports the line; no evidence file is changed |
| The refactor changes generated output | `sync.mjs --check` and the generator tests must pass unchanged |

## Limits

- Cost or token limit set by the user, with its unit: none

## Outcome (2026-12-21)

Merge request: !773 (E), which also carries plan-239's T1002 (the pilot runbook) and T1004 (the removal of `supabase`, with the root refresh the user approved). T998, T999, T1000 and T1001 are done.

| Goal | Reached |
|---|---|
| The docs say what `modify` does not block and how to deny it | `implementation/PREREQUISITES.md` "Server-side limits" and `docs/wiki/mcp-servers.md`; every statement checked against the code of 3.1.2 by T1000; the advice corrected with SEC-T1000-07 (the pattern is defense in depth on top of a token below Maintainer, copied from a code block, checked in the tool list). SEC-T978-01 closed; item 55.2 stays a release condition |
| The Python floor is 3.11, checked once | Checked on 3.11.15 (scripts, registry, both MCP locks with `--require-hashes`, 560 tests); the next lock compiles for 3.11. SEC-T978-03 closed |
| The redaction test catches a user name that a quote or space follows | Done, and a final `.` or `-` as well (SEC-T1000-08). SEC-T867-03 closed |
| `taskMap` has four parameters | Done; `sync.mjs --check`: no drift across 313 files. TL-T876-02 closed |
| The SEC-T856-02 check is recorded | Docs and counts unchanged after T999; back to "On trigger" |
| `docs/tracked-debt.md` shows the result | Four closures, SEC-T856-02, items 49, 55.2, 56 and K-13 in line; T1000's observations O-2 and O-5 as TD-T1000-01 and -02 |

- **Security review:** T1000 v1 (`docs/artifacts/security-review-t1000-merge-request-e-v1.md`): CONDITIONAL_PASS, 2 medium and 8 low, all in the runbook, the docs and the tests of E. All ten texts were applied in E before the merge; the orchestrator compared each with the review. The re-check T1000 v2 (`docs/artifacts/security-review-t1000-merge-request-e-v2.md`, on head `52a9bbeb`): **PASS**. All ten v1 findings are resolved; the CI fix is sound (for `root` the user-name check equals develop's, and every other name keeps the full check); the tracked-debt changes match the v1 rulings. It added two low findings, and both were fixed in E with the review's texts, word for word, before the merge: SEC-T1000-11 (the artifact scan also counts a dot folder below a fixed prefix, such as `/root/.local`; one new test; the wiki rule) and SEC-T1000-12 (the T1003 secret scan prints file names only, `grep -rlE`). The optional reorder of SEC-T1000-03 item 4 in the runbook was applied as well.
- **The risk this plan named occurred, in CI.** "The stricter user-name pattern hits a legitimate line": the runner runs as `root`, and the evidence artifact's Redaction line names the fixed prefix `/root/`. The first pipeline failed in that one test. Reproduced with `LOGNAME=root`, fixed in the test (a user whose home is a fixed prefix is checked by that prefix), reviewed in the re-check.
- **Found on the way:** a new worktree needs `npm ci --ignore-scripts --prefix ci/js` before a `CI=true` run, or the 28 tests of `test_function_size` fail ("JavaScript parser missing under CI"). A subagent cleaning its scratch files removed every `*.py` at the top level of the session's scratchpad; one orchestrator helper of plan-237 was lost, nothing of the repository.
- **Breaking:** `supabase` removed (T1004); the next release is MAJOR (item 56 now names it).
- **Measured use of the agent runs of plans 238 and 239 in this merge request: about $16.46** at list prices (`scripts/session_meter.py`). The top-level session's share is not separable.

```text
[meter] DevOps Engineer: T998 modify docs and Python floor | turns 27 | context 74,886 tokens | in 1,710,847 (cached 1,645,557) out 13,679 | ~$0.46 | 8 min
[meter] DevOps Engineer: T999 batch AB fixes | turns 17 | context 57,640 tokens | in 869,474 (cached 811,802) out 7,525 | ~$0.30 | 3 min
[meter] DevOps Engineer: T1002 benchmark pilot runbook | turns 54 | context 266,586 tokens | in 9,623,193 (cached 9,158,238) out 86,362 | ~$2.94 | 160 min
[meter] DevOps Engineer: T1004 remove supabase server | turns 47 | context 125,567 tokens | in 4,675,492 (cached 4,549,833) out 25,393 | ~$1.02 | 25 min
[meter] Security Engineer: T1000 security review of MR E | turns 87 | context 305,271 tokens | in 18,265,558 (cached 17,407,225) out 172,587 | ~$11.21 | 102 min
[meter] DevOps Engineer: Apply SEC-T1000 review texts in E | turns 21 | context 90,936 tokens | in 1,459,926 (cached 1,368,950) out 17,003 | ~$0.53 | 3 min
```

## Approval

- [ ] User approved on YYYY-MM-DD
- [ ] Plan locked; a later revision is a new plan with the next free number
