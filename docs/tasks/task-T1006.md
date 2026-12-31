# T1006 — Generator and manifests for Codex and Antigravity

**ID:** T1006
**Owner:** orchestrator
**Status:** done
**Priority:** P1
**Tier:** standard
**Depends on:** T1005
**Affects:** —
**Created:** 2026-12-22
**Based on:** `docs/plans/plan-240-codex-antigravity.md`; `docs/decisions/ADR-019-add-codex-and-antigravity.md`

## Objective

Implement ADR-019 D1 to D5 in `implementation/scripts/sync.mjs`, the manifests, the schema, the registry and the tests.

## Outputs

the generator, two manifests, `implementation/.codex/`, `implementation/.agents/`, tests

## Acceptance criteria

- The generated files of the four existing platforms do not change.
- The Codex configuration validates against the vendor's schema.
- Every agent's limits are enforced or stated (ADR-019 D3).
