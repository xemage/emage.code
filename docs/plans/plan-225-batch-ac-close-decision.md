# plan-225 — Batch AC: the user's decision to close it

**Created:** 2026-12-09
**Based on:**
- `docs/artifacts/tracked-debt-register-v42.md` § 5 (batch AC) and § 7 question 1;
- `docs/artifacts/security-review-t950-batch-ac-round-3-v1.md` § 4;
- `docs/plans/plan-223-batch-ac-round-3.md` (Outcome).

**Scopes:** `T952`.

## User decision (2026-12-09, verbatim)

> Close batch AC

This answers register v42 § 7 question 1 with option (a), the option the reviewer (T950 § 4) and the orchestrator recommended. The orchestrator's offer was: "Close batch AC. The Security Engineer and I recommend it. Its last two LOW findings (SEC-T950-01, -02) would then be fixed as ordinary maintenance rather than in a fourth round."

## What this decides

1. **No round 4.** Batch AC is closed as an active effort. No source-scan round is planned for it.
2. **SEC-T950-01 and SEC-T950-02 stay tracked-LOW**, under the policy "Track LOW items as debt, stop chasing (Recommended)" (2026-10-23). They are worked only as ordinary maintenance when their trigger in register v42 § 5 fires: the next edit of the scan helpers in `tests/functional/test_install_removed_platform_v11.py`, or of `scripts/install.sh`'s notice functions, call sites or `.pi`/`.gemini` lines. A full-file pin of `install.sh` is not planned (T950 § 4 advises against it).
3. **Controls that remain** for this class: review of every `install.sh` change (SEC-T780-03), the installer-run snapshot and FIFO tests, and the exact-text pins of round 3.
4. **For register v43:** record this decision in § 4.1 and § 7 (question 1 answered). The two ids stay in § 5 while they are open, under the batch label AC marked "closed as an effort; maintenance only", or moved to another maintenance batch at the register's choice. No id or count changes.

## Task Decomposition

| ID | Title | Owner | Output |
|---|---|---|---|
| T952 | Record the decision (this plan) | orchestrator | This plan; brief `docs/tasks/task-T952.md` |

## Outcome (2026-12-09)

T952 is done: the decision is recorded. No code changes, and no id or count changes.
