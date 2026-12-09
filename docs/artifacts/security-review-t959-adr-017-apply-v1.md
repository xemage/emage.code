# Security review T959 — T958 applies ADR-017 (rows R1 to R5, SEC-T806-03, SEC-T736-01 rest) — v1

- **Based on:** `docs/decisions/ADR-017-medium-acceptance-record-provenance.md` (Accepted 2026-12-09; read in full at the branch tip)
- **Based on:** `docs/artifacts/security-review-t806-adr-016-apply-v1.md` (SEC-T806-01 to -03) and `docs/artifacts/security-review-t734-t736-batch-h-v1.md` (SEC-T735-06, SEC-T736-01 rest; finding rows only)
- **Based on:** commits `3c8af218` (source, ADR notes, mirrors, registry, drift) and `7f9708b5` (tests) on `agent/backend-developer/T958`, on top of `1a1f0bba`. I read them in the worktree `../worktrees/agent-backend-developer-T958`. The "before" text is from the develop checkout.
- **Based on:** the orchestrator's evidence in the T959 brief:
  - the six new texts occur verbatim in the source;
  - the test file passes;
  - dropping the R1 comparison sentence on a copy fails 56 tests;
  - the developer reports a full suite of 3100 tests, OK (skipped=24).
- **Date:** 2026-12-09
- **Reviewer:** security-engineer (read-only; no shell, no test run)
- **Gate:** security

## Summary

- **Risk Level**: LOW
- **Findings**: 0 CRITICAL, 0 HIGH, 0 MEDIUM, 1 LOW
- **Status**: PASS

R1 to R5 are ADR-017's text, word for word, in the places the ADR names:
- `validation-gates/SKILL.md:70` and `:121`;
- `release-manager.md:43` and `:183`.

No standing rule is loosened. The fail-closed comparison sits with the top-level session, and the release manager is told not to compare its own record. The dated statement must now be made "before the user is asked" (stated in R2 itself, not only by reading it with D1). A review now has a reference point. The release document carries every date that O-B and O-C need.

The three ADR headers name exactly the superseded rows.

Pins and mutations:
- every new clause and the SEC-T806-03 sentence are pinned, in the source and in all mirrors;
- there are 28 new mutations;
- the two deviations the developer disclosed make the pins stricter.

The one LOW is in the ADR's own row text, not in the apply: the comparison names the user's words, the release version and the plan, but not the finding's id and grade.

## Checks

### 1. R1 to R5 applied verbatim, and nothing else changed?

Yes, by reading.

| Row | Place (worktree) | Result |
|---|---|---|
| R1 | `implementation/knowledge/skills/validation-gates/SKILL.md:70` | The old B1 first sentence gains ", and cites the plan or checkpoint section … the date the question was put." It is followed by the comparison sentence ending "if the section is missing or does not match, the acceptance does not hold." This is identical to ADR-017:88. |
| R2 | same line | D2 now reads ", made for that release before the user is asked, that it still holds." The reference-point sentence follows it, before "The review date is then the plan's deadline". This is identical to ADR-017:100 and in the required place. |
| R3 | `implementation/knowledge/agents/release-manager.md:183` | Insertion 1 sits after "and the current owner if it has changed". Insertion 2 sits after "with the Security Engineer review that confirms it". The slot equals ADR-017:122. "That review's artifact and date" and "the review date, which is the plan's deadline" are both kept, as the ADR requires. |
| R4 | `SKILL.md:121` | A new bullet directly after the W3 line (`:120`, unchanged). Identical to ADR-017:130. |
| R5 | `release-manager.md:43` | The sentence sits directly after "You record the user's acceptance …". Identical to ADR-017:140. Item 5 (`:46`) is unchanged. |

How I checked "nothing else changed":
- **Source.** I compared line 70 and lines 43 and 183 against the develop checkout. The only differences are the R1 insertion, the R2 replacement and R4's new line. I did not word-diff the rest of each file (see § What I did not verify).
- **Mirrors.** I read `.claude/skills/validation-gates/SKILL.md:69` and `:119-120`, which match the source. The other six mirrors rest on two things: the pin test, which checks every mirror against the same constants (`_files(…, *_MIRRORS)`), and the sync `--check`.

### 2. Nothing loosened?

No rule is loosened.

- **Fail closed.** A missing or mismatched section makes the acceptance not hold. It is pinned: `R1_VOID`, and mutations "R1 fail closed dropped" and "R1 mismatch only noted".
- **"Before the user is asked."**
  - In D1 it is unchanged.
  - R2 adds it to the dated statement, which only narrows when an earlier review serves.
  - The reference point for a review that names no release (the first release the user is asked about after its date) is the decided Q4. It gives a reading the old text lacked and widens nothing: such a review still needs the dated statement at any later release.
- **"An acceptance never covers a security finding graded critical or high, …"** It is unchanged at `SKILL.md:70` and is now pinned (`NEVER_COVERS`, test file lines 351-355).
- **One release only.** W2 and the user-only sentence are unchanged and pinned.
- **R5 narrows the release manager's role.** It must not compare its own record, in line with `validation-gates` § Guidelines. It gains no authority.
- **Immutable Security Constraints.** No diff touches `security-guidelines.md` or `AGENTS.md` (ADR-017 § Validation 7), as far as I read.

### 3. Superseded-in-part notes

Each note matches ADR-017 § Rows. None of the three headers changed in any other way; ADR-016's header lines 1-24 are identical to develop apart from the added line 19.

| ADR | Note (worktree) | ADR-017 § Rows |
|---|---|---|
| ADR-012 | line 9: "the first sentence of row B1 and the `mitigation` slot of row B3" | B1 first sentence (R1); B3 slot (R3 insertion 1) |
| ADR-015 | line 15: "the `mitigation` insertion of row C2" | C2 mitigation insertion (R3 insertion 2); the C2 deadline insertion stands |
| ADR-016 | line 19: "rows D2 and D3, and, extended, the later-release rule (O-C) of § Decision and item 1 of § Validation" | D2, D3 superseded; O-C and § Validation 1 extended |

Each note follows the form of ADR-015's earlier ADR-016 note and ends "The rest stands." I did not diff the bodies of the three ADRs (see § What I did not verify).

### 4. Pins and mutations

The test file is `tests/functional/test_release_self_review_text.py`.

**New clause pins.**
- `ADR_017_CLAUSES` (lines 343-349) has 9 entries, checked by `_b1_errors` (595-611) in the one § Verdict Rules paragraph. The entries are:
  - the cited section, its commit, and the date the question was put;
  - "top-level session compares";
  - "missing or does not match";
  - "acceptance does not hold (R1)";
  - R1 whole text;
  - "made for that release before the user is asked";
  - the reference point.
- Placement is pinned in three ways:
  - "R1 whole text" holds R1's two sentences together;
  - `B1_TEXT` holds R1 together with the rest of B1;
  - "D2 directly after D1" now ends with `R2_REFERENCE + " " + C1_IS_DEADLINE`.
- R3 is pinned through `B3_CLAUSES` (403-410): cited section, dates, review's artifact and date, dated statement, and the position of each insertion. The `B3_LINE` whole-line check covers it too.
- R4 is pinned by `_r4_input_errors` (640-649): the line verbatim, once, directly after `W3_LINE`, inside `### Release Gate`.
- R5 is pinned by `_r5_errors` (652-662): the sentence once, verbatim, in item 2, directly after the record sentence.
- All of these run on the source and on every mirror.

**Pins against ADR-017's text.**
- `test_r1_to_r5_are_the_text_of_adr_017` (934-944) requires each of these exactly once, in quotes, in ADR-017: R1, R2, insertions 1 and 2, R4 and R5.
- It also requires the record to contain the replaced texts and the R3 slot.

**Older pins kept.**
- The older texts are still pinned against their own ADRs: `B1_RECORD_ADR_012`, `B1_TEXT_ADR_012`, `D2_TEXT_ADR_016` and `C2_MITIGATION_ADR_015`.
- `B3_LINE_ADR_012` strips `R3_SOURCE` and the live `C2_MITIGATION`.
- `test_live_c1_is_adr_015_but_for_the_rows_of_adr_016` strips R2's reference sentence along with D1 and D2.
- No pin was removed without a replacement that is equal or stricter.

**Mutations.**

I count 28 new entries (lines 1161-1211):

| Group | Count |
|---|---|
| R1 | 6 |
| R2 | 3 |
| R3 | 4 |
| R4 | 2 |
| R5 | 2 |
| SEC-T806-03 ("or high" dropped) | 1 |
| SEC-T736-01 rest | 10 |

The 18 entries for R1 to R5 and SEC-T806-03 cover every item of ADR-017 § Test pins, groups 1 to 11. Group 7 (" before the user is asked" dropped) is done as `R2_BEFORE_ASKED` → "made for that release", which has the same effect. `MutationProof` also asserts that the unmutated source passes each checker.

**Deviation 1: D1 clauses tightened with their punctuation.** This is sound and necessary.
- `ADR_016_CLAUSES["before the user is asked"]` is now ", before the user is asked,". `["the acceptance does not hold"]` is now ", and the acceptance does not hold.".
- Reason: R2 now contains "before the user is asked" and R1 contains "the acceptance does not hold". The bare forms would therefore still be found if D1's own clause were deleted, so the old pins would go blind.
- The tightened forms match only D1. R2 has "release before the user is asked," with no comma before "before", and R1 has "; if the section … , the acceptance does not hold.".
- The `D1_TEXT` whole-text pin still holds as well, so the pin is strictly stronger.

**Deviation 2: `ADR_017_OLD` also holds the old B1 sentence.** This is sound and stricter than the ADR asked.
- `B1_RECORD_ADR_012` ends "as shown to the user." with a full stop, so it is not a substring of the live sentence (which continues ", and cites …"). It cannot fail falsely.
- It fails if the R1 citation is dropped, because that restores the old sentence exactly.

**Limit, unchanged since T806 and not graded.** Substring pins do not catch a new contradicting sentence added elsewhere in the paragraph.

### 5. SEC-T736-01 rest

| Item | Pin | Mutations |
|---|---|---|
| B2 (`security-engineer.md`, SLA paragraph) | `_b2_errors` (665-673): `B2_TEXT` once, ", or sooner …" inside the one SLA paragraph, `B2_OLD` absent. Checked against ADR-012 in quotes (`test_b1_and_b3_are_the_text_of_adr_012`). Source and 3 mirrors. | restored to ADR-011; lapsed deadline dropped |
| SEC-T720-05 (`orchestrator.md` Phase 5 step 4) | `_or_deploy_errors` (676-684): the line verbatim, once, inside Core Workflow Phase 5, with the old wording absent. Checked against plan-133 (lines 890-897). | restored; acceptance dropped |
| `release-workflow` line 233 (hotfix scope) | `RW_HOTFIX_LINE` in `RW_CLAUSES`, once (`_rw_errors`). Checked against plan-133. | restored; "whatever its grade" dropped |
| TD-T725-01 | `_vt_errors`, `_authoring_only_errors` and `_rw_authoring_errors`, over `validate-tasks`, `validate-workflow`, `testing-strategy` and `release-workflow`, with their mirrors. | one per file (4) |

`_authoring_only_errors` only catches the return of the exact old form "`prepare-release`,". A new unmarked mention written in some other form would pass, but the marker count of one still holds. This is not graded: TD-T725-01 is wording debt about an authoring-only command and protects no control.

### 6. Is the fix complete? Residue

I searched `implementation/knowledge/` and `docs/` in the develop checkout for "for that release, that it still holds", "Security Engineer review that confirms it" and "(owner, fix, deadline) as shown to the user".
- Inside `implementation/knowledge/`, the only hits are the two files T958 edits.
- Everything else is in ADRs, review artifacts and register v16. Those are historical or quoted text, not live rules.
- So the places ADR-017 R6 left unverified hold no copy that needs a change: `prepare-release.md`, `docs/wiki/`, `docs/releases/_template.md` and the orchestrator pointer.

The residue is SEC-T959-01 below, plus the installed root copies, which keep the old text until a root refresh. That drift is declared, and the refresh needs the user's approval at that moment.

## Findings

| Id | Grade | File:line | Issue | Recommendation |
|---|---|---|---|---|
| SEC-T959-01 | SECURITY:LOW | `implementation/knowledge/skills/validation-gates/SKILL.md:70` (from ADR-017:88, row R1, second sentence) | The fail-closed comparison covers "the user's words, the release version and the plan". It does not name the finding's id and grade. User answers are usually option labels, such as "Accept with all recommendations (Recommended)", and two accepted findings can share a plan shape: SEC-T660-01 and SEC-T665-01 have the same owner, fix and review date. So a record could pair a recorded question with the wrong finding and still pass the comparison as worded. Mitigating factors: the section is cited per finding, and a careful comparison reads the question, which names the finding. Not a defect of T958: the text is the user-accepted row, verbatim. | Track. Until a text change is decided, the next release plan should also have the top-level session's recorded verification compare the finding's id and grade, and the date the question was put, with the cited section. At the next edit of § Verdict Rules, consider the wording "compares the verdict's record of the user's words, the finding's id and grade, the release version and the plan with that section". That needs a superseding record. |

No finding is CRITICAL, HIGH or MEDIUM. No Immutable Security Constraint is touched. No control that `security-guidelines.md` requires is omitted, removed, disabled or weakened: the change adds conditions, a record duty and pins.

## Status of the closed findings

- **SEC-T735-06**: fixed by R1, R3 insertion 1 and R5, and pinned. It takes effect when T958 is merged; the root copies follow at the root refresh. Residue: SEC-T959-01.
- **SEC-T806-01**: fixed by R2, both parts (a) and (b), and pinned. Effective at merge.
- **SEC-T806-02**: fixed by R3 insertion 2 and R4, and pinned. Effective at merge.
- **SEC-T806-03**: fixed. The sentence is pinned (`NEVER_COVERS`, and "never covers after W2" for its place) and has a mutation that drops "or high".
- **SEC-T736-01 (rest)**: fixed. B2, SEC-T720-05, `release-workflow` line 233 and TD-T725-01 are pinned in the source and the mirrors, with 10 mutations.
- **SEC-T735-07**: out of scope; already fixed by ADR-016 W2.

ADR-017 Q5 means the rules apply to the next release verdict. The acceptances of SEC-T660-01 and SEC-T665-01 at that release need the cited section, its commit, the date the question was put and, under D2, the dated statement made before the question.

## What I did not verify

- **Tests and gates.** I ran nothing. These are the orchestrator's or developer's evidence:
  - the test file passing;
  - the 56-test failure for the R1 mutation;
  - the full suite of 3100 tests OK;
  - sync `--check` and registry `--check`.
- **The diff itself.** I read files at the branch tip and compared the changed lines with the develop checkout. I compared develop rather than `1a1f0bba`, assuming the two agree for these files. Only `git diff 1a1f0bba..7f9708b5` can show that nothing else changed elsewhere in the source files, in the bodies of ADR-012, ADR-015 and ADR-016, or in the registry and drift files.
- **Mirrors.** I read only the `.claude` validation-gates mirror. The other six rest on the pin test and sync `--check`.
- **`validate-tasks.md`, `orchestrator.md`, `security-engineer.md`, `release-workflow`.** I did not open them. That the pinned lines exist as constants is taken from the test passing.
- **`tests/golden/`.** Not opened (protected path). Whether a fixture quotes the changed text is **(unverified)**.
- **Count of test cases.** I did not count the 40 tests myself.
- **Token usage.** Not measured; I estimate about 75k, within the 80k budget.

## VERDICT: PASS

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 1 | 0 | 1 |

### Justification
R1 to R5 are ADR-017's text, in the places the ADR names (check 1). Nothing is loosened: fail closed, the "before the user is asked" timing, "An acceptance never covers …" and one release only all stand (check 2). The superseded-in-part notes match § Rows exactly (check 3). Every new clause, the SEC-T806-03 sentence and the SEC-T736-01 rest are pinned and mutated, and both disclosed deviations are stricter (checks 4 and 5). SEC-T959-01 is LOW, lies in the accepted row text, and is tracked as technical debt; PASS depends on that tracking.

### OWASP Coverage
The change is rule text and text pins, with no executable product code.

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes (who compares; the release manager does not check its own record; only the user accepts) | 0 |
| A02: Cryptographic Failures | No (not applicable) | 0 |
| A03: Injection | No (not applicable) | 0 |
| A04: Insecure Design | Yes (comparison scope, timing, reference point) | 1 |
| A05: Security Misconfiguration | No (not applicable) | 0 |
| A06: Vulnerable Components | No (no dependency change) | 0 |
| A07: Auth Failures | No (not applicable) | 0 |
| A08: Data Integrity Failures | Yes (pins, mutations, ADR text match, supersession notes) | 0 |
| A09: Logging & Monitoring | Yes (what the verdict and gate inputs record) | 0 |
| A10: SSRF | No (not applicable) | 0 |

## Gate Verdict

**Gate:** security
**Verdict:** PASS
**Conditions:** none. The LOW finding SEC-T959-01 goes to the next tracked-debt register.

## Task completion

- **Artifact**: this file, `docs/artifacts/security-review-t959-adr-017-apply-v1.md` (the orchestrator commits it).
- **Acceptance criteria**: brief items 1 to 6 are each answered (checks 1 to 6); the finding has a file, line, grade and recommendation; claims I did not verify are listed.
- **Follow-ups**:
  - the next register marks SEC-T735-06, SEC-T806-01, -02, -03 and SEC-T736-01 (rest) as fixed at merge, and adds SEC-T959-01;
  - the root refresh needs the user's approval;
  - the next release plan applies the comparison, including the id and grade per SEC-T959-01.
- **Blockers**: none.


## Orchestrator's addendum (2026-12-09)

- **The diff the reviewer did not run.** `git diff --numstat 1a1f0bba..7f9708b5` shows ADR-012, ADR-015 and ADR-016 with 1 line added and 0 removed each (the header notes only). The 15 changed files are the two sources, their 7 mirrors, the three ADR headers, `implementation/registry/index.json`, `tests/_baselines/root-install-drift.json` and the test file. Every removed test line has a replacement of equal or stricter form (checked by name: `"deadline move"`, `"mitigation slot"`, the D1 clauses, `ADR_016_OLD`, C2 deadline, W3, `C1_TEXT_ADR_015`).
- **Tests.** `tests.functional.test_release_self_review_text` passes at `7f9708b5`. A mutation on a detached copy that removes the R1 comparison sentence from the source fails 56 tests. The clean-worktree full suite result at the merge commit is recorded in plan-229 § Outcome.
- **SEC-T959-01** goes to the next tracked-debt register as tracked-LOW. Until then, the next release plan's recorded verification also compares the finding's id and grade and the date the question was put (the reviewer's interim measure).
