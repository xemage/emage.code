# T1001 — Review response and closeout of plan-238

**ID:** T1001
**Owner:** orchestrator
**Status:** done
**Priority:** P1
**Tier:** judgment
**Depends on:** T1000
**Affects:** —
**Created:** 2026-12-21
**Based on:**
- `docs/plans/plan-238-due-now-debt-y-ab.md`; the T1000 review

## Steps

1. Save the T1000 review verbatim as `docs/artifacts/security-review-t1000-merge-request-e-v1.md`; apply its conditions (skill `receiving-code-review`).
2. `docs/tracked-debt.md`, by the rules at its top: SEC-T978-01, SEC-T978-03, SEC-T867-03 and TL-T876-02 to "Closed since v47" with date, merge request and evidence, if T1000 agrees; SEC-T856-02 back to "On trigger" with the recheck recorded; checklist items 49 and 55.2 and the "By due point" paragraph brought in line.
3. Ledger: T998, T999, T1000, T1001 and T1002 to `docs/tasks/completed-tasks.md`; T1003 stays pending until the user's runs.
4. plan-238: an Outcome section with the measured use of the agent runs (`scripts/session_meter.py`).
5. Checkpoint `docs/checkpoints/checkpoint-047-plan-238-due-now-debt.md`.
6. Quick gates, the full suite on the final commit in a clean worktree, green pipelines, merge pinned with squash.
