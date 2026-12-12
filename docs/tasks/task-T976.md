# T976 — Batch AD: GitLab MCP pin and CI image bumps

**ID:** T976
**Owner:** devops-engineer
**Status:** done
**Priority:** P1
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2026-12-12
**Completed:** 2026-12-12
**Based on:**
- `docs/plans/plan-234-batch-ad-image-and-pin-bumps.md`
- The user's request of 2026-12-12, verbatim: "AD go"

## 1. What and why

See plan-234 § Task Decomposition, item for T976, and § Upstream facts.

## 2. Output

Commits on `agent/devops-engineer/T976`: source pin, CI images and package pins, PREREQUISITES text, regenerated mirrors and registry, tests; a named-tool review note in the commit body or a short artifact.

## 3. Constraints

- Every commit message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- No push, merge, tag or release.
- No ledger, brief or plan edits.
- No `docker`; registry and npm metadata only.
- No change to runners, hosts, CI variables or project settings.
- Never open `tests/golden/held-out/`; never read secrets or the user's settings files.
- Token budget: 150k.

## 4. Acceptance criteria

- Each finding in scope is addressed or reported as a blocker, with evidence.
- These pass: `validate-tasks.py`, `test_link_integrity` and `test_team_health*`; for T976 also the full suite and the drift gates.

## 5. Blocker protocol

Report each blocker with its type and severity.
