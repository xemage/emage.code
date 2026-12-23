# T1020 — Tech lead review of v14.0.0

**ID:** T1020
**Owner:** tech-lead
**Status:** in_progress
**Priority:** P0
**Tier:** judgment
**Depends on:** T1018
**Affects:** —
**Created:** 2026-12-22
**Based on:** `docs/plans/plan-241-release-v14.md` (all addenda); `docs/releases/v14.0.0.md`; `docs/artifacts/release-next-audit-v3.md`; `docs/tasks/task-T1018.md` ("What the document must not claim"); `docs/tracked-debt.md` (Next release checklist, batch Q); `docs/artifacts/tech-lead-release-v13-v1.md` (form)

## Objective

One verdict: is the change since v13.0.0 sound as a whole, and does the release document tell its reader the truth about it?

## What to do

On the commit that the dispatch message names. T1014 has read `v13.0.0..0db3c1c7`; do not repeat it.

1. **What came after the audit,** `0db3c1c7..release/v14.0.0`, by area: the code of T1025 (`scripts/merge-mcp-json.py` and `tests/functional/test_merge_mcp_json_guards.py`), the Playwright pin and Node 26 floor of T1023, the texts of T1016 and T1024, the root refresh, and the commits of the release branch.
2. **The whole range together.** Do two changes contradict each other? Does a text still describe the state before a later change?
3. **Breaking changes.** B-1 to B-7 against the code: correct, complete, none missing.
4. **The Migration Guide by hand** (TL-T780-09): every statement of MI-1 to MI-13 against the installer, the generated files and the documents that it names. T1019 follows the same steps as a user; you check that they are true.
5. **What the document must not claim:** § 11 of the audit, with points 1 and 7 as T1018's brief changes them, the browser, and the two new clients.
6. **Lines and numbers.** The cited lines of `scripts/install.sh` (item 4, TD-T723-01). Every number with its source. The five ids of batch Q.
7. **Items 15 and 18** of the checklist: confirm them on this commit.
8. **The reader.** It is a user who does not know our plans or our ids, and may read English as a second language. Can they tell within a minute what stops working for them and what they have to do? Is anything said twice? Is the document shorter than that of v13.0.0?

## Constraints

- Read-only. Edit no source, no release file, no document and not the ledger: your artifact is the only file that you write. You also make the independent check of T1022, and whoever has edited a release file may not (item 11).
- No push, merge, tag or release. No `docker`. Start no MCP server and no assistant.
- Do not start the full suite: T1019 runs it. Single test modules are fine.
- Trials go into one fresh directory under `/tmp/claude-1000/`, with `timeout` and `ulimit -v 4000000`; remove it afterwards.
- Never open `tests/golden/held-out/`; searches over `tests/` use `--exclude-dir=held-out`. Never read secrets, token files, `.env` files or the user's `.claude/settings*.json` and `.vscode/*.json`.
- Commit messages end with `Co-Authored-By: Claude Code <noreply@anthropic.com>`.

## Outputs

`docs/artifacts/tech-lead-release-v14-v1.md`, committed on `agent/tech-lead/T1020`.

## Acceptance criteria

- The verdict is PASS, CONDITIONAL_PASS or FAIL. Findings are `TL-T1020-NN` with severity, place, proof and fix; conditions have an owner and a due point.
- For a finding about a text, the artifact gives the replacement text.
- A finding about security is named without a grade and goes to T1021.
- Every statement names its source. What was not checked is listed.

## Blocker protocol

Report a blocker with its type and severity after at most two attempts. Do not work around a refused permission.
