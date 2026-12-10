# Artifact: independent-check-t972-v1.md

> Immutable once produced; revisions bump `<N>`.

Based on:
- `docs/releases/v13.0.0.md` and the version markers at `c1579384` (the release manager's document fixes, T972), and the verdict sections at `96e480b1`;
- `docs/plans/plan-232-next-release.md` § Addendum 11 (the probe tag T968) and § Addendum 12 (the gates T969 to T971);
- `docs/artifacts/qa-gate-release-v13-v1.md` (T969: verdict, QA-T969-01, C1 to C3);
- `docs/artifacts/security-review-t971-release-v13-v1.md` (T971: verdict, SEC-T971-01);
- my own review `docs/artifacts/tech-lead-release-v13-v1.md` (T970, `368fa596`: C-1 = TL-T970-01, TL-T970-02, TL-T970-03);
- `implementation/knowledge/agents/release-manager.md` § Release Gate Policy item 5 (unchanged since `v12.0.0`).

The shape follows `docs/artifacts/independent-check-t878-v1.md`. The user's words (2026-12-10, option labels verbatim): "release preparation go", "Approve (Recommended)", "Yes, probe first (Recommended)", "v13.0.0, MAJOR (Recommended)", "Accept for v13.0.0 (Recommended)" and "Yes, push the probe tag (Recommended)".

**Result: PASS at `c1579384`.** Nothing has to change before the tag. I raise no new finding.

For the `Independent check` row: `PASS at c1579384, by tech-lead`. I have not written or edited any v13.0.0 release file: not the release document and not the version marker files. My only v13.0.0 artifacts are the T970 review and this check.

### What I ran

Everything ran read-only in the worktree `release-v13.0.0` at `96e480b1`; the worktree stayed clean apart from this file. I ran no `docker`, no install and no suite, and I read no job log.

| Run | Exit | Result |
|---|---|---|
| `python3 scripts/verify-release-docs.py --tag v13.0.0` at `96e480b1` | 0 | "all documentation checks passed"; "verified marker 'Latest release: v13.0.0'" |
| `python3 scripts/check-version-consistency.py` at `96e480b1` | 0 | "VERSION CONSISTENCY: PASS" (markers from T966, `52f26b0b`; `c1579384` and `96e480b1` touch only `docs/releases/v13.0.0.md`) |
| Entry counts in the document at `96e480b1` | | F-01 and F-02 (2), X-01 to X-10 (10), A-01 to A-05 (5) |
| `git diff 42222296 c1579384 -- docs/releases/v13.0.0.md` | | 13+ / 13-, seven hunks: A-04, the Migration Guide T969 sentence, MI-7, X-08, X-09, K-36, K-32, K-7, the Rollback Plan |
| `git diff c1579384 96e480b1 --stat` | | `docs/releases/v13.0.0.md` only, 50+ / 18-, a single hunk |
| K-16 and verdict acceptance lines at `96e480b1` | | each of SEC-T660-01 and SEC-T665-01 occurs twice, one distinct text per id (`sort | uniq -c`) |

### Results by point

1. **The release files at `c1579384`, against T970 and T969:**
   - **C-1 (TL-T970-01) is met.**
     - K-36 now reports the probe: tag pipeline 3178398736 on 2026-12-10; `release-docs-gate` (job 18828537098) and `main-develop-drift-gate` (job 18828537099) on runner #59129270 ("via gitlab-runner-16028"); the docs gate with "missing required file: docs/releases/v13.0.0-gate.1.md", the drift gate with "MAIN-DEVELOP DRIFT: PASS" then "RELEASE TAG TREE: FAIL"; `release` (job 18828537100) skipped, nothing published; the five words `ca-file-var=yes`, `ca-file-nonempty=yes`, `clone-ca-config=yes`, `clone-ca-is-ca-file=yes`, `git-ssl-cainfo-var=no`. It keeps the statement that the `release` job's new lines show only at the real tag.
     - K-32 states the tag object `c9d8c259` on `b9d3cdfc`, its local deletion, and the deletion on `origin` as the user's action before the tag.
     - The Migration Guide sentence now reports T969 (2026-12-10, CONDITIONAL_PASS): `--update` exit 0, 25 files changed, one own file in `.opencode/agents/` deleted, a second `--update` with no change, the only difference to a fresh install the two `docs/wiki/` templates, A-02 and A-03 refused with nothing written. Each matches `qa-gate-release-v13-v1.md` lines 57 to 69.
   - **Every probe fact matches plan-232 Addendum 11**: the user's words, the tag object, the commit, the pipeline, the three job ids, the runner, the two printed lines, the skip, the five words and the local deletion. Addendum 11's limit (only those lines of the logs were read) is not contradicted.
   - **QA-T969-01 is fixed correctly** in all five places T969 named:
     - X-08 separates the agent and skill text that `--update` delivers from `prepare-release`, which is authoring-only. Confirmed: `commands/prepare-release.md` is in `authoringOnly` of `implementation/.claude/.generated-manifest.json`.
     - X-09 and MI-7 say that `implementation/SECURITY.md` stays in the emage.code repository (no `install.sh` line installs it), that the wiki-template note reaches only a new install, and how to get it by hand.
     - K-7 is now observed by T969, not inferred.
     - The Rollback Plan reports T969's rollback run (exit 0, 25 files, Brave 2.1.5 without `--disabled-tools` in `.mcp.json`, forward again equal to a fresh install), marks what was **observed**, and says the two templates are not restored. Each matches `qa-gate-release-v13-v1.md` line 62.
   - **TL-T970-02 is fixed.** A-04 no longer lists "more than 40 link hops"; nothing else in A-04 changed, and the count of five breaking changes stands.
   - No other text changed between my T970 review (`b9d3cdfc`) and `c1579384`.
2. **The verdict block at `96e480b1`:**
   - **The Gate Verdicts rows match their artifacts.**
     - Implementation, and Architecture by v12.0.0's mapping only: CONDITIONAL_PASS, which is T970's verdict. The row records C-1 and TL-T970-02 as applied in `c1579384` and TL-T970-03 as tracked LOW, which is correct.
     - Integration: CONDITIONAL_PASS, which is T969's verdict, with 3100 OK, skipped=24, golden 173 OK and scorecard OK, as T969 and Addendum 12 record them.
     - Security: CONDITIONAL_PASS, which is T971's verdict (`security-review-t971-release-v13-v1.md:290`), with 0 critical, 0 high, no new medium, 2 accepted MEDIUM and SEC-T971-01 LOW.
     - Release: CONDITIONAL_PASS, the same as Status.
   - **The counts match the document.** Features 2, Fixes 10 and Breaking changes 5 equal the entries listed. Open blockers 0. The Changelog Preview names only changes listed under Changelog and Breaking changes.
   - **The CONDITIONAL_PASS status follows from the rules.** Every gate is CONDITIONAL_PASS and none is FAIL; two accepted `SECURITY:MEDIUM` findings ship, which caps the verdict at CONDITIONAL_PASS (`validation-gates` § Verdict Rules); no CRITICAL or HIGH is open.
   - **The Conditions are complete.**
     - The two acceptance lines are byte-identical to the K-16 lines, cite plan-232 Addendum 8, commit `517af016`, the question date 2026-12-10 and Addendum 9, and leave the comparison to the top-level session (the Record comparison condition, owner orchestrator, before the merge).
     - T969 C2 (green pipeline) and C3 (probe tag), my "Before the tag" points 2 and 3, and the independent check are listed with an owner, a mitigation and a deadline.
     - T969 C1 and my C-1 are recorded as applied in `c1579384`; I confirmed both in point 1.
     - The tracked LOWs list SEC-T971-01, SEC-T973-01 to -03, TL-T962-01, TL-T970-02, TL-T970-03 and QA-T969-01. TL-T962-02 (information, not LOW) is not in this list but is in K-18 and in T971's list for the next register; that is enough.
   - **Nothing but the verdict sections changed after `c1579384`.** The diff is one hunk, from `## Gate Verdicts` to the line before `## Rollback Plan`. Every removed line is a `pending` placeholder or the old two-line introduction of the block. The added introduction under `## Gate Verdicts` and the filled counts and gate rows follow the v12.0.0 precedent (`2be8301f`, checked in T878). They were written before this check, and I checked them here, so they do not make the check stale. From now on, under Release Gate Policy item 5, only the closed list may change: this check fills the `Independent check` field and the Gate Inputs row; any other edit to the release files makes the check stale.
   - **The `Independent check` field and the Gate Inputs row** still say "not yet issued", as they must before this check.

### Findings

None.

### What I marked (unverified)

- The probe pipeline, its runner and its log lines. They are the orchestrator's record in Addendum 11; I read no job log.
- QA's runs: the suite, the golden suite, the installs, the update and the rollback. I compared the document with T969's artifact; I did not re-run them.
- Any pipeline on `release/v13.0.0` after `b9d3cdfc`. The Gate Inputs row and Condition C2 say the same.
- Whether the acceptance lines match the dialog as it took place. I compared them with Addenda 8 and 9 and with T971; I did not see the dialog.
- Whether the probe tag has been deleted on `origin`. The probe tag condition carries that.

[VERDICT] gate=independent-check status=PASS target=release/v13.0.0@c1579384 findings=none
