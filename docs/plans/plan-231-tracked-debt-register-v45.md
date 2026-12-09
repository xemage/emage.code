# plan-231 — Tracked-debt register v45

**Created:** 2026-12-09
**Based on:**
- `docs/artifacts/tracked-debt-register-v44.md` (831 ids);
- `docs/plans/plan-229-release-acceptance-record-provenance.md` (Routes, Addendum, Outcome; T957 to T959);
- `docs/plans/plan-230-root-refresh-adr-017.md` (Outcome; T960);
- `docs/decisions/ADR-017-medium-acceptance-record-provenance.md` (accepted 2026-12-09);
- `docs/artifacts/security-review-t959-adr-017-apply-v1.md`.

**Scopes:** `T961`.

## User request (2026-12-09, verbatim)

> run the refresh now
> Then v45

## Facts since v44 (the orchestrator's record)

- **Merges:**

  | MR | Plan | Tasks | Develop |
  |---|---|---|---|
  | !756 | plan-228 | T956 | `fa99b4ab` (register v44; pinned `ac520410`) |
  | !757 | plan-229 | T957, T958, T959 | `0b8b7de0` (pinned `cbb9ff43`; clean suite 3100 OK, skipped=25; pipelines green) |
  | !758 | plan-230 | T960 | `76979ab6` (root refresh; pinned `9b644a0e`; clean suite 3100 OK, skipped=25; pipelines green) |

- **The user's words** (verbatim):
  - plan-228: "v44 go".
  - plan-229: "Settle SEC-T735-06/-07"; then, on the route question, "One ADR for all three (Recommended)"; then, on ADR-017, "Accept with all recommendations (Recommended)". plan-229 and ADR-017's header quote the questions.
  - plan-230: "run the refresh now"; this plan: "Then v45".
- **SEC-T735-07:** fixed by ADR-016 row W2 (SEC-T802-02), commit `018777cb` (plan-157). Registers v7 to v44 carried it as tracked-LOW in batch R; v45 records it as fixed by that commit (a correction of the record, not a change in the range).
- **SEC-T735-06, SEC-T806-01, SEC-T806-02:** fixed by ADR-017 R1 to R5 (T958, `3c8af218`, `7f9708b5`; T959 PASS).
- **SEC-T806-03, SEC-T736-01 (rest):** fixed by T958's pins (`7f9708b5`; T959 PASS).
- **New:** SEC-T959-01 (LOW): the R1 comparison does not name the finding's id and grade. Track. Until a text change is decided, the next release plan's recorded verification also compares the id, grade and question date (T959 interim measure; a next-release checklist point).
- **Root refresh:** T960 emptied the drift; `--print-drift` is `[]` apart from the user's own `.vscode/mcp.json`.
- **ADR-017** applies to every release verdict issued after 2026-12-09 (its Q5): the next release's acceptances of SEC-T660-01 and SEC-T665-01 need the cited section, its commit, the question date and, under D2, the dated statement made before the question.
- **Commit range:** `fa99b4ab..76979ab6`.
- **Ledger:** 0 active, 755 completed before T961.

## The orchestrator's expected delta (for the tech-lead to check, not to copy)

Fixed: SEC-T735-06, SEC-T735-07, SEC-T806-01, SEC-T806-02, SEC-T806-03, SEC-T736-01 (six tracked-LOW → fixed). New: SEC-T959-01 (tracked-LOW). Expected: 832 ids, 704 fixed, 47 accepted, 16 obsolete, 1 open (K-20), 64 tracked-LOW; § 5 of 65. Batch R keeps one id, SEC-T693-07, and its precondition is met. Place SEC-T959-01 in a batch with a due point (suggested: Q, since its interim measure binds the next release plan, or R with the next § Verdict Rules edit; give the reason). Report any difference and whether anything open is above LOW (expected: no).

## Task Decomposition

1. **T961** (tech-lead): write `docs/artifacts/tracked-debt-register-v45.md`, a delta on v44, with the same sections as v44:
   - Counts against v44 that add up; § 5 self-contained with the due-point column; batch R reduced, with its precondition met.
   - § 1.2: search the added lines in `fa99b4ab..76979ab6` for id-like tokens, set against registers v1 to v44.
   - § 4.1: the user's words listed above, verbatim.
   - § 6.1 to § 6.3: as v44, with today's date, 2026-12-09. The next-release checklist gains ADR-017's record duties, and SEC-T959-01's interim comparison is added for the acceptances of SEC-T660-01 and SEC-T665-01.
   - § 7: v44's user actions; no open question unless the record shows one.

## Constraints

- Only the register file changes.
- No `docker`.
- Never open `tests/golden/held-out/`; never read secrets or the user's settings files.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-09)

**T961** (tech-lead): `docs/artifacts/tracked-debt-register-v45.md` (`8652ee3e`).
- **Ids:** 832, of which 704 fixed, 47 accepted, 16 obsolete, 1 open (K-20) and 64 tracked-LOW.
- **Fixed:** SEC-T735-06, SEC-T735-07 (by `018777cb`, a correction of the record), SEC-T806-01, SEC-T806-02, SEC-T806-03 and SEC-T736-01 (whole id: v7's "rest" was the four pins that T958 added).
- **New:** SEC-T959-01.
- **Section 5:** it holds 65 items.
- **Batch R** ("third round") holds SEC-T693-07 and SEC-T959-01. The tech-lead put SEC-T959-01 in R rather than the suggested Q, because its fix is a § Verdict Rules wording change that needs a superseding record. Its interim comparison binds the next release through the new checklist item 54, point 2. The orchestrator accepts this placement.
- **Checklist:** item 54 adds ADR-017's record duties for the next acceptances of SEC-T660-01 and SEC-T665-01. Its point 3, a release-notes mention, is the tech-lead's reading with no source.
- **Severity:** nothing open is above LOW.
- **Commit trailer:** the commit carries the Opus 5.5 trailer instead of the Sonnet one in the brief; the agent states it ran on Opus 5.5.
- **Brief typo:** the T961 brief (copied from T956) said "derivation from v42"; the agent derived from v44, as the plan says.
- **Orchestrator check:** it verified the § 5 sum (65), the § 5 diff (only row R and the totals change) and that every changed or new id is in the register.
- **Tokens:** about 106k against 50k.
