# T927 — Batch X: TLS trust of the token-bearing Python calls

**ID:** T927
**Owner:** devops-engineer
**Status:** done
**Priority:** P2
**Tier:** standard
**Depends on:** —
**Affects:** —
**Created:** 2026-12-05
**Completed:** 2026-12-05
**Based on:**
- `docs/plans/plan-210-batch-x-token-tls-follow-ups.md`
- The user's words of 2026-12-05, verbatim: "continue with the next best step"

## 1. What and why

Carry out plan-210 § Task Decomposition item 1.

## 2. Output

The edits, committed on `agent/devops-engineer/T927`.

## 3. Constraints

- Every commit message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- No ledger, brief or plan edits.
- No push, merge, tag or release.
- No `docker`.
- Never open `tests/golden/held-out/`.
- Never read secrets or the user's settings files.
- Token budget: 100k.

## 4. Acceptance criteria

See plan-210 § Task Decomposition. These must pass: `validate-tasks.py`, `test_link_integrity`, `test_team_health*`, `scorecard.py --check`, `test_ci_hash_pins`, the `test_publish_release*` tests, the new tests, `test_verify_release_docs`, `test_pin_bump_checklist`, and the GitLab CI lint.

## 5. Blocker protocol

Report each blocker with its type and severity.
