# ADR-017 — medium-acceptance-record-provenance

> Filename: `ADR-017-medium-acceptance-record-provenance.md` (zero-padded sequential, kebab-case slug).

- **Status**: Accepted. The user decided on 2026-12-09 (AskUserQuestion; question, answer and option description verbatim, as the orchestrator relayed them to the drafter).
  - The question as shown:
    > ADR-017 is drafted as Proposed (docs/decisions/ADR-017-medium-acceptance-record-provenance.md on branch agent/solution-architect/T957). It closes SEC-T735-06, SEC-T806-01 and SEC-T806-02. When you accept a SECURITY:MEDIUM for a release: (1) the verdict cites the plan or checkpoint section that records your question verbatim, with its commit and the date it was put; (2) before the merge, the top-level session compares the record with that section, and on a mismatch or a missing section the acceptance does not hold (fail closed); (3) the Security Engineer's dated statement must exist before you are asked, and a review that names no release counts for the first release you are asked about after its date; (4) the release record names the confirming review and its dates, and the release gate lists it as an input. No existing rule is loosened. It applies to every release verdict issued after acceptance, so the next release's acceptances (SEC-T660-01 and SEC-T665-01 return then) will need the cited section. Accept ADR-017?
  - The user's answer:
    > Accept with all recommendations (Recommended)
  - The option's description as shown:
    > The top-level session compares; fail closed on a mismatch or a missing section; the cited section carries its commit; a review that names no release counts for the first release you are asked about after its date; applies to every release verdict issued after acceptance.
  - Accepted ADRs are immutable; a change needs a superseding ADR. This record supersedes the rows named in § Rows of accepted ADRs this record supersedes.
  - Drafted as Proposed in T957 (commit `1875462e`). Until it was accepted, no ruling, verdict or knowledge edit could cite it as authority. Only the user accepts it. The acceptance is recorded in this header through a normal merge request (`git-workflow.md`).
  - The user's words are the quoted questions, answers and option descriptions, here and in § The user's decision. All other wording of this record is the drafter's.
- **Date**: 2026-12-09
- **Decider(s)**: the user (2026-12-09), and nobody else. solution-architect drafted it.
- **Tasks**: T957 (draft). The apply task, the Security Engineer review and the root refresh are created after the user's ruling ([plan-229](../plans/plan-229-release-acceptance-record-provenance.md) § Task Decomposition).
- **Requirements**:
  - [`docs/tasks/task-T957.md`](../tasks/task-T957.md) § 4; [plan-229](../plans/plan-229-release-acceptance-record-provenance.md) § User decision and § Routes.
  - SEC-T735-06 ([security review T734-T736](../artifacts/security-review-t734-t736-batch-h-v1.md) § 4).
  - SEC-T806-01 and SEC-T806-02 ([security review T806](../artifacts/security-review-t806-adr-016-apply-v1.md) § 5 and § Findings).
  - [ADR-011](ADR-011-user-accepted-medium-at-release.md) (not opened in T957, **(unverified)**), [ADR-012](ADR-012-medium-acceptance-record.md), [ADR-015](ADR-015-medium-plan-without-fix-and-passed-deadline.md), [ADR-016](ADR-016-security-engineer-confirmation-as-validity-condition.md).
- **Extends**: ADR-011, ADR-012, ADR-015 and ADR-016. **Supersedes**: parts of ADR-012, ADR-015 and ADR-016, as § Rows of accepted ADRs this record supersedes lists. The rest of each stands.
- **Out of scope**: SEC-T735-07. It is already fixed by ADR-016 row W2 (commit `018777cb`), per plan-229 § Routes.

## Context

A user-accepted `SECURITY:MEDIUM` can ship in one release. The acceptance holds only if the release verdict records, among other things, the remediation plan "as shown to the user" (ADR-012 B1). Three LOW findings say the record cannot be checked well enough:

- **SEC-T735-06.** "As shown to the user" has no source. The release manager writes the plan into the Conditions line, and no text requires anyone to compare it with what the user was shown.
- **SEC-T806-01.** ADR-016 row D2 lets an earlier review serve at a later release only with the Security Engineer's dated statement. (a) The sentence does not say the statement must exist before the user is asked; that follows only from reading D1 with it. (b) "An earlier review" and "a later release" have no reference point.
- **SEC-T806-02.** The `mitigation` slot names the confirming review, but not its date, nor the dated statement at a later release, nor the date the question was put. The Release gate inputs do not list the confirming review. So ADR-016's conditions O-B and O-C cannot be checked from the release document alone.

All three touch text that accepted ADRs fixed, so the change is this new record.

## The user's decision (2026-12-09)

Quoted from [plan-229](../plans/plan-229-release-acceptance-record-provenance.md). The plan is the only source for what was said.

The user's request:

> Settle SEC-T735-06/-07

The user's answer to the orchestrator's question:

> One ADR for all three (Recommended)

The option's description as shown:

> Solution-architect drafts ADR-017 covering SEC-T735-06, SEC-T806-01 and SEC-T806-02 (the plan cites where it was shown, the top-level session compares, and the confirming statement's date is recorded). You accept or reject it; then the writer applies it, Security reviews, and the rest of batch R can follow. Unblocks batch R.

The user then accepted this record on 2026-12-09 with the answer "Accept with all recommendations (Recommended)". The question and the option description are quoted verbatim in the header. Q1 to Q5 are decided as recommended (§ Points ruled with the acceptance).

## Decision

**1. Where the plan was shown (SEC-T735-06).** The release verdict cites the plan or checkpoint section that records the question to the user verbatim, with the commit that recorded it and the date the question was put. Before the release is merged, the top-level session's recorded verification compares the verdict's record (the user's words, the release version and the plan) with that section.

- **Who compares:** the top-level session. The release manager writes the record, so it does not check its own record (`validation-gates` § Guidelines; `release-manager` item 5 already makes its verdict an input to that verification, not a substitute).
- **On a mismatch, fail closed:** if the cited section is missing, or does not match the record, the acceptance does not hold. The finding then blocks the release as any unaccepted `SECURITY:MEDIUM` does, until it is fixed or the user accepts it again on a question that is on record.

**2. The dated statement (SEC-T806-01).** (a) The Security Engineer's dated statement that an earlier review still holds must be made for that release before the user is asked. (b) A review is made for the release it names. A review that names no release is made for the first release the user is asked about after the review's date. "Earlier" and "later" count from that release.

**3. The record shows its dates (SEC-T806-02).** The `mitigation` slot names, besides what it names today: the cited section with its commit and the date the question was put; and, for a "none possible in the harness" fix, the confirming review's artifact and date and, at a later release, the Security Engineer's dated statement with its date. The Release gate inputs list the cited section and the confirming review.

**What does not change.** Nothing here loosens a rule.

- An acceptance covers one release only. Only the user accepts; no agent grants, extends or infers an acceptance.
- An acceptance never covers a `SECURITY:CRITICAL` or `SECURITY:HIGH` finding, a breach of an Immutable Security Constraint, or a required control that is omitted, removed, disabled or weakened.
- ADR-016's four validity conditions, O-A to O-D, and W1 to W3 stand. Decision 2 only states, in the D2 sentence, what ADR-016 § Decision already reads into it (O-B with O-C).
- ADR-012's rules on deadlines and owners, and ADR-015 Rule 1, Rule 2 and O1 to O7, stand.
- The rule stays defined once, in `validation-gates` § Verdict Rules. `security-guidelines.md`, `AGENTS.md` and the PoC track are not touched.
- The production default stays "fix first".

## Files and lines this decision changes

None of these edits is made in T957. The apply task makes them, in `implementation/knowledge/` only, never in derived folders. Line numbers as read on 2026-12-09 in the T957 worktree. I have no search tool; places outside the files I read are **(unverified)**.

### R1 — the record and the comparison (SEC-T735-06)

File: `implementation/knowledge/skills/validation-gates/SKILL.md:70` (§ Verdict Rules). Replace the sentence (ADR-012 row B1, first sentence):

Current text:

> The acceptance holds only if the release verdict records the user's words verbatim with the date, the finding's id and grade, the release version the user was asked about, and its remediation plan (owner, fix, deadline) as shown to the user.

New text (two sentences):

"The acceptance holds only if the release verdict records the user's words verbatim with the date, the finding's id and grade, the release version the user was asked about, and its remediation plan (owner, fix, deadline) as shown to the user, and cites the plan or checkpoint section that records the question verbatim, with the commit that recorded it and the date the question was put. Before the release is merged, the top-level session's recorded verification compares the verdict's record of the user's words, the release version and the plan with that section; if the section is missing or does not match, the acceptance does not hold."

### R2 — the dated statement and its reference point (SEC-T806-01)

File: `implementation/knowledge/skills/validation-gates/SKILL.md:70` (§ Verdict Rules). Replace the sentence (ADR-016 row D2):

Current text:

> At a later release that ships the finding, an earlier review confirms only with the Security Engineer's dated statement, for that release, that it still holds.

New text (two sentences, in the same place: directly after the consequence sentence of ADR-016 D1, before "The review date is then the plan's deadline"):

"At a later release that ships the finding, an earlier review confirms only with the Security Engineer's dated statement, made for that release before the user is asked, that it still holds. A review is made for the release it names, or, if it names none, for the first release the user is asked about after its date; "earlier" and "later" count from that release."

The first sentence is the reviewer's wording candidate from SEC-T806-01, unchanged. The second gives the reference point.

### R3 — the `mitigation` slot (SEC-T806-02, and SEC-T735-06)

File: `implementation/knowledge/agents/release-manager.md:183` (verdict block, § Conditions). Two insertions in the `mitigation=[...]` slot. The rest of the line is unchanged.

Current `mitigation` slot:

> mitigation=[what; for a security finding, the remediation plan as shown to the user, with its owner and fix, and the current owner if it has changed; if the fix is "none possible in the harness", who could close it outside the harness, the plain statement that no harness fix exists with the Security Engineer review that confirms it, and the review date, which is the plan's deadline]

Insertion 1, directly after "and the current owner if it has changed":

", and the plan or checkpoint section that records the question verbatim, with the commit that recorded it and the date the question was put"

Insertion 2, directly after "with the Security Engineer review that confirms it":

", that review's artifact and date and, at a later release, the Security Engineer's dated statement for this release with its date"

New `mitigation` slot, for reference (the two insertions applied, nothing else):

> mitigation=[what; for a security finding, the remediation plan as shown to the user, with its owner and fix, and the current owner if it has changed, and the plan or checkpoint section that records the question verbatim, with the commit that recorded it and the date the question was put; if the fix is "none possible in the harness", who could close it outside the harness, the plain statement that no harness fix exists with the Security Engineer review that confirms it, that review's artifact and date and, at a later release, the Security Engineer's dated statement for this release with its date, and the review date, which is the plan's deadline]

"That review's artifact and date" is the date of the confirming review. It is not "the review date", which is the plan's deadline (ADR-015 O1). The apply task keeps both phrases as written, so the two cannot be confused.

### R4 — the Release gate inputs (SEC-T806-02)

File: `implementation/knowledge/skills/validation-gates/SKILL.md`, § Gate Input Requirements, § Release Gate. Add one bullet directly after line 120 (the ADR-016 W3 line, which is unchanged). There is no current text; this is an addition:

"- For every security finding graded medium that the user accepted for this release: the plan or checkpoint section that records the question verbatim, with its commit and the date the question was put, and, if the plan's fix is "none possible in the harness", the Security Engineer's confirming review with its date and, at a later release, the Security Engineer's dated statement for this release (§ Verdict Rules)"

### R5 — the release manager's duty (SEC-T735-06)

File: `implementation/knowledge/agents/release-manager.md:43` (§ Release Gate Policy, item 2). Add one sentence directly after this current sentence, which is unchanged:

> You record the user's acceptance in the verdict; you never grant, extend or infer one, and an acceptance given for an earlier release does not cover this one.

Added sentence:

"In the `mitigation` slot you cite where the question was put on record; you do not compare your record with that source yourself, because the top-level session's verification before the merge does (skill `validation-gates` § Verdict Rules)."

The brief named line 46 (item 5). Item 5 is about the independent check of the release files and is pinned verbatim as `E1_LINE`; the acceptance belongs to item 2. So I put the duty in item 2 and leave item 5 unchanged (row R6).

### R6 — places checked that need no change

| File:line | Why no change |
|---|---|
| `implementation/knowledge/agents/release-manager.md:46` (item 5) | It already makes the verdict an input to the top-level session's verification. R5 carries the new duty. |
| `implementation/knowledge/agents/security-engineer.md:86` | It points to § Verdict Rules and copies no record rule. |
| `implementation/knowledge/agents/orchestrator.md:262` | A pointer to item 2; no record rule. |
| `implementation/knowledge/skills/release-workflow/SKILL.md:113-114` | Pointers to § Verdict Rules. |
| `docs/releases/_template.md:88` | It points to the Conditions format; it does not copy the line. |

Not opened in T957 **(unverified)**: `implementation/knowledge/commands/prepare-release.md`, `docs/wiki/severity-and-grade-scales.md`, and the orchestrator's own Release-gate pointer (the `E3_LINE` pin). Before the apply task, the orchestrator should search `implementation/knowledge/`, `docs/wiki/` and `tests/functional/` for "as shown to the user", "for that release, that it still holds" and "Security Engineer review that confirms it". It should report any hit outside this record as a new finding.

## Rows of accepted ADRs this record supersedes

Each row below is superseded only as far as stated. The rest of each ADR stands. The apply step adds a header note "Superseded in part by" this record to ADR-012, ADR-015 and ADR-016, in the form ADR-016 used for ADR-015; nothing else in them is edited.

| ADR, row | What it fixed | Effect |
|---|---|---|
| ADR-012 B1, first sentence ("The acceptance holds only if …") | The record of the acceptance | **Superseded in part** by R1: the sentence gains the cited section, its commit and the question's date; the comparison sentence follows. B1's other sentences stand. |
| ADR-012 B3 (`mitigation` slot) | The Conditions line | **Superseded in part** by R3 (insertion 1). The rest of B3 stands. |
| ADR-015 C2 (`mitigation` insertion) | The "none possible" part of the slot | **Superseded in part** by R3 (insertion 2 inside it). C2's `deadline` insertion stands. |
| ADR-016 D2 | The later-release sentence | **Superseded** by R2. |
| ADR-016 D3 ("None" for `release-manager.md:183`) | No slot change | **Superseded** by R3. |
| ADR-016 § Decision, "A later release (O-C)" | The later-release rule | **Extended, not withdrawn**: R2 gives its reference point; the rule is the same. |
| ADR-016 § Validation 1 | "Four conditions, visible" | **Extended**: the release document also shows the review's date and, at a later release, the dated statement (this record § Validation). |

Not superseded: ADR-016 D1, D4 and W1 to W3; ADR-015 C1 (its live form, as ADR-016 left it), C3 and C4; ADR-012 B2; ADR-011 as ADR-012, ADR-015 and ADR-016 left it.

## Test pins the apply step must change

File: `tests/functional/test_release_self_review_text.py`. Read in T957, not run. Names are the file's constants.

**Pins that keep the older record's text** (because accepted ADRs are not edited):

| Constant now | Change |
|---|---|
| `B1_RECORD`, `B1_TEXT` | Keep as `B1_RECORD_ADR_012` and `B1_TEXT_ADR_012` for `test_b1_and_b3_are_the_text_of_adr_012`. Add live `B1_RECORD` (R1's first sentence) and `R1_COMPARE` (R1's second sentence); live `B1_TEXT` uses them. `ADR_016_CLAUSES["user-only acceptance"]` uses the live `B1_RECORD`. |
| `D2_FOR_RELEASE`, `D2_TEXT` | Keep as `D2_TEXT_ADR_016` for `test_d1_d2_and_w1_to_w3_are_the_text_of_adr_016`. Add live `D2_FOR_RELEASE` (", made for that release before the user is asked, that it still holds.") and `R2_REFERENCE` (R2's second sentence). `ADR_016_CLAUSES["D2 directly after D1"]`, `C1_RULE_1` and `C1_TEXT` use the live D2 and `R2_REFERENCE`. `test_live_c1_is_adr_015_but_for_the_rows_of_adr_016` must take out R2's text as well as D1 and D2 before comparing. |
| `C2_MITIGATION` | Keep as `C2_MITIGATION_ADR_015` for `test_c1_and_c2_are_the_text_of_adr_015`. Add `R3_SOURCE` (insertion 1) and `R3_DATES` (insertion 2); live `C2_MITIGATION` contains `R3_DATES`. `B3_LINE` uses both. `B3_LINE_ADR_012` must take out `R3_SOURCE` and `R3_DATES` before the C2 insertions. |
| `ADR_016_OLD` | Add `ADR_017_OLD = (D2_TEXT_ADR_016,)`; `_b1_errors` checks it is absent. |

**New pins**:

- `test_r1_to_r5_are_the_text_of_adr_017`: each of R1's two sentences, R2's two sentences, insertions 1 and 2, R4's bullet and R5's sentence occurs exactly once in quotes in this record (`adr.count('"' + text + '"') == 1`). It also checks that this record quotes the text it replaces (R1 and R2 current texts). Note: the current texts are block quotes here, not in double quotes, as ADR-016 quoted them; the test should look for them as plain substrings.
- `_b1_errors`: clauses "verdict cites the section", "commit that recorded it", "date the question was put", "top-level session compares", "missing or does not match", "acceptance does not hold (R1)", "made for that release before the user is asked", "reference point".
- `_b3_errors`: clauses for `R3_SOURCE` and `R3_DATES`.
- A new checker for R4, in the style of `_w3_errors`: the line verbatim, once, in § Release Gate inputs, directly after the W3 line.
- A new checker for R5 on `release-manager.md`: the sentence verbatim, once, in item 2, directly after the "You record the user's acceptance" sentence. Each new checker runs on the source and on every mirror.

**New mutations** (each must make its pin fail):

1. R1: drop ", and cites the plan or checkpoint section … the date the question was put".
2. R1: drop ", with the commit that recorded it".
3. R1: drop the comparison sentence.
4. R1: "the top-level session's recorded verification" changed to "the release manager".
5. R1: "; if the section is missing or does not match, the acceptance does not hold" dropped, or changed to "is noted".
6. R2: "made for that release before the user is asked" changed back to "for that release" (old text returns).
7. R2: " before the user is asked" dropped.
8. R2: the reference-point sentence dropped.
9. R3: insertion 1 dropped; insertion 2 dropped; "and date" dropped from insertion 2; the dated statement dropped from insertion 2.
10. R4: the bullet dropped; "with its date" dropped from it.
11. R5: the sentence dropped; "you do not compare your record with that source yourself" dropped.

**Also advisable in the same edit** (rest of batch R, plan-229 § Routes; the orchestrator decides): SEC-T806-03 (pin "An acceptance never covers …", with a mutation dropping "or high") and SEC-T736-01 (rest).

Update the module docstring to name ADR-017 and T957's apply task.

## Points ruled with the acceptance

These points were open in the Proposed draft. With the acceptance quoted in the header ("Accept with all recommendations (Recommended)"), **each of Q1 to Q5 is decided as in the "Recommended (decided)" column**, and § Decision applies as written. The user was shown the short form of each point in the option description quoted in the header. Where this table says more, the longer text is the drafter's recommended form. The "Alternative" column is kept as the record of what was not chosen.

| # | Point | Recommended (decided) | Alternative (not chosen) |
|---|---|---|---|
| Q1 | Who compares the record with the cited section? | The top-level session, in its recorded verification before the merge. It already verifies before the merge, and it does not write the record. | The release manager compares (it would check its own record); or the independent checker of item 5 compares (it checks the release files, not the question's source). |
| Q2 | What follows on a mismatch or a missing section? | Fail closed: the acceptance does not hold, and the finding blocks until it is fixed or the user accepts it again on a question that is on record. | A mismatch is only a finding, and the acceptance holds if the user's words match. |
| Q3 | Must the cited section carry the commit that recorded it? | Yes. Plans and checkpoints are not immutable files; the commit pins what the user was shown. | The section alone, without a commit. |
| Q4 | Reference point for a review that names no release. | It is made for the first release the user is asked about after its date. | A review that names no release does not confirm at all; a new review is needed. |
| Q5 | From when does it apply? | To every release verdict issued after this record is accepted, as ADR-016 O-D did. The orchestrator reports that v11.0.0 and v12.0.0 are already published, so the rule first applies to the next release's verdict. The acceptances of SEC-T660-01 and SEC-T665-01, which come back at that release, need the cited section and the dates. | Only to acceptances given after this record. |

Kept as a record: the question the drafter suggested in the Proposed draft. The question the user was actually shown is the one quoted in the header.

> ADR-017 is drafted as Proposed. It closes SEC-T735-06, SEC-T806-01 and SEC-T806-02: the verdict cites the plan or checkpoint section (with its commit) that records the question, and the date it was put; the top-level session compares the record with it before the merge, and the acceptance does not hold on a mismatch; the Security Engineer's dated statement must be made before you are asked, and "earlier"/"later" count from the release a review names; the `mitigation` slot and the Release gate inputs name the confirming review with its date. Five details are open (Q1 to Q5); the architect recommends an answer for each. Accept ADR-017?

Suggested option texts:

1. "Accept with all recommendations (Recommended)" — description: "Q1: the top-level session compares. Q2: fail closed; a mismatch or missing section means the acceptance does not hold. Q3: the cited section carries its commit. Q4: a review that names no release counts for the first release you are asked about after its date. Q5: applies to every release verdict issued after acceptance."
2. "Accept, but a mismatch is only a finding" — Q2 alternative; the other points as recommended.
3. "Accept, but a review must name its release" — Q4 alternative; the other points as recommended.
4. "I want to read it first".

## Alternatives considered

| Option | Pros | Cons | Why not chosen |
|---|---|---|---|
| **One ADR for all three, fail closed** | One edit of the same paragraph and slot; every date can be read from the release document | Longer Conditions line; one more check before the merge | **Recommended**; the user chose "One ADR for all three" |
| Keep all three as tracked LOW | No change | "As shown to the user" stays unchecked; O-B and O-C stay unreadable from the release document | Batch R stays blocked |
| Record the question inside the release document only | No cross-file citation | The release manager would be the only source of what was shown | Same gap as SEC-T735-06 |

## Consequences

- **Positive**
  - What the user was shown has a cited, committed source, and a party that did not write the record compares it.
  - O-B and O-C of ADR-016 can be checked from the release document alone.
- **Negative**
  - The Verdict Rules paragraph grows by two sentences; the Conditions line grows by two clauses.
  - The top-level session has one more comparison per accepted MEDIUM.
- **Risks**
  - *The question was never recorded.* Then the acceptance does not hold. Mitigation: the orchestrator records each question verbatim in the plan (as plan-229 does) before the release.
  - *The source is edited after the question.* Mitigation: the commit is cited (Q3); the comparison reads the section at that commit.
  - *A comparison skipped.* Text cannot enforce it. Mitigation: it is a recorded verification, and a missing record is visible at the merge.
- **Follow-ups** (none made in T957)
  - Apply task: R1 to R5 in `implementation/knowledge/`; header notes on ADR-012, ADR-015 and ADR-016; the test pins and mutations above.
  - The orchestrator runs `sync.mjs` and `generate-registry.py`; root drift is declared until a root refresh, which needs the user's approval at that moment.
  - Golden cases under `tests/golden/`: not opened. If a fixture quotes the changed text, the change needs a protected-path grant.
  - Security Engineer review of the applied change.
  - The next tracked-debt register marks SEC-T735-06, SEC-T806-01 and SEC-T806-02 as decided by this record, and fixed once the apply task is merged.

## Validation

The decision is correct if all of these hold:

1. **Source cited.** Every release verdict that ships an accepted `SECURITY:MEDIUM` cites the plan or checkpoint section with its commit and the date the question was put.
2. **Compared.** For each such finding, the top-level session's recorded verification before the merge states that it compared the record with that section.
3. **Fail closed.** No release ships such a finding when the section is missing or does not match.
4. **Dates visible.** For a "none possible in the harness" fix, the release document shows the confirming review's date and, at a later release, the dated statement, both before the question's date.
5. **One definition.** The rules stay in full only in `validation-gates` § Verdict Rules.
6. **Pinned.** Each mutation listed above fails a test.
7. **Tier 1 untouched.** No diff under this record edits `security-guidelines.md` or `AGENTS.md`.
