# T972 — Release verdict for v13.0.0

**ID:** T972
**Owner:** release-manager
**Status:** done
**Priority:** P0
**Tier:** judgment
**Depends on:** T969, T970, T971
**Affects:** —
**Created:** 2026-12-10
**Completed:** 2026-12-10
**Based on:**
- `docs/plans/plan-232-next-release.md` (§ Task Decomposition item 11; Addenda 1 to 12)
- `docs/artifacts/qa-gate-release-v13-v1.md` (T969), `tech-lead-release-v13-v1.md` (T970), `security-review-t971-release-v13-v1.md` (T971)
- The user's words, verbatim: "release preparation go"; "Approve (Recommended)"; "Yes, probe first (Recommended)"; "v13.0.0, MAJOR (Recommended)" (2026-12-10); "Accept for v13.0.0 (Recommended)" (SEC-T660-01 and SEC-T665-01, 2026-12-10); "Yes, push the probe tag (Recommended)" (2026-12-10)

## 1. What and why

Step 1, the document's gate updates on `docs/releases/v13.0.0.md` (one commit):
- TL-T970-01 (T970 condition C-1): K-36 and K-32 and the Migration Guide sentence about T969 report the results: the probe (Addendum 11: pipeline 3178398736, both gate jobs on runner #59129270, the expected failures, `release` skipped, the five words; the probe tag deleted locally, the remote deletion is the user's action before the tag) and T969 (CONDITIONAL_PASS).
- QA-T969-01 (T969 condition C1): X-09, MI-7, the Rollback Plan and K-7 stop calling text "shipped" that an `--update` does not deliver (`docs/` templates copied only when missing; `implementation/SECURITY.md` and `prepare-release` not in a target); K-7's "not re-run" becomes the observed behaviour.
- TL-T970-02: drop ", or more than 40 link hops" from A-04.

Step 2, the verdict (second commit): fill `## Gate Verdicts` and `## RELEASE VERDICT` per `validation-gates` § Verdict Rules and your agent file, with `Issued at commit` = the step 1 commit, the Conditions block for SEC-T660-01 and SEC-T665-01 as already in the document (ADR-011, ADR-016, ADR-017 R1 to R5: cited section plan-232 Addendum 8, commit `517af016`, question date 2026-12-10, each finding's id and grade), the tracked LOWs (SEC-T971-01, SEC-T973-01 to -03, TL-T962-01, TL-T970-02, TL-T970-03, QA-T969-01) and the gate conditions still open at the tag (the remote probe-tag deletion and no `gate` ref on origin; the tag before 2027-01-28; green pipeline on the release tip; the orchestrator's recorded comparison). The independent check is `@tech-lead` (the orchestrator dispatches it).

## 2. Output

Two commits on `release/v13.0.0` (worktree `../worktrees/release-v13.0.0`): the document updates, then the verdict.

## 3. Constraints

- Commit trailer: the model that does the work.
- No push, merge, tag or release; no ledger, brief or plan edits; no `docker`.
- Never open `tests/golden/held-out/`; never read secrets or the user's settings files.
- Token budget: 90k.

## 4. Acceptance criteria

- `python3 scripts/verify-release-docs.py --tag v13.0.0` exits 0 after step 2; `check-version-consistency.py` passes.
- Every gate condition of T969, T970 and T971 is either met in the document or carried in the Conditions block.

## 5. Blocker protocol

Report each blocker with its type and severity.
