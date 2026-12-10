# plan-224 — Tracked-debt register v42

**Created:** 2026-12-08
**Based on:**
- `docs/artifacts/tracked-debt-register-v41.md` (823 ids);
- `docs/plans/plan-220-sec-t702-09-record.md` (Outcome; T945);
- `docs/plans/plan-221-sec-t932-03-observe.md` (Outcome; T946, T947) and `docs/artifacts/security-review-t947-sec-t932-03-observe-v1.md`;
- `docs/plans/plan-222-sec-t932-03-silent-check-decision.md` (T948);
- `docs/plans/plan-223-batch-ac-round-3.md` (Outcome; T949, T950) and `docs/artifacts/security-review-t950-batch-ac-round-3-v1.md`.

**Scopes:** `T951`.

## User request (2026-12-08, verbatim)

> v42 go

## Facts since v41 (the orchestrator's record)

- **Merges:**

  | MR | Plan | Tasks | Develop |
  |---|---|---|---|
  | !747 | plan-219 | T944 | `ce073c2b` (register v41) |
  | !748 | plan-220 | T945 | `5d8a4127` (pinned `bd3bd3a6`; clean suite 3060 OK, skipped=25) |
  | !749 | plan-221 | T946, T947 | `7981789d` (pinned `b481928d`; clean suite 3064 OK, skipped=25; pipelines green) |
  | !750 | plan-222 | T948 | `83c080a8` (pinned `8cef0956`; clean suite 3064 OK, skipped=25) |
  | !751 | plan-223 | T949, T950 | `aec8fbb2` (pinned `3d68eee4`; clean suite 3073 OK, skipped=25; pipelines green) |

- **The user's words** (verbatim): plan-220 "SEC-T702-09 go"; plan-221 "SEC-T932-03 go", then "Observe, then decide (Recommended)"; plan-222 "Decision: Replace them with one silent check"; plan-223 "Batch AC third round"; this plan "v42 go".
- **plan-220 (T945):** SEC-T702-09 has no conflict: fixed since v22, shipped in v12.0.0; the v11.0.0 acceptance is history. v41 § 7 question 3 is dropped.
- **plan-221 (T946, T947, PASS):** five observation-only lines in `.gitlab-ci.yml` `default.hooks.pre_get_sources_script`. All 14 jobs on the docker and dind runners showed the clone trusts exactly the runner's CA file. SEC-T932-03 is closed for docker and dind and stays tracked-LOW (batch X) for the release-gate runner until the first `v*` tag pipeline. New LOW SEC-T947-01, -02 (batch X, devops-engineer).
- **plan-222 (T948):** the user's decision on v41 § 7 question 2: the five lines stay until the first `v*` tag pipeline proves the release-gate runner; then one silent fail-closed check replaces them (T947 § 6 shape), with mutation cases and a security review, fixing SEC-T947-01 and -02 (a, b). That is a next-release checklist step next to item 52 point 17.
- **plan-223 (T949, T950, CONDITIONAL_PASS; C1 met by the plan Outcome, C2 by the clean suite):** test-only (`tests/functional/test_install_removed_platform_v11.py`; `install.sh` unchanged). SEC-T943-01 to -05 fixed (-02 and -03 for the five pinned bodies). New LOW SEC-T950-01, -02 (batch AC).
- **Batch AC closure:** the reviewer (T950 § 4) and the orchestrator recommend closing batch AC with round 3, tracking SEC-T950-01 and -02 as LOW maintenance items rather than a round 4. **The user has not ruled.** Record it in § 7 as an open choice, not a decision; batch AC stays in § 5 with the two new ids.
- **Runtime proof still pending** at the first `v*` tag pipeline: item 52 point 17, plus the five observation words on the release-gate runner (plan-222).
- **SEC-T881-02** stays on hold (the user, 2026-11-21: "Keep the lock (Recommended)").
- **Commit range:** `ce073c2b..aec8fbb2`.
- **Ledger:** 0 active, 745 completed before T951.

## The orchestrator's expected delta (for the tech-lead to check, not to copy)

| Change | Ids |
|---|---|
| tracked-LOW → fixed | SEC-T943-01, -02, -03, -04, -05 |
| tracked-LOW, unchanged status, scope narrowed to the release-gate runner | SEC-T932-03 |
| New, tracked-LOW (batch X) | SEC-T947-01, SEC-T947-02 |
| New, tracked-LOW (batch AC) | SEC-T950-01, SEC-T950-02 |

Derive the counts from v41 (823 ids: 686 fixed, 47 accepted, 16 obsolete, 1 open K-20, 73 tracked-LOW) and this delta; report any difference. Expected: 827 ids, 691 fixed, 72 tracked-LOW; § 5 batch X holds 6 ids, batch AC 2. Say whether anything open is above LOW (expected: no).

## Task Decomposition

1. **T951** (tech-lead): write `docs/artifacts/tracked-debt-register-v42.md`, a delta on v41, with the same sections as v41:
   - A row for each changed or new id, with source and status.
   - Counts against v41 that add up, and the § 5 batch table.
   - The § 1.2 search of the added lines in `ce073c2b..aec8fbb2` for id-like tokens, set against registers v1 to v41.
   - § 4.1: the user's words listed above, verbatim.
   - § 6.1: v41's accepted risks, unchanged unless the record says otherwise.
   - § 6.2: carry v41's items; add the plan-222 step after the first `v*` tag pipeline next to item 52 point 17; say whether the range has any user-facing behaviour change (plan-221 is CI-only, plan-223 test-only).
   - § 6.3: v41's dates, today 2026-12-08; re-read the `ci_images_reviewed_on` line, since `.gitlab-ci.yml` changed in the range.
   - § 7: v41's user actions; question 1 replaced by the open choice on closing batch AC; question 2 decided (plan-222); question 3 dropped (plan-220).

## Constraints

- Only the register file changes.
- No `docker`.
- Never open `tests/golden/held-out/`; never read secrets or the user's settings files.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-08)

**T951** (tech-lead): `docs/artifacts/tracked-debt-register-v42.md` (`a97bf1d3`). 827 ids: 691 fixed, 47 accepted, 16 obsolete, 1 open (K-20), 72 tracked-LOW; § 5 holds 73 items (batch X 6, batch AC 2: SEC-T950-01, -02). SEC-T943-01 to -05 fixed from tracked-LOW (-02 and -03 for the five pinned bodies, their raised scope); SEC-T932-03 stays tracked-LOW in X for the release-gate runner only; SEC-T947-01, -02 new in X. Nothing open is above LOW. No difference from the expected delta in ids or counts. The register adds one point to this plan: the planned silent check covers SEC-T947-02 (a, b) only; parts (c) repo-local config and (d) shell executor are left to the replacement's security review (item 52 point 18, new; checklist still 37 numbers). § 7: question 1 is now the open choice of closing batch AC (recommended by the reviewer and the orchestrator; the user has not ruled); question 2 decided (plan-222); question 3 dropped (plan-220). The orchestrator checked every changed id's row and the § 5 sum. The agent's commit carries an Opus co-author line instead of the Sonnet line the brief asked for; the squash commit's message is the orchestrator's. About 101k tokens against 50k (the agent reported 45k).
