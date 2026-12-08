# T946 — Observe which CA file the CI clone trusts (SEC-T932-03)

**ID:** T946
**Owner:** devops-engineer
**Status:** done
**Priority:** P2
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2026-12-08
**Completed:** 2026-12-08
**Based on:**
- `docs/plans/plan-221-sec-t932-03-observe.md` (the user's choice, verbatim: "Observe, then decide (Recommended)")
- `docs/artifacts/security-review-t932-batch-x-v1.md` § 3, SEC-T932-03

## 1. What and why

See plan-221. Add hook lines that report, in the job log, facts about the CA file the runner's clone will trust. The lines must change no trust and fail nothing.

## 2. Output

One or more commits on `agent/devops-engineer/T946`, plus a short report.

## 3. Acceptance criteria

See the brief given by the orchestrator (plan-221 § Task Decomposition).
