# T1021 — Security gate v14.0.0

**ID:** T1021
**Owner:** security-engineer
**Status:** in_progress
**Priority:** P0
**Tier:** judgment
**Depends on:** T1018
**Affects:** —
**Created:** 2026-12-22
**Based on:** `docs/plans/plan-241-release-v14.md` (all addenda); `docs/releases/v14.0.0.md`; `docs/tracked-debt.md`; `docs/artifacts/security-confirmation-t1016-sec-t660-t665-v1.md` and `-v2.md`; `docs/artifacts/security-review-t1024-playwright-pin-v1.md`; `docs/artifacts/release-next-audit-v3.md`; `docs/artifacts/mcp-pin-audit-next-v3.md`; `docs/artifacts/tracked-debt-register-v47.md`; `docs/artifacts/security-review-t993-tracked-debt-v1.md`; ADR-011, ADR-015, ADR-016, ADR-017, ADR-018

## Objective

One verdict: may v14.0.0 ship, from the security side?

## What to do

On the commit that the dispatch message names. You have no shell, so the orchestrator puts the diffs, the commit list and the results of the scans into files and names them in the dispatch message.

1. **The whole range** `v13.0.0..release/v14.0.0`. The reviews that already happened stand. Look at what they could not see: two changes that act together, a change that no review has read, and the commits of the release branch.
2. **The change of `docs/tracked-debt.md`** since register v47 (rule 5 of that file; compare with T993's review). Nothing may be gone, narrowed, regraded or moved to a later date without a record.
3. **The rows changed for v14.0.0** (rule 1): both accepted findings and item 43. Confirm row 52.18 as TL-T1014-07 reads it, and item 48.
4. **The acceptance record** (ADR-011, -015, -016, -017). Compare plan-241 Addenda 3 and 4 with the release document for each finding separately: id, grade, version, the user's words, the plan with its owner, fix and deadline, the question date, the cited section and commit. Say whether version 2 of T1016 still holds on this tree; version 1 lists what voids an acceptance.
5. **What the document says about security:** MI-2, the Known Issues, the two clients and the browser. Is a risk understated, overstated or missing? The two texts of T1024 stand word for word.
6. **What is new since your last review.** Known attacks on Chromium since 2026-12-09 (SEC-T1024-03: if a flaw fixed after that day is used in attacks, the grade becomes HIGH and the release stops), and new advisories for the ten packages that the servers start. The orchestrator supplies CISA's list and Google's feed; the check is repeated on the day of the tag.
7. **Secrets.** Read the result of the secret scan over the release tree.

## The review of the later changes (plan-241 Addendum 9)

After T1026, T1027 and the first commit of T1022 the orchestrator names the new commit. On it, everything after `6c333609`:

1. T1026 and T1027: may they be merged from the security side? ADR-018 § 2 asks for this review next to that of the tech lead.
2. Grades for the points that the other gates found and could not grade: S-1 to S-3 of `docs/artifacts/tech-lead-t1026-t1027-v1.md`, TL-T1020-01 with QA-T1019-02, TL-T1020-02 to -04, and QA-T1019-03.
3. The changed texts about security in the release document and in the guides, and the change of `docs/tracked-debt.md` (rule 5 of that file).

Output: `docs/artifacts/security-review-t1026-t1027-v1.md`, a report of its own, in the same way as below.

## Constraints

- Read-only. Your report is your only output; you have no tool that writes.
- An acceptance is the user's alone. Do not grant one, carry one over or extend a date.
- Never open `tests/golden/held-out/`. Never read secrets, token files, `.env` files or the user's `.claude/settings*.json` and `.vscode/*.json`.
- Send nothing about this project or its user to an outside service.

## Outputs

The text of `docs/artifacts/security-review-t1021-release-v14-v1.md`, between the lines `=== BEGIN ARTIFACT ===` and `=== END ARTIFACT ===` in your final report. The orchestrator saves it unchanged.

## Acceptance criteria

- The verdict is PASS, CONDITIONAL_PASS or FAIL. Findings are `SEC-T1021-NN` with a grade on the `SECURITY:` scale, place, proof and fix; conditions have an owner and a due point.
- With an open finding graded CRITICAL or HIGH the verdict is FAIL. A new MEDIUM needs a plan and a question to the user before the release.
- For a finding about a text, the report gives the replacement text.
- The report says what you read yourself, what you took from the orchestrator's files, and what you did not check.

## Blocker protocol

Report a blocker with its type and severity after at most two attempts. Do not work around a refused permission.
