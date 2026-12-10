# plan-233 — Tracked-debt register v46

**Created:** 2026-12-10
**Based on:**
- `docs/artifacts/tracked-debt-register-v45.md` (832 ids);
- `docs/plans/plan-232-next-release.md` (Addenda 1 to 13, Outcome; T962 to T964, T966, T967, T969 to T974);
- `docs/checkpoints/checkpoint-045-release-v13.0.0.md` (§ Open / carried over);
- `docs/releases/v13.0.0.md`;
- the plan-232 artifacts: `release-next-audit-v2.md`, `mcp-pin-audit-next-v2.md`, `security-confirmation-t964-sec-t660-t665-v1.md`, `security-confirmation-t974-sec-t660-t665-v1.md`, `security-review-t973-t963-findings-v1.md`, `qa-gate-release-v13-v1.md`, `tech-lead-release-v13-v1.md`, `security-review-t971-release-v13-v1.md`, `independent-check-t972-v1.md`.

**Scopes:** `T975`.

## User request (2026-12-10, verbatim)

> v46 go

## Facts since v45 (the orchestrator's record)

- **Merges:**

  | MR | Plan | Tasks | Develop |
  |---|---|---|---|
  | !759 | plan-231 | T961 | `3fbe4c0b` (register v45) |
  | !760 | plan-232 | T962, T963, T964, T973 (wave 1) | `1cfdf154` |
  | !761 | plan-232 | `release/v13.0.0` into `develop`, no squash | `c7b48286` |
  | !762 | plan-232 | `release/v13.0.0` into `main`, no squash | main `6de28ab2` |
  | !763 | plan-232 | closeout, checkpoint-045 | `fe9b8d7a` |

- **v13.0.0 is published:** annotated tag `v13.0.0` (`eb5f6586`) on `bcea3927`; tag pipeline 3178841258, all three jobs green, `release` included; Release body byte-identical to `docs/releases/v13.0.0.md`; drift check PASS; the probe tag `v13.0.0-gate.1` deleted by the user on origin.
- **The user's words** (verbatim, plan-232 and checkpoint-045): "release preparation go"; "Approve (Recommended)"; "v12.1.0, MINOR (Recommended)"; "Yes, probe first (Recommended)"; SEC-T660-01 and SEC-T665-01 "Accept for v12.1.0 (Recommended)" each (history); "v13.0.0, MAJOR (Recommended)"; SEC-T660-01 and SEC-T665-01 "Accept for v13.0.0 (Recommended)" each (plan-232 Addenda 8 and 9, question commit `517af016`, answers `682b2e0b`); "Yes, push the probe tag (Recommended)"; "Yes, merge to develop (Recommended)"; "Yes, merge to main (Recommended)"; "Yes, push the tag (Recommended)"; this plan: "v46 go".
- **Ids minted in the range** (added lines of `3fbe4c0b..fe9b8d7a`): SEC-T971-01, SEC-T973-01, SEC-T973-02, SEC-T973-03, TL-T962-01, TL-T962-02, TL-T970-01, TL-T970-02, TL-T970-03, QA-T969-01. Check the list yourself (§ 1.2).
- **Carried, from checkpoint-045:**
  - SEC-T660-01, SEC-T665-01: accepted MEDIUM for **v13.0.0 only**, review 2027-01-28; ADR-017's record and the SEC-T959-01 interim comparison were met (Addendum 13, 15 checks per finding).
  - Batch X: point 18.1 done on the probe pipeline 3178398736 and the tag pipeline 3178841258 (five words the same in all four gate jobs: `ca-file-var=yes`, `ca-file-nonempty=yes`, `clone-ca-config=yes`, `clone-ca-is-ca-file=yes`, `git-ssl-cainfo-var=no`). Point 18.2 (one silent fail-closed check) is the next batch X plan; SEC-T947-01/-02 close with it.
  - Batch Q: its five ids were carried out in the v13.0.0 document; the register decides their status.
  - Item 54: points 1 to 3 done for v13.0.0; SEC-T959-01 stays in batch R.
  - Batch P: Brave #377 open, PR #382 unmerged (T963).
  - Batch N's QA-T818-04: the probe tag was deleted on the remote by the user and is absent locally.
- **Commit range:** `3fbe4c0b..fe9b8d7a`.
- **Ledger:** 0 active, 767 completed before T975.

## The orchestrator's expected delta (for the tech-lead to check, not to copy)

- **New tracked-LOW:** SEC-T973-01, -02, -03 (devops-engineer; -02 and -03 due by 2027-03-19, the image review date), SEC-T971-01, TL-T962-01, TL-T970-03.
- **New, fixed in the range:** TL-T970-01 (condition met by `c1579384`), TL-T970-02 and QA-T969-01 (fixed in the document, `c1579384`).
- **TL-T962-02:** information only; record it with the status its source gives.
- **SEC-T932-03:** the residue was observed closed on the tag pipeline (checkpoint-045); rule whether it is now fixed or waits for point 18.2.
- **Batch Q:** rule each of the five ids (fixed for v13.0.0 or recurring per release); give the source.
- **Accepted:** SEC-T660-01 and SEC-T665-01 now for v13.0.0 only.
- Place the new tracked-LOW ids in batches with due points (suggested: SEC-T973-xx with SEC-T904-01 in Y, or a new batch for the first plan after v13.0.0). Report any difference and whether anything open is above LOW (expected: no).

## Task Decomposition

1. **T975** (tech-lead): write `docs/artifacts/tracked-debt-register-v46.md`, a delta on v45, with the same sections as v45:
   - Counts against v45 that add up; § 5 self-contained with the due-point column.
   - § 1.2: search the added lines in `3fbe4c0b..fe9b8d7a` for id-like tokens, set against registers v1 to v45.
   - § 4.1: the user's words listed above, verbatim.
   - § 6.1 to § 6.3 with today's date, 2026-12-10. § 6.2 becomes the checklist for **the release after v13.0.0**: say which items were met at v13.0.0 and which carry over.
   - § 7: v45's user actions, updated (the stale local tag `v11.0.0-gate.1` in the main checkout; the remote `release/v13.0.0` kept); no open question unless the record shows one.

## Constraints

- Only the register file changes.
- No `docker`.
- Never open `tests/golden/held-out/`; never read secrets or the user's settings files.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-10)

**T975** (tech-lead): `docs/artifacts/tracked-debt-register-v46.md` (`f02216b3`).
- **Ids:** 842, of which 710 fixed, 47 accepted, 16 obsolete, 1 open (K-20) and 68 tracked-LOW. Section 5 holds 69 items.
- **New tracked-LOW (5):** SEC-T973-01, -02, -03 in the new batch **AD** (CI image and MCP pin bumps, devops-engineer; the first plan after v13.0.0, -02 and -03 by 2027-03-19; SEC-T904-01 before or with AD's image bump); TL-T962-01 in Y (`PREREQUISITES.md`, at the latest with SEC-T973-02's Node floor change); TL-T970-03 in N.
- **New, fixed (5):** TL-T970-01, TL-T970-02, QA-T969-01 (`c1579384`); SEC-T971-01 (its remediation is this register recording T973's deadlines against v13.0.0); TL-T962-02 (info; its decision was made and carried out on both pipelines).
- **SEC-T932-03: fixed.** T947 § 5 and item 52 point 18.1 set the closing rule in advance; all five words read as required on the probe and tag pipelines. Limit: the words come from the orchestrator's log reading, not a security review. Point 18.2 still fixes SEC-T947-01 and -02.
- **Batch Q:** all five stay tracked-LOW (recurring per release; `release-next-audit-v2.md` § 6, v13.0.0 K-18).
- **Accepted:** SEC-T660-01 and SEC-T665-01 for v13.0.0 only, review 2027-01-28.
- **Checklist (§ 6.2):** for the release after v13.0.0; item 53 closed, item 52 reduced to point 18.2, item 54 to points 1 and 2, item 8 open.
- **Severity:** nothing open is above LOW. No user question open.
- **Differences from the expected delta:** SEC-T971-01 and TL-T962-02 fixed rather than tracked or unruled; AD instead of Y for the SEC-T973 ids. The orchestrator accepts all three with the agent's reasons. Checkpoint-045 listed TL-T970-02 and QA-T969-01 as "new tracked LOW"; the register follows the reviews (fixed).
- **Orchestrator check:** totals, the section 5 sum (69, row by row) and every new or changed id present in the register.
- **Commit trailer:** Opus 5.5 instead of the Sonnet line in the brief; the agent states it ran on Opus 5.5.
- **Tokens:** the harness counts about 163k against 100k (the agent reported about 95k).
