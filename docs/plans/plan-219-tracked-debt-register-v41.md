# plan-219 — Tracked-debt register v41

**Created:** 2026-12-07
**Based on:**
- `docs/artifacts/tracked-debt-register-v40.md` (815 ids);
- `docs/plans/plan-217-batch-ac.md` (Outcome; T940, T941) and `docs/artifacts/security-review-t941-batch-ac-v1.md`;
- `docs/plans/plan-218-batch-ac-round-2.md` (Outcome; T942, T943) and `docs/artifacts/security-review-t943-batch-ac-round-2-v1.md`.

**Scopes:** `T944`.

## User request (2026-12-07, verbatim)

> v41 go

## Facts since v40 (the orchestrator's record)

- **Merges:**

  | MR | Plan | Tasks | Develop |
  |---|---|---|---|
  | !744 | plan-216 | T939 | `92d0339b` (register v40) |
  | !745 | plan-217 | T940, T941 | `b4e3fa76` (pinned `b772baf6`; clean suite 3055 OK, skipped=25; pipelines green) |
  | !746 | plan-218 | T942, T943 | `006ff0b9` (pinned `cdd30094`; clean suite 3060 OK, skipped=25; pipelines green) |

- **The user's words** (verbatim): plan-216 "Checv40 go"; plan-217 "AC go"; plan-218 "second batch AC round"; this plan "v41 go".
- **T941** (CONDITIONAL_PASS, C1 met by plan-217's Outcome): SEC-T938-01, SEC-T938-02 fixed. New LOW SEC-T941-01, -02, -03.
- **T943** (CONDITIONAL_PASS, C1 met by plan-218's Outcome): SEC-T941-01, -02, -03 fixed. New LOW SEC-T943-01 to -05.
- **The orchestrator's recommendation to the user** (2026-12-07): stop further source-scan rounds on batch AC (diminishing returns; the runtime snapshot tests are the real control); the user has not ruled on it. Record this in § 7 as an open choice, not a decision.
- **Runtime proof still pending** at the first `v*` tag pipeline: as v40 (item 52 point 17).
- **SEC-T881-02** stays on hold (the user, 2026-11-21: "Keep the lock (Recommended)").
- **Commit range:** `92d0339b..006ff0b9`.
- **Ledger:** 0 active, 738 completed before T944.

## The orchestrator's expected delta (for the tech-lead to check, not to copy)

| Change | Ids |
|---|---|
| tracked-LOW → fixed | SEC-T938-01, SEC-T938-02 |
| New, fixed | SEC-T941-01, SEC-T941-02, SEC-T941-03 |
| New, tracked-LOW (batch AC) | SEC-T943-01, -02, -03, -04, -05 |

Derive the counts from v40 (815 ids: 681 fixed, 47 accepted, 16 obsolete, 1 open K-20, 70 tracked-LOW) and this delta; report any difference. Expected: 823 ids, 686 fixed, 73 tracked-LOW; § 5 batch AC holds the five SEC-T943 ids. Say whether anything open is above LOW (expected: no).

## Task Decomposition

1. **T944** (tech-lead): write `docs/artifacts/tracked-debt-register-v41.md`, a delta on v40, with the same sections as v40:
   - A row for each changed or new id, with source and status.
   - Counts against v40 that add up, and the § 5 batch table.
   - The § 1.2 search of the added lines in `92d0339b..006ff0b9` for id-like tokens, set against registers v1 to v40.
   - § 4.1: the user's words listed above, verbatim.
   - § 6.1: v40's accepted risks, unchanged unless the record says otherwise.
   - § 6.2: carry v40's items (batch AC is test-only; no migration note expected — say so if none).
   - § 6.3: v40's dates, today 2026-12-07.
   - § 7: v40's user actions and open questions, plus the open choice on further batch AC rounds.

## Constraints

- Only the register file changes.
- No `docker`.
- Never open `tests/golden/held-out/`; never read secrets or the user's settings files.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-07)

**T944** (tech-lead): `docs/artifacts/tracked-debt-register-v41.md` (`a119209b`). 823 ids: 686 fixed, 47 accepted, 16 obsolete, 1 open (K-20), 73 tracked-LOW; § 5 holds 74 items (batch AC 5: SEC-T943-01 to -05). SEC-T938-01, -02 fixed from tracked-LOW; SEC-T941-01, -02, -03 minted and fixed in the range (v15 precedent). Nothing open is above LOW. No difference from the expected delta in ids or counts. One correction to this plan: batch AC was not test-only; round 1 (`21def5ea`) changed `scripts/authoring-only-paths.py`, so a hand-built manifest with a `.` component or a kept name at any depth is now refused; the register extends next-release checklist item 53 point 1 with this (still 37 numbers). § 7 question 1 records the orchestrator's recommendation to stop further batch AC scan rounds as an open choice for the user. The orchestrator checked every one of the ten ids' rows and the § 5 sum. About 102k tokens against 50k.
