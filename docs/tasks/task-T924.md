# T924 — Brave pin bump to 2.2.0

**ID:** T924
**Owner:** devops-engineer
**Status:** done
**Priority:** P2
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2026-11-29
**Completed:** 2026-11-29
**Based on:**
- `docs/plans/plan-209-brave-2-2-0-pin-bump.md`
- The user's answer of 2026-11-29, verbatim: "Bump"

## 1. What and why

Carry out plan-209 § Task Decomposition item 1.

## 2. Output

The edits, committed on `agent/devops-engineer/T924`.

## 3. Constraints

- Every commit message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- No ledger, brief or plan edits.
- No push, merge, tag or release.
- No `docker`.
- Never open `tests/golden/held-out/`.
- Never read secrets or the user's settings files.
- Do not run the Brave server and do not use an API key.
- Token budget: 80k.

## 4. Acceptance criteria

See plan-209 § Task Decomposition. These must pass: `validate-tasks.py`, `test_link_integrity`, `test_team_health*`, `test_mcp_package_pins`, `test_pin_bump_checklist`, `sync.mjs --root implementation --check` and `generate-registry.py --check`.

## 5. Blocker protocol

Report each blocker with its type and severity.
