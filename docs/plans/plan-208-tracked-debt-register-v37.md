# plan-208 — Tracked-debt register v37

**Created:** 2026-11-29
**Based on:**
- `docs/artifacts/tracked-debt-register-v36.md` (784 ids);
- `docs/plans/plan-205-batch-x-exact-pins.md` (Outcome; T917, T918);
- `docs/plans/plan-206-batch-x-sec-t756-02-ca-pin.md` (Outcome; T919, T920);
- `docs/artifacts/security-review-t920-batch-x-ca-pin-v1.md`;
- `docs/plans/plan-207-sec-t920-01-api-ca-pin.md` (Outcome; T921, T922);
- `docs/artifacts/security-review-t922-api-ca-pin-v1.md`.

**Scopes:** `T923`.

## User decision (2026-11-29, verbatim)

The user asked for the orchestrator's recommendation on SEC-T922-03 ("SEC-T922-03: what is your recommendation?"). The orchestrator recommended accepting it as residue with SEC-T920-03 and keeping the `release` job's `CHANGELOG.md` artifact, for three reasons:
- The artifact is the only output of the regenerated changelog section, and `CONTRIBUTING.md` (§ "Changelog range") tells the releaser to check it.
- Dropping it does not remove the class: by the orchestrator's memory of the runner source (unverified at 19.5.3), the runner's own calls with the job token (job log, status) use the same network code, which trusts the system pool beside the file. That residue is SEC-T920-03.
- The finding is LOW and unverified.

The user answered:

> record SEC-T922-03 as accepted residue in register v37

## Facts since v36 (the orchestrator's record)

- **Merges:**

  | MR | Plan | Tasks | Develop |
  |---|---|---|---|
  | !733 | plan-205 | T917, T918 | `3c0808be` |
  | !734 | plan-206 | T919, T920 | `cb2689b9` |
  | !735 | plan-207 | T921, T922 | `93b86db3` (pinned `0c4f548e`; clean suite 2932 OK, skipped=25; pipelines 3128789776 and 3128789675 green) |

- **T918** (PASS): SEC-T915-01 to -04 closed. New LOW: SEC-T918-01 to -05. The review was not saved as an artifact; its record is the T918 row in `completed-tasks.md` and plan-205's Outcome.
- **T920** (PASS): SEC-T756-02 partly closed. The tag jobs' own fetches trust only the runner's CA file. The remainder is the non-tag jobs' fetches (`unit-tests`, `main-develop-drift-check`), LOW. New: SEC-T920-01 (LOW, then fixed by T921), SEC-T920-02 (minted and fixed before the merge of !734), SEC-T920-03 and -04 (LOW).
- **T922** (PASS): SEC-T920-01 fixed by code. New LOW: SEC-T922-01, -02, -03.
- **A-21:** re-confirmed by the user on 2026-11-28; `tls-ca-file` is now set on runner 59129270 (the scratch-project job 18463219541 showed the pinned chain verifying and the negative control refused).
- **Runtime proof still pending:** the first `v*` tag pipeline for the T919 and T921 lines.
- **Commit range:** `a647eb1c..93b86db3`.
- **Ledger:** 0 active, 717 completed.

## Two orchestrator observations for the tech-lead to rule on

- **O-1 (orchestrator id TD-T923-01 if minted):** `CONTRIBUTING.md` line 216 says the release job regenerates `CHANGELOG.md` "as a job artifact (not committed)", but `CHANGELOG.md` is tracked in git, and its last change is `a47d982d` (v9.0.0 era), so the committed copy is stale. Mint as tracked-LOW unless a register id already covers it.
- **O-2 (orchestrator id TD-T923-02 if minted):** T922 § 4 asked the register to confirm that `scripts/sync-wiki.py` (the `wiki-sync` job, the one that reads `WIKI_TOKEN`) is tracked. `scripts/sync-wiki.py:74` builds its opener with `urllib.request.build_opener(_RefuseRedirects)`, so it trusts the image's default store. v36 does not name `sync-wiki`; v12 and v24 do. Check whether an existing id covers the TLS trust of that call. If one does, name it. If none does, mint TD-T923-02 as tracked-LOW in batch X.

## The orchestrator's expected delta (for the tech-lead to check, not to copy)

| Change | Ids |
|---|---|
| tracked-LOW → fixed | SEC-T915-01, -02, -03, -04 |
| New, tracked-LOW | SEC-T918-01 to -05; SEC-T920-03, -04; SEC-T922-01, -02 |
| New, fixed | SEC-T920-01 (T921); SEC-T920-02 (before !734 merged) |
| New, accepted (the user, 2026-11-29) | SEC-T922-03, as runtime residue with SEC-T920-03 |
| tracked-LOW, unchanged status, narrowed | SEC-T756-02 (remainder: the non-tag jobs' fetches) |
| Orchestrator observations | TD-T923-01, TD-T923-02 as ruled above |

Expected totals before O-1 and O-2: 796 ids; fixed 629 + 4 + 2 = 635; accepted 46 + 1 = 47; obsolete 14; open 1 (K-20); tracked-LOW 94 − 4 + 9 = 99. Check: 635 + 47 + 14 + 1 + 99 = 796. Each minted TD-T923 id adds 1 to the ids and 1 to tracked-LOW. Expected § 5 before O-1 and O-2: 100 items (99 + K-20). Batch X expected: SEC-T756-02, SEC-T881-02, SEC-T918-01 to -05, SEC-T920-03, -04, SEC-T922-01, -02 = 11, plus TD-T923-02 if minted. TD-T923-01 goes to the batch the tech-lead finds fitting (docs). The tech-lead derives the totals and § 5 from v36 and this delta, and reports any difference.

## Task Decomposition

1. **T923** (tech-lead): write `docs/artifacts/tracked-debt-register-v37.md`, a delta on v36, with the same sections as v36:
   - A row for each changed or new id, with source and status.
   - Counts against v36 that add up, and the § 5 batch table.
   - Whether any open item is above LOW.
   - The § 1.2 search of the added lines in `a647eb1c..93b86db3` for id-like tokens, set against registers v1 to v36.
   - § 4.1: the user's words above, verbatim.
   - § 6.1: add SEC-T922-03 as accepted LOW residue, linked to SEC-T920-03. Record:
     - that the finding and the residue argument are from memory of the runner source and unverified at 19.5.3;
     - the reopen condition: if a reading of the runner source shows that the runner's own job-token calls trust only the CA file, the acceptance lapses, and dropping the artifact or uploading the changelog through the script's pinned opener is to be planned.
   - § 6.2: carry v36's items; add the runtime proof of T919 and T921 at the first `v*` tag pipeline.
   - § 6.3: v36's dates, today 2026-11-29; the Brave 2.2.0 bump still undecided, without deciding anything.
   - § 7: v36's user actions; A-21 re-confirmed 2026-11-28 with `tls-ca-file` set; the Brave 2.2.0 question; the scratch-project test job (still on `em-age/scratch-project` `main`, offered for removal).

## Constraints

- Only the register file changes.
- No `docker`.
- Never open `tests/golden/held-out/`.
- Never read secrets or the user's settings files.
- Do not write a link-like text with a parenthesis in the target in prose.

## Approval

- [ ] Approved by the user

## Outcome (2026-11-29)

**T923** (tech-lead, `c0ecf3a0`): `docs/artifacts/tracked-debt-register-v37.md`. 797 ids: 635 fixed, 47 accepted, 14 obsolete, 1 open (K-20), 100 tracked-LOW. § 5: 101 items; batch X 12. Nothing open above LOW. The orchestrator re-summed § 5 with its own parser and checked that every new id has a row.

- **SEC-T922-03:** accepted LOW residue with SEC-T920-03 (§ 6.1), with the user's words, the note that it is unverified at runner 19.5.3, and the reopen condition.
- **O-1:** the orchestrator's premise was wrong. The committed `CHANGELOG.md` is a deliberate stub ("carries no released entries"), matching `CONTRIBUTING.md`; K-10 (v1, accepted) covers it. TD-T923-01 is not minted. The tech-lead noted, without an id, that the stub's header says "Hand edits will be overwritten", which holds for the job's copy only.
- **O-2:** TD-T923-02 minted, tracked-LOW, batch X: `scripts/sync-wiki.py` sends `WIKI_TOKEN` through an opener that trusts the image store; no existing id covers it. Remediation: the T921 pattern.
- **Readings the tech-lead made:** SEC-T918-05 counted tracked-LOW as its record says "New LOW" (no T918 artifact exists); SEC-T915-03 counted fixed with SEC-T915-01 to -04 as T918 closed them together; the runtime proof of T919 and T921 is point 17 of § 6.2 item 52.
- **Budget:** about 124k tokens by the harness count against 50k.
