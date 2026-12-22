# Prediction for the full comparison on Haiku 5.5, v3 (written before that run)

**Ref:** T1003 (plan-239, Addendum 3, 2026-12-22). Based on `docs/benchmarks/tb-delta-prereg-v2.md`.
Runbook: `docs/benchmarks/tb-delta-pilot-runbook-v1.md`, with the values of Addendum 3.

v2 stays unchanged and still holds for a later Opus 5.5 run. This file covers one run only: the
same comparison on Haiku 5.5. It is not changed afterwards.

## What was known when this was written

The smoke check of 2026-12-22 had run (scorecard `tb-delta-scorecard-20261222T064710Z.json`): two
tasks, one round, A and C, on Haiku 5.5. C cost less than A in total ($0.201 against $0.303), more on
`git-leak-recovery` ($0.009 against $0.003) and less on `make-mips-interpreter` ($0.192 against
$0.300). Variant B had not run on this model. The predictions below are those of v2, not adjusted to
the smoke. The smoke's trials are not part of the result: all 30 trials are new.

## What changed from v2, and why

Only the model. At Opus list prices the smoke's tokens put the probe at about $3, twice what the
planned cap allows, so the Opus call would probably have stopped after the probe. The user chose to
run the full comparison on Haiku 5.5 first.

## Variants, tasks and model

- A: Claude Code alone. B: emage.code `v13.0.0` (`bcea392795ffd51bd327eb5727f1801f4b766c2c`).
  C: `develop` at `68416c8608c5c784f3fe9714ac4b61f697844579`.
- The first 10 tasks of `docs/benchmarks/tb-subset.json`, in file order, `-k 1`: 30 trials and one
  paid probe trial. Two calls: A against B, then C against the same A.
- Model: Haiku 5.5 (`claude-haiku-5-5`, `--model-tier economy`).

## What is measured

- Primary: cost per task, then input tokens and turns. Guard: mean reward.

## Prediction

1. B costs more than A.
2. C costs less than B.
3. The score difference between the variants stays inside the noise.

## How the result is read

- The rules of v2 hold: ten tasks cannot show a score difference, and `mcp_servers` is read first and
  reported for B and C, server by server.
- Haiku 5.5 costs five times as much for prompts over 100,000 tokens. A cost difference can therefore
  come from passing that line, not only from more tokens. Tokens and turns are reported beside cost.
- The result holds for Haiku 5.5. It does not confirm or refute v2's prediction for Opus 5.5. Its
  tokens per task may be used to plan the budget of an Opus run.
- The subset is not changed (ADR-004, point 4). The run is not repeated to change a result.
