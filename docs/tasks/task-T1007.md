# T1007 — Installer for Codex and Antigravity

**ID:** T1007
**Owner:** devops-engineer
**Status:** done
**Priority:** P1
**Tier:** standard
**Depends on:** T1006
**Affects:** —
**Created:** 2026-12-22
**Based on:** `docs/plans/plan-240-codex-antigravity.md`; `docs/decisions/ADR-019-add-codex-and-antigravity.md`

## Objective

Implement ADR-019 D6 in `scripts/install.sh` and a Python helper.

## Outputs

`scripts/install.sh`, helper scripts, `scripts/render_installed_agents.py`, `Makefile`, tests

## Acceptance criteria

- A user's own file in `.agents/` or `.codex/` is never changed or deleted, in any mode.
- A second run changes nothing; `--update` removes only recorded files that emage.code no longer ships.
- Codex alone, Antigravity alone, both in either order, and `all` work.
- Every refusal happens before the first write.
