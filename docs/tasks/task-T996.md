# T996 — Root refresh and closeout of plan-237

**ID:** T996
**Owner:** orchestrator
**Status:** done
**Priority:** P1
**Tier:** standard
**Depends on:** T994
**Affects:** —
**Created:** 2026-12-20
**Completed:** 2026-12-20
**Based on:**
- `docs/plans/plan-237-lean-harness.md` (merge request D)

**Done by:** the top-level session. No subagent.

## 1. What and why

After merge requests A and B and task T994, the installed copy in the repository root is older than the sources. This repository uses that copy itself, so the trim takes effect here only after the refresh.

## 2. Steps

1. Ask the user for the refresh at that moment, with the number of changed paths. Without a yes, skip steps 2 to 4, leave the drift declared and go on with step 5.
2. In the worktree of merge request D: `bash scripts/install.sh --target "$PWD" --platform all --projections-only`.
3. `git status --short` must list exactly the declared paths. Set `"drift": []` and add the note "Emptied …" with the user's words.
4. `python3 -m tests.functional.test_root_install_parity --print-drift` prints `[]`.
5. Full suite in a clean worktree; gates; plan Outcome with the meter lines of all runs; ledger rows to `completed-tasks.md`; checkpoint.
6. Merge request D, green pipeline, pinned merge. Remove the worktrees and branches of this plan.
7. Ask the user about the benchmark pilot: run, cap and host.
8. Suggest that the user starts the next plan in a new session.

## 3. Constraints

- The user's own `.claude/settings.json`, `.vscode/mcp.json` and `.vscode/settings.json` in the main checkout stay untouched.
- No `docker`, no change to GitLab settings, runners or hosts.

## 4. Acceptance criteria

- Drift `[]`, or declared with the user's decision.
- `python3 scripts/context_size.py --json` prints `{"claude-code": 13879, "opencode": 28056}`.
- The ledger has no active row of plan-237.

## 5. Blocker protocol

Report each blocker to the user with its type and severity.
