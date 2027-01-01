# checkpoint-051 — The installer keeps the user's own files

**Phase:** installer batch (`plan-242`), finished
**Written:** 2027-01-01
**Author:** orchestrator
**Based on:**
- `checkpoint-050`;
- `docs/plans/plan-242-installer-own-files.md` (Addenda 1 to 3 and Outcome);
- `docs/decisions/ADR-020-own-files-in-all-assistant-folders.md`;
- the reviews: `security-review-t1029-tracked-debt-v1.md`, `tech-lead-t1030-v1.md`, `security-review-t1030-v1.md`, `tech-lead-t1032-v1.md` to `-v3.md`, `security-review-t1032-v1.md` to `-v3.md`;
- `docs/tracked-debt.md`; merge requests !780 to !782.

**Ledger at this checkpoint:** **0 active, 827 completed** (checkpoint-050: 0 active, 820 completed).

## Phase summary

- **ADR-020 is in force:** the installer keeps the user's own files in all seven assistant folders and records its own files in `.emage-code-files.json`. The first run without a record saves what it does not recognise below `.emage-code-saved/`.
- **The debt file** says what v14.0.0 met. 16 installer rows are closed.
- **Not released:** these changes are in `develop` only. Users get them with the next release.

## Key decisions (the user's words, verbatim)

- "I approve plan-242 with option 1" (2027-01-01).
- ADR-020: "Yes" (2027-01-01).
- The refresh of 26 files of the root: "yes" (2027-01-01).

## Open / carried over

- **Before 2027-01-28:** TD-T1016-01 (try a fine-grained token) and TD-T1016-02 (tested steps for the isolation), at the renewal of the GitLab token.
- **For the next release:** checklist item 60 of `docs/tracked-debt.md` (what the release document says about ADR-020, and the full check of the list of checksums), and the new answers for SEC-T660-01 and SEC-T665-01.
- **On trigger:** SEC-T1032-04, TD-T1032-01, TD-T1033-01, QA-T818-04, SEC-T1024-02 with SEV-T690-02, QA-T1019-08, TD-T1016-03, TD-T1029-01.
- **At the next update of the release runner:** runc 1.5.4 and containerd 2.4.4.

## Token metrics

Not measured.

## Next steps

A short plan for TD-T1016-01 and TD-T1016-02. It needs the user's word.
