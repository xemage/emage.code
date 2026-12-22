# checkpoint-048 — plan-239, the benchmark pilot

**Phase:** improvement (`plan-239`)
**Written:** 2026-12-22
**Author:** orchestrator
**Based on:**
- `checkpoint-047`;
- `docs/plans/plan-239-benchmark-pilot.md` (Addenda 3 to 5, Outcome);
- `docs/benchmarks/tb-delta-pilot-v1.md` (Haiku 5.5), `docs/benchmarks/tb-delta-pilot-v2.md` (Opus 5.5);
- merge request !774.

**Ledger at this checkpoint:** **0 active, 797 completed** (checkpoint-047: 1 active, 796 completed).

## Phase summary

- The first paid comparison is done: Claude Code alone (A), v13.0.0 (B), `develop` at `68416c86` (C), ten tasks, one round, on Haiku 5.5 and on Opus 5.5.
- **Opus 5.5:** all four predictions held. Mean cost per task: A $0.544, B $0.923, C $0.694. Solved 6, 8, 7.
- **Haiku 5.5:** predictions 2 and 3 held, prediction 1 did not (one task decides the total). Solved 8, 7, 7.
- The orchestrated workflow was not measured: no trial used an emage.code skill or agent.
- Cost: $24.06 by the scorecards and the probe files, $24.53 in the provider's Console; the limit was $60.

## Key decisions (the user's words, verbatim)

- Haiku first: "1" (of "Haiku first", "Opus as planned", "Opus with a bigger budget").
- Opus after it: "1" (of "Run Opus", "Stop here").
- Close: "1: archived", "2: deleted" (the workspace, the VM). The Console shows 0 API keys.
- Orchestrator: call 2 on Opus was allowed after a model refusal that the runbook's check counted as an infrastructure error (Addendum 5).

## Open / carried over

- The next release stays MAJOR (item 56 of `docs/tracked-debt.md`); items 43 and 55 as listed there.
- `develop` no longer has to stay at `MERGE_SHA`; the hold of checkpoint-047 has ended.

## Token metrics

The pilot's trials: the scorecards. The top-level session: not measured.

## Next steps

None is planned. Possible next measurements, for the user to choose: more rounds of the same tasks, or a task set that uses the workflow.
