# checkpoint-047 — plan-238, the due-now debt, and the pilot made ready

**Phase:** improvement (`plan-238`) and the preparation of the benchmark pilot (`plan-239`)
**Written:** 2026-12-21
**Author:** orchestrator
**Based on:**
- `checkpoint-046`;
- `docs/plans/plan-238-due-now-debt-y-ab.md` (Outcome); `docs/plans/plan-239-benchmark-pilot.md` (Addenda 1 and 2);
- `docs/artifacts/security-review-t1000-merge-request-e-v1.md`, `-v2.md`;
- `docs/tracked-debt.md`; merge request !773.

**Ledger at this checkpoint:** **1 active (T1003, pending), 796 completed** (checkpoint-046: 0 active, 790 completed).

## Phase summary

- **Debt:** SEC-T978-01, SEC-T978-03, SEC-T867-03 and TL-T876-02 closed; SEC-T856-02 back to "On trigger"; batch Y ended; nothing is "Due now". New: TD-T1000-01 and -02 (on trigger).
- **Python:** the documented floor is 3.11.
- **Breaking:** the MCP server `supabase` is removed; 12 servers remain. Root refreshed (35 paths), drift `[]`.
- **Always-loaded text:** 13,867 characters on Claude Code, 28,044 on Opencode.
- **Benchmark pilot:** runbook final after the security review (`docs/benchmarks/tb-delta-pilot-runbook-v1.md`); prediction v2; variant C is the merge commit of !773 (`MERGE_SHA`).

## Key decisions (the user's words, verbatim)

- "SEC-T978-01, SEC-T978-03 and batch AB go"; "Plan for benchmark pilot go".
- Dialog answers: "3.11, checked once (Recommended)", "New disposable VM (Recommended)", "You, from a runbook (Recommended)", "Smoke first, then Opus, $60 (Recommended)", "A but first remove supabase", "Yes, pause after smoke (Recommended)".
- Root refresh of the 35 files: "Yes, refresh in E (Recommended)".

## Open / carried over

- **T1003** waits for the user: runbook steps 1 to 7, then the pause after the smoke; the orchestrator then sets the caps (T1003 brief).
- **Before step 1 the user knows** (T1000 Recommendation 3): the VM must not reach the home network; $60 is a planned cap, only the $75 at the provider is a hard stop; the $75 is per month.
- **`develop` stays at `MERGE_SHA` until the user has built the bundle** in runbook step 3 (T1000 v2 Recommendation 3); a later merge makes step 3 stop, unless the `pilot-c` form of v1 Recommendation 2 is used.
- **Next release:** MAJOR (item 56: `filesystem`, `git`, `sequential-thinking`, `supabase`); items 43 and 55 as in `docs/tracked-debt.md`.

## Token metrics

See plan-238 § Outcome: one meter line per agent run, about $16.46 at list prices in total. The top-level session's share is not separable.

## Next steps

The user runs the pilot to the smoke and sends the files. Handle the smoke, the caps and the report (T1003) in a new session that starts from this checkpoint.
