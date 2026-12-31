# T1013 — Smaller sessions on Claude Code

**ID:** T1013
**Owner:** orchestrator
**Status:** done
**Priority:** P1
**Tier:** standard
**Depends on:** T1005
**Affects:** —
**Created:** 2026-12-22
**Based on:** `docs/plans/plan-240-codex-antigravity.md` (§ Why T1013); `docs/benchmarks/tb-delta-pilot-v2.md`

## Objective

Send less on every turn without removing a function: `alwaysLoad: false` for every MCP server, and `disable-model-invocation: true` for the commands that only the user starts.

## Outputs

The generator, 14 command sources, `scripts/context_size.py`, its test and ceiling.

## Acceptance criteria

- Commands that agents are told to run stay visible to the model.
- The size check counts the descriptions of agents, skills and commands.
- The effect is measured with `/context`.
