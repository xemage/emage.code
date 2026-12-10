# plan-214 — Tracked-debt register v39

**Created:** 2026-12-06
**Based on:**
- `docs/artifacts/tracked-debt-register-v38.md` (808 ids);
- `docs/plans/plan-212-batch-x.md` (Outcome; T930, T931, T932);
- `docs/artifacts/security-review-t932-batch-x-v1.md`;
- `docs/plans/plan-213-batch-x-round-2.md` (Outcome; T933, T934);
- `docs/artifacts/security-review-t934-batch-x-round-2-v1.md`.

**Scopes:** `T935`.

## User request (2026-12-06, verbatim)

> X go, then v39

(Batch X round 2 is plan-213, merged. This plan is the "then v39".)

## Facts since v38 (the orchestrator's record)

- **Merges:**

  | MR | Plan | Tasks | Develop |
  |---|---|---|---|
  | !739 | plan-211 | T929 | `9deb1897` (register v38) |
  | !740 | plan-212 | T930, T931, T932 | `3ad1c589` (pinned `5fbced08`; clean suite 3004 OK, skipped=25) |
  | !741 | plan-213 | T933, T934 | `7d5e53a3` (pinned `2bbc7980`; clean suite at `0678f9b7` 3020 OK, skipped=24, the two active rows being the reason for one fewer skip; pipelines 3161039158 and 3161039134 green) |

- **User decisions of 2026-12-06** (question dialog, verbatim): SEC-T928-05 "Literal gitlab.com (Recommended)"; TD-T929-01 "Document Planner role (Recommended)", "Name cause on 401/403 (Recommended)", "Drop allow_failure (Recommended)"; SEC-T920-03 "Pipeline hook (Recommended)".
- **T932** (PASS): fixed SEC-T928-05, TD-T929-01, SEC-T756-02 (rest), SEC-T918-01 to -04, SEC-T920-03 (CA path); SEC-T918-05 obsolete (non-finding); SEC-T920-04 partly fixed (the `publish-release.py` remainder). New LOW: SEC-T932-01, SEC-T932-02, SEC-T932-03 (the clone's CA file is not observed).
- **T934** (PASS): SEC-T932-01, SEC-T932-02 and the SEC-T920-04 remainder fixed. New LOW: SEC-T934-01 (`GIT_SSL_VERSION`, `GIT_SSL_CIPHER_LIST`, `http.sslVersion`, `http.sslCipherList` not covered), SEC-T934-02 (the pin tripwires are closed sets; CONTRIBUTING.md wording was corrected by the orchestrator in the closeout commit).
- **Runtime proof (plan-212):** the `pre_get_sources_script` hook ran before the clone on the `dind` and `docker` runners (jobs 18693688039, 18693688044); `main-develop-drift-check` job 18694062825 and `wiki-sync` job 18694062827 on develop pipeline 3160704245 ("13 ok, 0 failed"). **Pending:** the new `GIT_SSL_*`/`sslVerify` check on the first develop push after !741 (pipeline 3161076519; the orchestrator adds its result to the Outcome of this plan if known before T935 starts); the three tag jobs (hook on the release-gate runner, the drift gate's check, the `release` job's literal host, `refuse_url_specific_tls_keys` and `config --list -z`) at the first `v*` tag pipeline.
- **SEC-T881-02** stays on hold (the user, 2026-11-21: "Keep the lock (Recommended)").
- **Commit range:** `70c0bd35..7d5e53a3`.
- **Ledger:** 0 active, 729 completed before T935.

## The orchestrator's expected delta (for the tech-lead to check, not to copy)

| Change | Ids |
|---|---|
| tracked-LOW → fixed | SEC-T756-02, SEC-T918-01, -02, -03, -04, SEC-T920-03, SEC-T920-04, SEC-T928-05, TD-T929-01 |
| tracked-LOW → obsolete | SEC-T918-05 |
| New, fixed | SEC-T932-01, SEC-T932-02 |
| New, tracked-LOW | SEC-T932-03, SEC-T934-01, SEC-T934-02 |

Check each id's v38 status (some may already read differently, for example SEC-T925-03, SEC-T925-01) and derive the counts from v38 (808 ids: 646 fixed, 47 accepted, 14 obsolete, 1 open K-20, 100 tracked-LOW) and this delta; report any difference. § 5: batch X shrinks to SEC-T881-02, SEC-T932-03, SEC-T934-01, SEC-T934-02 and whatever else v38 keeps there; the tech-lead states which batch each new id belongs to. Say whether anything open is above LOW (expected: no).

## Task Decomposition

1. **T935** (tech-lead): write `docs/artifacts/tracked-debt-register-v39.md`, a delta on v38, with the same sections as v38:
   - A row for each changed or new id, with source and status.
   - Counts against v38 that add up, and the § 5 batch table.
   - The § 1.2 search of the added lines in `70c0bd35..7d5e53a3` for id-like tokens, set against registers v1 to v38.
   - § 4.1: the user's words of plan-212 ("Then batch X" and the question-dialog answers), plan-213 and this plan ("X go, then v39"), verbatim.
   - § 6.1: v38's accepted risks, unchanged unless the record says otherwise.
   - § 6.2: carry v38's items; the first `v*` tag pipeline as the runtime proof of the tag-job lines; the first develop push after !741 for the new check.
   - § 6.3: v38's dates, today 2026-12-06 (2027-01-28 token renewal and SEC-T660-01/-T665-01 review, 2027-01-29 TD-T697-07, 2027-03-20 CI image review test, 2027-11-30 `WIKI_TOKEN` expiry).
   - § 7: v38's user actions; the Planner token and the three decisions done; SEC-T881-02 on hold.

## Constraints

- Only the register file changes.
- No `docker`.
- Never open `tests/golden/held-out/`; never read secrets or the user's settings files.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-06)

**T935** (tech-lead): `docs/artifacts/tracked-debt-register-v39.md` (`5f4e7fc3`). 813 ids: 657 fixed, 47 accepted, 15 obsolete (SEC-T918-05 added), 1 open (K-20), 93 tracked-LOW; § 5 holds 94 items (batch X 4: SEC-T881-02 on hold, SEC-T932-03, SEC-T934-01, SEC-T934-02). Nine tracked-LOW ids became fixed (SEC-T756-02, SEC-T918-01 to -04, SEC-T920-03, SEC-T920-04, SEC-T928-05, TD-T929-01); five new ids (SEC-T932-01, -02 fixed; SEC-T932-03, SEC-T934-01, -02 tracked-LOW). Nothing open is above LOW. The orchestrator checked the arithmetic and that all fifteen ids have rows; no difference from the expected delta. The skipped-count figure of T932 (36, the agent's own run) differs from the orchestrator's clean runs (25, and 24 with two active ledger rows); it is not a register fact. Open for the user: the route of SEC-T932-03 (record as residue, or a pinned third hook line after the clone's CA file is observed on all three runners).

