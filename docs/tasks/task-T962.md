# T962 — Release-level audit of v12.0.0..develop (v12.1.0)

**ID:** T962
**Owner:** tech-lead
**Status:** done
**Priority:** P0
**Tier:** judgment
**Depends on:** —
**Affects:** —
**Created:** 2026-12-09
**Completed:** 2026-12-09
**Based on:**
- `docs/plans/plan-232-next-release.md` (§ Task Decomposition, wave 1; Addendum 1)
- The user's words of 2026-12-09, verbatim: "release preparation go", "Approve (Recommended)", "v12.1.0, MINOR (Recommended)"

## 1. What and why

Write `docs/artifacts/release-next-audit-v2.md` as plan-232 item 1 specifies, for the range `v12.0.0..3fbe4c0b`, in the shape of `release-next-audit-v1.md`: breaking and behaviour changes with a version finding (MINOR v12.1.0 chosen; say plainly if anything is breaking); migration items with sources; every item of the next-release checklist (register v45 § 6.2 and the registers it carries back to the last full statement) with handler and task; batch Q (TD-T723-01, SEC-T735-08, SEC-T735-09, TL-T780-09, TL-T821-01) with each id's route; batch P and AB release checks; item 54; what the release document must not assume.

## 2. Output

`docs/artifacts/release-next-audit-v2.md` only, committed on `agent/tech-lead/T962` (worktree `../worktrees/agent-tech-lead-T962`). Read-only otherwise.

## 3. Constraints

- Every commit message ends with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- No push, merge, tag or release.
- No ledger, brief or plan edits.
- No `docker`.
- Never open `tests/golden/held-out/`; recursive greps over `tests/` use `--exclude-dir=held-out`.
- Never read secrets, token files, `.env*`, or the user's `.claude/settings*.json` and `.vscode/*.json`.
- Token budget: 100k.

## 4. Acceptance criteria

- Every first-parent merge in the range is accounted for.
- Every checklist item has a handler and a task id of plan-232 (or a stated reason why none).
- The version finding is explicit.
- These pass: `python3 docs/tasks/validate-tasks.py`, `timeout 300 python3 -m unittest tests.functional.test_link_integrity`, `python3 -m unittest discover -s tests -p 'test_team_health*'`.

## 5. Blocker protocol

Report each blocker with its type (`technical` | `dependency` | `unclear_requirements` | `external`) and severity (`critical` | `major` | `minor`). A new HIGH or an expired acceptance is reported at once.
