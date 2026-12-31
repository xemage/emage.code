# Prediction for the comparison on Opus 5.5, v4 (written before that run)

**Ref:** T1003 (plan-239, Addendum 4, 2026-12-22). Replaces `docs/benchmarks/tb-delta-prereg-v2.md` for
the Opus run; v2 and v3 stay unchanged. Runbook: `docs/benchmarks/tb-delta-pilot-runbook-v1.md`, with
the values of Addendum 4.

It is not changed afterwards. The run is not repeated to change a result.

## What was known when this was written

The same comparison on Haiku 5.5 (`docs/benchmarks/tb-delta-pilot-v1.md`): total cost A $0.469,
B $0.357, C $0.344; without `make-mips-interpreter` A $0.090, B $0.225, C $0.172; B and C each cost
more than A on 9 of 10 tasks; solved 8, 7 and 7. No Opus 5.5 trial has run.

## What changed from v2, and why

1. **The order of the tasks.** The set is the same ten tasks; `make-mips-interpreter` moves from first to
   last. The budget guard probes the first task and multiplies its cost by 20. On this task that would
   stop the call although the whole run is estimated far below the limit. The probe is now
   `git-leak-recovery`. This makes the guard after the probe weak, because that task is cheap; the
   guard after arm A and the limit at the provider stay.
2. **Prediction 4 is new.** It comes from the Haiku result, which is why it is written down here first.

## Variants, tasks and model

- A: Claude Code alone. B: emage.code `v13.0.0` (`bcea392795ffd51bd327eb5727f1801f4b766c2c`).
  C: `develop` at `68416c8608c5c784f3fe9714ac4b61f697844579`.
- Tasks, in this order: `git-leak-recovery`, `kv-store-grpc`, `pypi-server`, `install-windows-3-11`,
  `configure-git-webserver`, `crack-7z-hash`, `fix-code-vulnerability`, `dna-assembly`,
  `protein-assembly`, `make-mips-interpreter`. One round: 30 trials and one paid probe trial.
- Model: Opus 5.5 (`claude-opus-5-5`, `--model-tier frontier`), 2 trials at a time.

## Prediction

1. B costs more than A (mean cost per task, as in v2).
2. C costs less than B (mean cost per task, as in v2).
3. The score difference between the variants stays inside the noise (as in v2).
4. B costs more than A on at least 7 of the 10 tasks, and so does C.

## How the result is read

- Predictions 1 and 2 are read on the mean cost per task. The median, the totals without
  `make-mips-interpreter`, input tokens and turns are reported beside it and do not replace it.
- `mcp_servers` is read first and reported for B and C, server by server.
- Ten tasks and one round cannot show a score difference, and one task can turn a cost total.
- A trial that the model refuses counts with the reward it gets and is named in the report. A trial
  answered in part by another model is named too.
- The subset is not changed (ADR-004, point 4).
