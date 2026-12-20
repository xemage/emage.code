# checkpoint-046 — plan-237, a leaner harness

**Phase:** improvement (`plan-237`): measured, trimmed, review depth by risk
**Written:** 2026-12-20
**Author:** orchestrator
**Based on:**
- `checkpoint-045`;
- `docs/plans/plan-237-lean-harness.md` (Addenda 1 to 7 and Outcome);
- `docs/artifacts/harness-review-freehand-v1.md`;
- `docs/decisions/ADR-018-review-depth-by-risk.md`;
- `docs/artifacts/security-review-t995-plan-237-v1.md`, `-v2.md`, `security-review-t992-benchmark-v1.md`, `-v2.md`, `security-review-t993-tracked-debt-v1.md`;
- `docs/tracked-debt.md`;
- plans 233 to 236; merge requests !763 to !772.

**Ledger at this checkpoint:** **0 active, 790 completed** (checkpoint-045: 0 active, 767 completed).

## Phase summary

- **Always-loaded text:** 13,879 characters on Claude Code, 28,056 on Opencode, capped by a test. The security core loads always; the PoC rule only for PoC work; checklists sit with the code they guard.
- **Measurement:** `scripts/session_meter.py` reads use and cost from the session logs. The token budgets are gone from the shipped text.
- **Review depth by risk:** ADR-018 (accepted by the user) and the three classes in `validation-gates` and `orchestrator`.
- **Debt:** `docs/tracked-debt.md` replaces the register versions; v1 to v47 stay as records. SEC-T702-01 to -06 are closed (fixed since T851).
- **Breaking:** MCP servers `filesystem`, `git`, `sequential-thinking` removed; 13 remain.
- **Benchmark:** setup repaired, no paid run.
- **Root:** refreshed in D (98 paths); drift `[]`.

## Key decisions (the user's words, verbatim)

- Dialog answers of 2026-12-20: "Trim for everyone (Recommended)", "Short always-on core (Recommended)", "Fix now, pilot later (Recommended)", "Risk-based steps (Recommended)", "Remove all three (Recommended)", "Short rule, GitLab enforces (Recommended)", "Measured meter (Recommended)".
- "approve plan-237".
- ADR-018: "ADR-018 accepted" (first wording), then "Yes" to the final wording.
- Root refresh of the 98 files: "Yes".

## Open / carried over

- Everything open is in `docs/tracked-debt.md`. Due now from this plan: SEC-T978-01 (at the latest the next release document), SEC-T978-03, batch AB.
- **Next release:** MAJOR (item 56). SEC-T660-01 and SEC-T665-01 need a fix or a new acceptance (item 43); review date 2027-01-28.
- **Benchmark pilot:** waits for the user (run, cost cap, host). The cap is a projection between runs; a real limit is a spending limit at the provider on a key used only for the pilot.

## Token metrics

See plan-237 § Outcome: one meter line per agent run, about $20.88 at list prices in total. The top-level session's share is not separable.

## Next steps

Start the next plan in a new session. Candidates: the three "Due now" items, the benchmark pilot, the next release.
