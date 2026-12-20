# Prediction for the first paid delta comparison (written before any run)

**Ref:** T992. Based on `docs/plans/plan-237-lean-harness.md` (merge request C),
`docs/artifacts/harness-review-freehand-v1.md` § 5 and § 6, and
`docs/decisions/ADR-004-tb-inconclusive-guardrail-demotion.md`. Runner and schema:
`docs/benchmarks/tb-delta-runner.md`.

This file is written before the first run so that nobody can adjust the prediction to fit the
result. It is not changed afterwards; a new prediction would be a new version
(`tb-delta-prereg-v2.md`).

## Variants

| Variant | What it is |
|---|---|
| A | Claude Code alone, no emage.code files |
| B | Claude Code with emage.code v13.0.0 (`--projection-ref v13.0.0`) |
| C | Claude Code with `develop` after plan-237 (`--projection-ref develop`) |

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
- The `mcp_servers` field of the scorecard is read first: if the servers of B or C show
  `failed`, or are missing, the run measured the instructions without the servers, and is
  reported as that.
- The subset is not changed afterwards (ADR-004, point 4).

## Not decided here

The run itself, its cost cap and the host it runs on. The user decides each of them. Nothing in
this file starts a run.
