# plan-216 — Tracked-debt register v40

**Created:** 2026-12-07
**Based on:**
- `docs/artifacts/tracked-debt-register-v39.md` (813 ids);
- `docs/plans/plan-215-batch-i.md` (Outcome; T936, T937, T938);
- `docs/artifacts/security-review-t938-batch-i-v1.md` (with the orchestrator's addendum).

**Scopes:** `T939`.

## User request (2026-12-07, verbatim)

> Checv40 go

(Read as "v40 go": the orchestrator had named register v40 as the next step after batch I.)

## Facts since v39 (the orchestrator's record)

- **Merges:**

  | MR | Plan | Tasks | Develop |
  |---|---|---|---|
  | !742 | plan-214 | T935 | `246282f4` (register v39) |
  | !743 | plan-215 | T936, T937, T938 | `57f76788` (pinned `219ce854`; clean suite 3051 OK, skipped=25; pipelines 3161465381 and 3161465360 green) |

- **The user's words for plan-215** (verbatim): "I go".
- **T938** (CONDITIONAL_PASS, C1 closed by the orchestrator's addendum): all 25 batch-I ids fixed or ruled; TL-T753-06 ruled "no reader" (no reader of a target's `files`). New LOW: SEC-T938-01 (the kept-name check compares only the first path component; `.` components pass), SEC-T938-02 (the notice-body scan's `WRITE_OR_DELETE` lacks `unlink`, `truncate`, `dd`, `install`, `find -delete`). Six migration notes for the next release document are in § 4 of the review.
- **CI fix** `94a81fee`: on musl (`unit-tests`, job 18698473117) `fs.realpath` refuses a 40-link chain with ELOOP; the test now accepts either outcome but never a refusal by the hand-hop bound. SEC-T722-02 stays fixed.
- **Runtime proof still pending** at the first `v*` tag pipeline: the hook on the release-gate runner, the drift gate's check, the `release` job's literal host, `refuse_url_specific_tls_keys` with `config --list -z`. The `GIT_SSL_*`/`sslVerify` check ran green on develop pipeline 3161076519 (after !741).
- **SEC-T881-02** stays on hold (the user, 2026-11-21: "Keep the lock (Recommended)").
- **Commit range:** `7d5e53a3..57f76788`.
- **Ledger:** 0 active, 733 completed before T939.

## The orchestrator's expected delta (for the tech-lead to check, not to copy)

| Change | Ids |
|---|---|
| tracked-LOW → fixed | SEC-T725-01, -02, -03, SEC-T762-05, SEC-T780-03, -04, -07, TL-T780-03, -06, SEC-T722-01, -02, -03, -04, -05, TL-T819-04, TL-T780-04, -05, TL-T773-02, -03, -04, SEC-T724-01, TD-T724-01, SEC-T835-03, TD-T888-01 |
| tracked-LOW → obsolete or fixed (tech-lead rules by register precedent) | TL-T753-06 ("no reader") |
| New, tracked-LOW | SEC-T938-01, SEC-T938-02 |

Check each id's v39 status first (SEC-T722-04 may already read partly fixed) and derive the counts from v39 (813 ids: 657 fixed, 47 accepted, 15 obsolete, 1 open K-20, 93 tracked-LOW) and this delta; report any difference. § 5: batch I ends (25 → 0); the tech-lead states which batch the two new ids belong to (owner devops-engineer). Say whether anything open is above LOW (expected: no).

## Task Decomposition

1. **T939** (tech-lead): write `docs/artifacts/tracked-debt-register-v40.md`, a delta on v39, with the same sections as v39:
   - A row for each changed or new id, with source and status.
   - Counts against v39 that add up, and the § 5 batch table.
   - The § 1.2 search of the added lines in `7d5e53a3..57f76788` for id-like tokens, set against registers v1 to v39.
   - § 4.1: the user's words of plan-214 ("X go, then v39"), plan-215 ("I go") and this plan ("Checv40 go"), verbatim.
   - § 6.1: v39's accepted risks, unchanged unless the record says otherwise.
   - § 6.2: carry v39's items; add the six migration notes of the T938 review § 4 for the next release document; the first `v*` tag pipeline as the runtime proof of the tag-job lines; the develop check after !741 as done (pipeline 3161076519).
   - § 6.3: v39's dates, today 2026-12-07 (2027-01-28 token renewal and SEC-T660-01/-T665-01 review, 2027-01-29 TD-T697-07, 2027-03-20 CI image review test, 2027-11-30 `WIKI_TOKEN` expiry).
   - § 7: v39's user actions and open questions (the route of SEC-T932-03; the SEC-T702-09 record question); SEC-T881-02 on hold.

## Constraints

- Only the register file changes.
- No `docker`.
- Never open `tests/golden/held-out/`; never read secrets or the user's settings files.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-07)

**T939** (tech-lead): `docs/artifacts/tracked-debt-register-v40.md` (`8db2bfa5`). 815 ids: 681 fixed, 47 accepted, 16 obsolete (TL-T753-06 added, "no reader", by the precedent of v26 and v39), 1 open (K-20), 70 tracked-LOW; § 5 holds 71 items. Batch I ended (25 → 0); the new LOW ids SEC-T938-01 and SEC-T938-02 form the new batch AC ("Installer, second round", devops-engineer), since an ended letter is not reused. The six T938 migration notes are next-release checklist item 53. Nothing open is above LOW. Differences from the expected delta: none in ids or counts; SEC-T722-04 read plain tracked-LOW in v39 (not "partly fixed"); SEC-T938-02's command list follows the review (it includes `shred`). The orchestrator checked every one of the 27 rows' status and the § 5 sum. About 121k tokens against 50k.
