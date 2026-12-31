# checkpoint-050 — Release v14.0.0 published

**Phase:** release (`plan-241`): v14.0.0 audited, prepared, gated and published
**Written:** 2026-12-31
**Author:** orchestrator
**Based on:**
- `checkpoint-049`;
- `docs/plans/plan-241-release-v14.md` (Addenda 1 to 13 and Outcome);
- `docs/releases/v14.0.0.md`;
- the gates: `docs/artifacts/qa-gate-release-v14-v2.md`, `tech-lead-release-v14-v1.md`, `tech-lead-t1026-t1027-v2.md`, `security-review-t1026-t1027-v1.md`, `security-review-t1021-release-v14-v2.md`, `independent-check-t1022-v1.md`;
- `docs/tracked-debt.md`; merge requests !776 to !778.

**Ledger at this checkpoint:** **0 active, 820 completed** (checkpoint-049: 0 active, 806 completed).

## Phase summary

- **v14.0.0 is published** (MAJOR; 4 features, 6 fixes, 7 breaking changes). Annotated tag on `41843c58`; the Release body is byte-identical to the release document.
- **Merges:** !777 into `develop` (`6e4c6c9f`) and !778 into `main` (`a31ac028`), both without squash; both trees equal the release tip.
- **Tag pipeline 3268755735:** all three jobs succeeded on runner #59129270.
- **Verdict:** CONDITIONAL_PASS (`4ee6a6a5`), independent check PASS by tech-lead. All its conditions are met.
- **Three gates failed at first** and passed after corrections: QA (the installer overwrote task lists, T1026), the tech lead's review of that correction, and the security gate (the release runner's host was not patched).
- **The release runner:** host on Proxmox VE 9.3.1 with kernel 7.0.14-37-pve, GitLab Runner 19.7.0; locked to this project.

## Key decisions (the user's words, verbatim)

- "start preparing v14.0.0" (2026-12-22).
- SEC-T660-01 and SEC-T665-01: "Accept for v14.0.0 (Recommended)" each (2026-12-23; plan-241 Addenda 3 and 4).
- The test tag, the merge into `develop`, the merge into `main` and the tag `v14.0.0`: "Yes" to each question (2026-12-31).

## Open / carried over

- **Accepted for v14.0.0 only:** SEC-T660-01 and SEC-T665-01 (`SECURITY:MEDIUM`), review on 2027-01-28 at the token renewal. Each returns at the next release that ships it.
- **`docs/tracked-debt.md`:** mark what this release met, with a security review: items 43, 44, 46, 52.18, 54.1 and 54.2 as they recur or end, items 55 to 59, batch Q, and the release check of SEC-T1024-03.
- **The installer:** one batch for SEC-T950-01 and -02 (due at the first change of `scripts/install.sh` after v14.0.0), TD-T1027-01, TL-T1020-01, TL-T1026-02 to -05 and -09, and SEC-T1026-01 to -04.
- **Before 2027-01-28:** TD-T1016-01 (try a fine-grained token) and TD-T1016-02 (tested steps for the isolation).
- **At the next update of the release runner:** runc 1.5.4 and containerd 2.4.4.
- **On trigger:** QA-T818-04, SEC-T1024-02 with SEV-T690-02, QA-T1019-08, TD-T1016-03.
- **TL-T1022-01 (low), accepted by the orchestrator:** the release document is longer than that of v13.0.0 in lines and words.
- **For the next release:** the optional job `main-develop-drift-check` fails between the merge and the tag. Read it before the merge into `main`.

## Token metrics

Not measured.

## Next steps

The installer batch, together with the update of `docs/tracked-debt.md`. Each further step needs the user's word.
