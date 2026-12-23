# T1019 — QA gate v14.0.0

**ID:** T1019
**Owner:** qa-engineer
**Status:** in_progress
**Priority:** P0
**Tier:** standard
**Depends on:** T1018
**Affects:** —
**Created:** 2026-12-22
**Based on:** `docs/plans/plan-241-release-v14.md` (all addenda); `docs/releases/v14.0.0.md`; `docs/artifacts/release-next-audit-v3.md` (§§ 5, 6, 8); `docs/tracked-debt.md` (Next release checklist); `docs/artifacts/qa-gate-release-v13-v1.md` (form, and the commands of the last gate)

## Objective

One verdict: does v14.0.0 behave as its release document says, for a user who installs it new and for a user who updates from v13.0.0?

## What to do

On the commit that the dispatch message names, in your own worktree.

1. **Tests.** `npm ci --ignore-scripts --prefix ci/js`, then the full suite: `CI=true timeout 2700 python3 tests/run.py`. Then the golden modules and `python3 scripts/scorecard.py --check`. Explain a difference in the number of tests or skipped tests from develop (the dispatch message gives the numbers).
2. **Release scripts.** `verify-release-docs.py --tag v14.0.0` with the locked parser (item 16; only the pending verdict lines may remain), `check-version-consistency.py` (item 20), `check-main-develop-drift.py`, `sync.mjs --check`, `generate-registry.py --check`, `check-maturity.py`, `validate-tasks.py`, `test_ci_hash_pins` (item 19), `audit-mcp-pins.py age` and `audit` (item 50).
3. **CI on the release commit.** The status of the branch pipeline and of both CA-chain jobs (item 35). Read the job status, not the logs.
4. **Fresh install:** each of the six platforms alone, and `all`.
5. **Update from v13.0.0.** Install with the installer of the tag `v13.0.0`, then update with this tree: each of the four older platforms, and `all`. A second update changes nothing. Against a fresh install only the two templates of MI-7 differ.
6. **Follow the Migration Guide as a user,** word for word, MI-1 to MI-13. Run every command that needs no server and no client. A step that does not work as written is a finding. So is a step that a reader who does not know our plans cannot follow.
7. **Cases of this release:**
   - GitLab read-only: `GITLAB_PERMISSION_MODE=readonly` in each of the five clients with a JSON file. This installer keeps it and says so; the installer of v13.0.0 writes `modify` back; on Codex it is as MI-2 says.
   - The four removed servers: with and without the installer's own record, with an unchanged and with an edited entry.
   - A user's own file in `.agents/` or `.codex/` that is in the way: refused, and nothing is written.
   - Python older than 3.11, if an interpreter is at hand: as the document says.
8. **Rollback** as the Rollback Plan says, and forward again.

## The check on the corrected commit (plan-241 Addendum 7)

Version 1 of the artifact is a FAIL because of QA-T1019-01. After T1026, T1027 and the first commit of T1022 the orchestrator names the new commit. On it:

1. The difference to `6c333609`: what changed, and which results of version 1 it touches.
2. MI-9 as then written, in a project with task rows. Also without `--update`: the rows stay.
3. An own `AGENTS.md` and an own `CLAUDE.md` in a first install.
4. A new install and an update from v13.0.0 for each platform and for `all`, compared with version 1.
5. The other corrected steps of the Migration Guide.
6. `verify-release-docs.py --tag v14.0.0` shows only pending lines, and the branch pipeline is green. The orchestrator runs the full suite on the final commit.

Output: `docs/artifacts/qa-gate-release-v14-v2.md`.

## Constraints

- Your artifact is the only file that you write in the repository. No edit of a source, a document or the ledger.
- Start no MCP server and no assistant: no `codex`, no `agy`, no `claude`. No `docker`.
- Everything else goes into one fresh directory under `/tmp/claude-1000/`, which you remove afterwards. Run installs with `timeout` and `ulimit -v 4000000`, and with the token variables unset, as § Credentials of the last gate shows.
- Only one full suite runs on this computer at a time. The orchestrator starts none while yours runs.
- Never open `tests/golden/held-out/`; searches over `tests/` use `--exclude-dir=held-out`. Never read secrets, token files, `.env` files or the user's `.claude/settings*.json` and `.vscode/*.json`.
- No push, merge, tag or release. Commit messages end with `Co-Authored-By: Claude Code <noreply@anthropic.com>`.

## Outputs

`docs/artifacts/qa-gate-release-v14-v1.md`, committed on `agent/qa-engineer/T1019`.

## Acceptance criteria

- Every check has its command, its exit code and its result. Every point of "What to do" has a row.
- The verdict is PASS, CONDITIONAL_PASS or FAIL. Findings are `QA-T1019-NN` with severity, place, proof and fix; conditions have an owner and a due point.
- A finding about security is named without a grade and goes to T1021.
- What was not checked is listed.

## Blocker protocol

Report a blocker with its type and severity after at most two attempts. Do not work around a refused permission.
