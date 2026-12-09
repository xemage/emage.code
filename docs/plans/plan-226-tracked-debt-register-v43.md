# plan-226 — Tracked-debt register v43

**Created:** 2026-12-09
**Based on:**
- `docs/artifacts/tracked-debt-register-v42.md` (827 ids);
- `docs/plans/plan-224-tracked-debt-register-v42.md` (Outcome; T951);
- `docs/plans/plan-225-batch-ac-close-decision.md` (T952).

**Scopes:** `T953`.

## User request (2026-12-09, verbatim)

> v43 go.
> Afterwards, show the list of Batches, Scope, Items, Owner and when it's due and recommend the best next Batch

The second sentence is for the orchestrator's report after the merge; it adds nothing to the register's scope.

## Facts since v42 (the orchestrator's record)

- **Merges:**

  | MR | Plan | Tasks | Develop |
  |---|---|---|---|
  | !752 | plan-224 | T951 | `8323d603` (register v42; pinned `8a147b7b`; clean suite 3073 OK, skipped=25; pipelines green) |
  | !753 | plan-225 | T952 | `41e67bea` (pinned `816bf4fa`; clean suite 3073 OK, skipped=25; pipelines green) |

- **The user's words** (verbatim): plan-224 "v42 go"; plan-225 "Close batch AC"; this plan "v43 go." (with the report request above).
- **plan-225 (T952):** the user answers v42 § 7 question 1 with option (a): batch AC is closed as an active effort; no round 4; SEC-T950-01 and -02 stay tracked-LOW, worked as ordinary maintenance when their v42 § 5 trigger fires.
- **No code change** in the range; docs only. No new finding, no status change.
- **Runtime proof still pending** at the first `v*` tag pipeline: item 52 points 17 and 18.
- **SEC-T881-02** stays on hold (the user, 2026-11-21: "Keep the lock (Recommended)").
- **Commit range:** `8323d603..41e67bea`.
- **Ledger:** 0 active, 747 completed before T953.

## The orchestrator's expected delta (for the tech-lead to check, not to copy)

No id changes status; no new id. Expected: 827 ids, 691 fixed, 47 accepted, 16 obsolete, 1 open (K-20), 72 tracked-LOW; § 5 of 73 with the same batch sizes as v42. Batch AC keeps its two ids, marked closed as an effort (maintenance only), or the register moves them to another maintenance batch with a reason. Report any difference, and say whether anything open is above LOW (expected: no).

## Task Decomposition

1. **T953** (tech-lead): write `docs/artifacts/tracked-debt-register-v43.md`, a delta on v42, with the same sections as v42:
   - Counts against v42 that add up, and the § 5 batch table. In § 5, give each batch's **due point** explicitly in its own column (e.g. "before the next release", "at the first `v*` tag pipeline", "on trigger: …", "on hold", "user"), so the table can be read without earlier registers. Where v42 says "as v37", resolve it from the earlier register.
   - The § 1.2 search of the added lines in `8323d603..41e67bea` for id-like tokens, set against registers v1 to v42.
   - § 4.1: the user's words listed above, verbatim.
   - § 6.1 to § 6.3: as v42; today 2026-12-09.
   - § 7: v42's user actions; question 1 answered by plan-225; no other open question unless the record shows one.

## Constraints

- Only the register file changes.
- No `docker`.
- Never open `tests/golden/held-out/`; never read secrets or the user's settings files.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-09)

**T953** (tech-lead): `docs/artifacts/tracked-debt-register-v43.md` (`c7f84e5e`). 827 ids: 691 fixed, 47 accepted, 16 obsolete, 1 open (K-20), 72 tracked-LOW; no new id, no status change. § 5 holds 73 items with v42's batch sizes and is now self-contained: every batch's ids, owner and due point are written out, rebuilt from registers v12 to v42. Batch AC is kept under its label, closed as an effort (plan-225). Due points: Q and V are release conditions; X's SEC-T932-03 and SEC-T947-01, -02 are due at the first `v*` tag pipeline; P and AB are checked at release preparation; SEC-T881-02 is on hold; U is the user's; the rest are on trigger. Points the register adds: batch R cannot start until the route of SEC-T735-06/-07 is settled (carried since v12, never ruled); SEC-T934-01/-02 have no recorded trigger, so the register's reading is marked as such. Nothing open is above LOW. The orchestrator checked the counts and the § 5 sum (73), and traced 17 of the rebuilt ids to their first register; four that sit beside a `fixed` mark there are named as residuals of other ids and are open. About 109k tokens against 50k (the agent reported 48k).
