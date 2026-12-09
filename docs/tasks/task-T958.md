# T958 — Apply ADR-017 (rows R1 to R5), pins and mutations; SEC-T806-03 and SEC-T736-01 rest

**ID:** T958
**Owner:** backend-developer
**Status:** done
**Priority:** P2
**Tier:** standard
**Depends on:** T957
**Affects:** —
**Created:** 2026-12-09
**Completed:** 2026-12-09
**Based on:**
- `docs/plans/plan-229-release-acceptance-record-provenance.md` § Addendum, item 2
- `docs/decisions/ADR-017-medium-acceptance-record-provenance.md` (accepted 2026-12-09)

## 1. What and why

Apply the accepted ADR-017 as plan-229 § Addendum item 2 states.

## 2. Output

Commits on `agent/backend-developer/T958`:
- the source edits;
- the ADR header notes;
- the test changes;
- the regenerated mirrors and registry;
- the declared root drift.

## 3. Constraints

- Edit sources only under `implementation/knowledge/`. Never hand-edit `implementation/.<platform>/` or the top-level platform folders; regenerate them.
- Change no row text beyond ADR-017. Loosen no existing rule or pin.
- Every commit message ends with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- No push, merge, tag or release. No `docker`.
- Never open `tests/golden/held-out/`. Never read secrets or the user's settings files.
- Run mutations on a copy, with `timeout` and `ulimit -v`.
- Token budget: 150k.

## 4. Acceptance criteria

- Every R1 to R5 new text occurs verbatim in the source and in every mirror.
- Every changed pin fails on its mutation.
- These pass, and the full `tests/run.py` passes: `make verify` (or `sync.mjs --check`), `generate-registry.py --check`, `validate-tasks.py`, `test_link_integrity`, `test_team_health*`, `scorecard.py --check`.

## 5. Blocker protocol

Report each blocker with its type and severity.
