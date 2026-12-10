# plan-228 — Tracked-debt register v44

**Created:** 2026-12-09
**Based on:**
- `docs/artifacts/tracked-debt-register-v43.md` (827 ids);
- `docs/plans/plan-227-batch-v-fifth-round.md` (Outcome; T954, T955);
- `docs/artifacts/security-review-t955-batch-v-fifth-round-v1.md`.

**Scopes:** `T956`.

## User request (2026-12-09, verbatim)

> v44 go

## Facts since v43 (the orchestrator's record)

- **Merges:**

  | MR | Plan | Tasks | Develop |
  |---|---|---|---|
  | !754 | plan-226 | T953 | `7f6812bc` (register v43; pinned `2813d81b`) |
  | !755 | plan-227 | T954, T955 | `c475f038` (pinned `7f683b6e`; clean suite 3090 OK, skipped=25; pipelines green) |

- **The user's words** (verbatim): plan-227 "V go"; this plan "v44 go".
- **plan-227 (T954, T955):** `scripts/verify-release-docs.py` changed (`5caeb3e2`, `db013067`); SEC-T900-02, -04 and -06 fixed; the T955 review (PASS) minted SEC-T955-01 to -04 (LOW), all fixed in the same MR (`db013067`). The CI hash pin of the script was updated in `7f683b6e` after the first suite failed 26 pin tests (recorded in the review addendum and the plan Outcome). Accepted deviations: a link whose text is only code stays unchecked; the parser path is skipped when the regex path reports "cannot check".
- **Batch V** is empty after plan-227, so its release condition is met.
- **Runtime proof still pending** at the first `v*` tag pipeline: item 52 points 17 and 18.
- **SEC-T881-02** stays on hold.
- **Commit range:** `7f6812bc..c475f038`.
- **Ledger:** 0 active, 750 completed before T956.

## The orchestrator's expected delta (for the tech-lead to check, not to copy)

SEC-T900-02, -04, -06: tracked-LOW → fixed. SEC-T955-01 to -04: new, minted and fixed in the range. Expected: 831 ids, 698 fixed, 47 accepted, 16 obsolete, 1 open (K-20), 69 tracked-LOW; § 5 of 70, batch V ended (0 items). Report any difference, and say whether anything open is above LOW (expected: no).

## Task Decomposition

1. **T956** (tech-lead): write `docs/artifacts/tracked-debt-register-v44.md`, a delta on v43, with the same sections as v43:
   - Counts against v43 that add up; the § 5 batch table kept self-contained, with the due-point column as in v43; batch V marked ended.
   - The § 1.2 search of the added lines in `7f6812bc..c475f038` for id-like tokens, set against registers v1 to v43.
   - § 4.1: the user's words listed above, verbatim.
   - § 6.1 to § 6.3: as v43; today 2026-12-09; item 52 updated for the batch V fix (release condition met).
   - § 7: v43's user actions and open questions, unchanged unless the record shows otherwise.

## Constraints

- Only the register file changes.
- No `docker`.
- Never open `tests/golden/held-out/`; never read secrets or the user's settings files.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-09)

**T956** (tech-lead): `docs/artifacts/tracked-debt-register-v44.md` (`1d015368`). 831 ids: 698 fixed, 47 accepted, 16 obsolete, 1 open (K-20), 69 tracked-LOW. SEC-T900-02, -04 and -06 move from tracked-LOW to fixed; SEC-T955-01 to -04 are new and fixed in the same MR. § 5 holds 70 items; batch V is ended (0 items, release condition met); every other row is v43's. Release conditions left before the next release: batch Q. Nothing open is above LOW; no question is open for the user. The § 1.2 search found 11 id-like tokens in the 703 added lines, 4 new (SEC-T955-01 to -04) and 7 known. The orchestrator checked the counts against v43, the § 5 sum and the § 5 diff (only row V and the totals change). About 79k tokens against 50k.
