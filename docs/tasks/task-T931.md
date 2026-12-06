# T931 — Batch X part B: clone and fetch CA pins, pin-test hardening (SEC-T756-02 rest, SEC-T920-03, -04, SEC-T918-01 to -05)

**ID:** T931
**Owner:** devops-engineer
**Status:** done
**Priority:** P2
**Tier:** standard
**Depends on:** T930
**Affects:** —
**Created:** 2026-12-06
**Completed:** 2026-12-06
**Based on:**
- `docs/plans/plan-212-batch-x.md`
- The user's words of 2026-12-06, verbatim: "Then batch X"; and the three question-dialog answers quoted in plan-212 § User decisions

## 1. What and why

Carry out plan-212 § Task Decomposition item 2.

## 2. Output

The edits, committed on `agent/devops-engineer/T930` after T930.

## 3. Constraints

- Every commit message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- No ledger, brief or plan edits.
- No push, merge, tag or release.
- No `docker`.
- Never open `tests/golden/held-out/`.
- Never read secrets or the user's settings files.
- No change to runners, project settings or CI variables.
- Token budget: 120k.

## 4. Acceptance criteria

See plan-212 § Task Decomposition. These must pass: `validate-tasks.py`, `test_link_integrity`, `test_team_health*`, `scorecard.py --check`, `test_ci_hash_pins`, `test_sync_wiki_ca`, `test_sync_wiki_redirects`, the `test_publish_release*` tests, the new tests, and the GitLab CI lint. Every removed or loosened assertion has a stated replacement. Mutations (on a copy, with `timeout` and `ulimit -v`) show each new pin catches its target.

## 5. Blocker protocol

Report each blocker with its type and severity.
