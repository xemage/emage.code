# plan-236 — Tracked-debt register v47

**Created:** 2026-12-12
**Based on:**
- `docs/artifacts/tracked-debt-register-v46.md` (842 ids);
- `docs/plans/plan-234-batch-ad-image-and-pin-bumps.md` (Addenda 1 to 3, Outcome; T976 to T978);
- `docs/plans/plan-235-batch-x-silent-ca-check.md` (Addendum 1, Outcome; T979, T980);
- `docs/artifacts/security-review-t978-batch-ad-v1.md`, `docs/artifacts/security-review-t980-batch-x-silent-check-v1.md`, `docs/artifacts/gitlab-mcp-3-1-2-named-tool-review-v1.md`.

**Scopes:** `T981`.

## User request (2026-12-12, verbatim)

> v47 go

## Facts since v46 (the orchestrator's record)

- **Merges:**

  | MR | Plan | Tasks | Develop |
  |---|---|---|---|
  | !764 | plan-233 | T975 | `b1ee7412` (register v46) |
  | !765 | plan-234 | T976, T977, T978 | `d9ebedfc` (pinned `1f1410aa`) |
  | !766 | plan-235 | T979, T980 | `bcd67801` (pinned `15bb9204`) |

- **The user's words** (verbatim): plan-234: "AD go"; "Approve (Recommended)"; "3.1.2 (Recommended)"; "Refresh the root in this MR (Recommended)". plan-235: "X go" (the design decision of 2026-12-08, plan-222: "Decision: Replace them with one silent check"). This plan: "v47 go".
- **Statuses ruled by the reviews** (see each plan's Outcome):
  - T978 (CONDITIONAL_PASS, C1 to C3 met before the merge): SEC-T973-01 fixed; SEC-T973-02 fixed (C2 met: Node v24.24.0 ran); SEC-T973-03 partly fixed (stays tracked-LOW in AD, deadline 2027-03-19, a fixed date); SEC-T904-01 fixed; TL-T962-01 fixed. New: SEC-T978-01, SEC-T978-02, SEC-T978-03 (`SECURITY:LOW`). SEC-T978-02 was shown by the job logs before the merge (plan-234 Outcome: `apk add openssl` upgrades `libssl3` / `libcrypto3` to 3.5.10); rule its status. SEC-T904-03's trigger fired in plan-234 (O-1).
  - T980 (PASS): SEC-T947-01 fixed; SEC-T947-02 a, b, d fixed or closed, c narrowed and tracked-LOW; SEC-T934-01 fixed (residue accepted, no id open); SEC-T934-02 fixed; SEC-T904-03 fixed. New: SEC-T980-01, SEC-T980-02 (`SECURITY:LOW`, batch X).
- **Root refresh:** done inside MR !765 (5 paths); `--print-drift` `[]` since.
- **Release-gate runner:** no `allowed_images` change (the python digest did not move). The silent CA check first runs there at the next probe tag.
- **Suite counts:** since the devcontainer restart of 2026-12-12 the orchestrator's clean runs show 3087 to 3090 tests with 13 or 14 skipped instead of about 3100 with 24 or 25: `CWSO_JWT_SECRET` is not in the shell, so three live CWSO classes skip in `setUpClass` (one skip per class). Develop showed the same in the same environment.
- **Commit range:** `b1ee7412..bcd67801`.
- **Ledger:** 0 active, 773 completed before T981.

## The orchestrator's expected delta (for the tech-lead to check, not to copy)

- **Fixed (tracked-LOW → fixed):** SEC-T973-01, SEC-T973-02, SEC-T904-01, TL-T962-01, SEC-T947-01, SEC-T934-01, SEC-T934-02, SEC-T904-03. **SEC-T947-02:** one id with parts; a, b, d done, c open: rule whether the id stays tracked-LOW (narrowed) or is split.
- **New:** SEC-T978-01, SEC-T978-03, SEC-T980-01, SEC-T980-02 tracked-LOW; SEC-T978-02 new, fixed by the evidence or tracked (rule it).
- **Accepted:** unchanged (SEC-T660-01, SEC-T665-01 for v13.0.0 only).
- **Batches:** AD keeps SEC-T973-03 only (rename or keep); X keeps SEC-T881-02 (on hold), SEC-T947-02 c, SEC-T980-01, SEC-T980-02; Y loses SEC-T904-01, SEC-T904-03, TL-T962-01 (rule what remains); place SEC-T978-01 and -03 (suggested: SEC-T978-01 with the next release document's 3.x migration item, Q; SEC-T978-03 on trigger). Report any difference and whether anything open is above LOW (expected: no).
- **Checklist (§ 6.2, the release after v13.0.0):** item 52 point 18.2 is replaced by: the next probe tag is the first run of the silent CA check on the release-gate runner; a new item for the GitLab 3.x migration note (the five removed settings; SEC-T978-01's `update_protected_branch` note); items 19, 35, 50 met for the AD bumps, to repeat at the release commit as their text says.

## Task Decomposition

1. **T981** (tech-lead): write `docs/artifacts/tracked-debt-register-v47.md`, a delta on v46, with the same sections as v46:
   - Counts against v46 that add up; § 5 self-contained with the due-point column.
   - § 1.2: search the added lines in `b1ee7412..bcd67801` for id-like tokens, set against registers v1 to v46.
   - § 4.1: the user's words listed above, verbatim.
   - § 6.1 to § 6.3 with today's date, 2026-12-12; § 6.2 stays the checklist for the release after v13.0.0, changed as above.
   - § 7: v46's user actions, updated (the user's main checkout is current again; no runner action from AD); no open question unless the record shows one.

## Constraints

- Only the register file changes.
- No `docker`.
- Never open `tests/golden/held-out/`; never read secrets or the user's settings files.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-12)

**T981** (tech-lead): `docs/artifacts/tracked-debt-register-v47.md` (`8c1d74ee`).
- **Ids:** 847, of which 719 fixed, 47 accepted, 16 obsolete, 1 open (K-20) and 64 tracked-LOW. Section 5 holds 65 items.
- **Fixed (9):** SEC-T973-01, SEC-T973-02, SEC-T904-01, TL-T962-01, SEC-T947-01, SEC-T934-01, SEC-T934-02, SEC-T904-03, and the new SEC-T978-02 (shown by the job logs; limit: the tag job `main-develop-drift-gate` was not observed).
- **New tracked-LOW (4):** SEC-T978-01 and SEC-T978-03 in **Y** (technical-writer text), SEC-T980-01 and SEC-T980-02 in **X**. SEC-T947-02 stays one id, narrowed to part c, in X.
- **Batches:** X 4 (SEC-T881-02 on hold, SEC-T947-02 c, SEC-T980-01, -02); Y 2; AD 1 (SEC-T973-03, fixed date 2027-03-19).
- **Checklist (§ 6.2):** item 52 point 18.2 is now the probe-tag proof of the silent CA check on the release-gate runner (a release condition); new item 55, the GitLab 3.x migration note (five removed settings; `modify` leaves `update_protected_branch`, `rebase_merge_request` and `update_file_patch` unblocked; Node `>=20.0.0`); items 19, 35, 50 met for AD, repeated at the release commit. 39 numbers, 38 live.
- **Dates:** `test_ci_hash_pins` passes through 2027-04-11 and fails from 2027-04-12 (T978's "2027-04-11" is one day off).
- **Severity:** nothing open is above LOW. No user question open.
- **Differences from the expected delta, accepted with the agent's reasons:** SEC-T978-02 fixed; SEC-T978-01 in Y not Q (its release-document deadline is carried by item 55); Y continues; AD keeps its letter; item 52 point 18.2 is a release condition; item 55 gains two points from T978.
- **Orchestrator check:** totals, the section 5 sum (65, row by row) and every new or changed id present.
- **Tokens:** the harness counts about 157k against 100k.
