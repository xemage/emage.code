# T1011 — Benchmark runner: refusals and the probe task

**ID:** T1011
**Owner:** devops-engineer
**Status:** done
**Priority:** P1
**Tier:** standard
**Depends on:** T1005
**Affects:** —
**Created:** 2026-12-22
**Based on:** `docs/plans/plan-240-codex-antigravity.md`; `docs/decisions/ADR-019-add-codex-and-antigravity.md`

## Objective

Put the two lessons of plan-239 into the runner: a model refusal is reported as its own class, and the probe task can be chosen.

## Outputs

`scripts/tb-delta.sh`, `scripts/tb_delta_scorecard.py`, `docs/benchmarks/tb-delta-runner.md`, tests

## Acceptance criteria

- A refusal is told apart from an infrastructure error in the scorecard, with the models that answered.
- `--probe-task` names a task of the run; the task set and its order do not change.
