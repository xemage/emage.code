# Prediction for the first paid delta comparison, v2 (written before any run)

**Ref:** plan-239, Addendum 1 (2026-12-21). Replaces `docs/benchmarks/tb-delta-prereg-v1.md` (T992)
for the first paid pilot; v1 is kept unchanged. Runbook: `docs/benchmarks/tb-delta-pilot-runbook-v1.md`.
Runner and schema: `docs/benchmarks/tb-delta-runner.md`.

This file is written before the first run, like v1, so that nobody can adjust the prediction to
fit the result. It is not changed afterwards; a new prediction would be a new version.

## What changed from v1, and why

No run has started. On 2026-12-21 the user decided to remove the MCP server `supabase` from
emage.code before the pilot (plan-239, Addendum 1, the user's words: "A but first remove
supabase"). So variant C is now `develop` after that removal, not `develop` right after
plan-237. The predictions, the tasks, the model and the reading rules are those of v1, word for
word, except where this section says otherwise. The second change is in "How the result is
read": the user decided that MCP server failures are recorded as a result, not a reason to stop
(the same answer).

## Variants

| Variant | What it is |
|---|---|
| A | Claude Code alone, no emage.code files |
| B | Claude Code with emage.code v13.0.0 (`--projection-ref v13.0.0`) |
| C | Claude Code with `develop` at the merge of merge request E: plan-237, plan-238 and the removal of `supabase` (`--projection-ref` with that commit; the orchestrator gives the hash with the runbook, and the scorecard records it as `projection_commit`) |

Two calls of `scripts/tb-delta.sh` give all three: A against B, then C against the same A
(`--reuse-arm-a`).

## Tasks and model

- The first 10 tasks of `docs/benchmarks/tb-subset.json`, in file order, one round each
  (`-k 1`). Three variants of 10 tasks make 30 trials; the budget guard of the first call adds one paid probe trial.
- Model: Opus 5.5 (`claude-opus-5-5`).

## What is measured

- Primary: cost per task, then input tokens and turns (the `primary` block of the v2 scorecard).
- Guard: mean reward (the `guard` block).

## Prediction

1. B costs more than A.
2. C costs less than B.
3. The score difference between the variants stays inside the noise.

## How the result is read

- Ten tasks cannot show a score difference. A lower score of C is a reason to look at the single
  tasks, not a result.
- The cost difference is the thing this comparison can resolve.
- The `mcp_servers` field of the scorecard is read first and reported for B and C, server by
  server. On the pilot VM, servers that need a token, a URL variable or the `implementation/`
  folder are not expected to start; the VM holds no credential, on purpose. A run in which they
  did not start measured the instructions with only the servers that did start, and is reported
  as that. If no server of B or C started, the run measured the instructions without servers,
  and is reported as that.
- The subset is not changed afterwards (ADR-004, point 4).

## Not decided here

The run itself, its cost cap and the host. The user decided them on 2026-12-21 (plan-239): a new
disposable VM, the user runs the runbook, a Haiku 5.5 smoke check first, then the Opus 5.5 runs
within $60 and a $75 limit at the provider. Nothing in this file starts a run.
