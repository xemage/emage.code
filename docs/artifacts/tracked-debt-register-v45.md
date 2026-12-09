# Artifact: tracked-debt-register-v45.md

> Immutable once produced; revisions bump `<N>`.

Based on: `docs/artifacts/tracked-debt-register-v44.md` (831 ids; v44 and earlier stay the record for the text of every id that did not change here, and for every id that was `fixed` or `obsolete` there); `docs/plans/plan-231-tracked-debt-register-v45.md` (§ User request, § Facts since v44, § The orchestrator's expected delta, § Task Decomposition) and `docs/tasks/task-T961.md`; `docs/plans/plan-229-release-acceptance-record-provenance.md` (§ User request, § User decision, § Routes, § Addendum, § Outcome; T957 to T959); `docs/plans/plan-230-root-refresh-adr-017.md` (§ User request, § Outcome; T960); `docs/decisions/ADR-017-medium-acceptance-record-provenance.md` (header, § Decision, § Points ruled with the acceptance, Q5); `docs/decisions/ADR-016-security-engineer-confirmation-as-validity-condition.md` (row W2); `docs/artifacts/security-review-t959-adr-017-apply-v1.md` (§ 5, § 6, § Findings, § Status of the closed findings, § Orchestrator's addendum). Section 5 is carried from v44 § 5, which is self-contained, with batch R's row changed. Requirements and architecture artifacts: none apply (a debt register). Decision IDs referenced: ADR-011, ADR-012, ADR-013, ADR-014, ADR-015, ADR-016, ADR-017 (ADR-017 accepted in the range; ADR-012, ADR-015 and ADR-016 superseded in part by it).

## Metadata

- **Producer**: tech-lead (read-only on source; the only file written in the repository is this artifact). **Task**: T961 (plan-231). **Date**: 2026-12-09.
- **Tree read**: branch `agent/tech-lead/T961` (develop `76979ab6` plus the plan-231 commit `caf9c575`). The range for "lines added since v44" is `fa99b4ab..76979ab6`: 31 files, 1146 lines added, 51 removed (read here: `git diff --shortstat`, `--name-only`). The files: `implementation/knowledge/skills/validation-gates/SKILL.md`, `implementation/knowledge/agents/release-manager.md`, their 7 mirrors under `implementation/.<platform>/` and the same 7 root copies, `implementation/registry/index.json`, `tests/_baselines/root-install-drift.json`, `tests/functional/test_release_self_review_text.py`, ADR-012, ADR-015, ADR-016 (header notes), ADR-017 (new), `docs/artifacts/security-review-t959-adr-017-apply-v1.md`, plan-229, plan-230, `docs/tasks/task-T957.md` to `task-T960.md` and rows of `docs/tasks/completed-tasks.md`. `.gitlab-ci.yml` did not change. The two merges on develop's first-parent line after `fa99b4ab` are `0b8b7de0` (squash `3c1ccddd`, T957 to T959) and `76979ab6` (squash `24d2d75c`, T960) (read here: `git log --first-parent`).
- **Review mode**: read-only. "Unchanged" means no source in the range names the id with a change of status, checked by searching the added lines for every id-like token (section 1.2). "Read here" means a grep, line read or `git` query on this tree. Anything not traced is **(unverified)**.
- **Not opened**: `tests/golden/held-out/`, any `.env*` or credential file, any token file, the user's secret stores and settings files, the CWSO repository, any GitLab job log. No network call was made. No credential, token value or network address is written here.
- **Policy** (unchanged, the user 2026-10-23): "Track LOW items as debt, stop chasing (Recommended)". Status vocabulary, id prefixes and what counts as a debt id: as in v5 and v26.
- **Batch letters**: **R shrinks** from 7 to 2: six ids fixed (SEC-T735-06, SEC-T735-07, SEC-T736-01, SEC-T806-01, -02, -03), SEC-T693-07 stays, and the new SEC-T959-01 enters (section 1.4). Its route precondition is met (plan-229 § Routes). No other batch changes size or members. V stays ended (0); AC stays closed as an effort, maintenance only (v43).

## 1. Summary

v45 holds **832 ids**: the 831 of v44 and **1 new** (SEC-T959-01, minted by T959, tracked-LOW). After v45: **704 fixed**, **47 accepted**, **16 obsolete**, **1 open**, **64 tracked-LOW**.

- **Open above LOW: nothing.** The one open id is K-20 (live checks, the user; no grade). The new id is `SECURITY:LOW`. TD-T808-01 has no reviewer's grade (the orchestrator's id, called LOW). SEC-T660-01 and SEC-T665-01 stay **accepted MEDIUM for v12.0.0 only** (accepted, not open); at the next release they need ADR-017's record (section 6.1, item 54). TD-T697-07 (MEDIUM) stays accepted, not release-shipped, ending 2027-01-29.
- **Batch R, six fixed**: SEC-T735-06, SEC-T806-01, SEC-T806-02 by ADR-017 rows R1 to R5 (T958, `3c8af218`, `7f9708b5`; T959 PASS); SEC-T806-03 and SEC-T736-01 (the rest, so the whole id) by T958's pins (`7f9708b5`; T959 PASS); SEC-T735-07 by ADR-016 row W2 (SEC-T802-02), commit `018777cb` (plan-157), a correction of the record (it was fixed before v16; registers v7 to v44 carried it as tracked-LOW).
- **New**: SEC-T959-01 (`SECURITY:LOW`, tracked) in batch R, with an interim measure that binds the next release (item 54 point 2).
- **Unchanged**: SEC-T881-02 stays tracked-LOW in X on hold ("Keep the lock (Recommended)", 2026-11-21). SEC-T932-03, SEC-T947-01, -02 still wait for the first `v*` tag pipeline (item 52 points 17 and 18). SEC-T693-07 stays in R, on trigger.
- **Root refresh**: T960 emptied the drift (plan-230 Outcome; read here: `tests/_baselines/root-install-drift.json` holds `"drift": []`).
- **Section 5**: 65 ids (64 tracked-LOW + K-20), v44's rows with R changed. **Next-release checklist**: as v44 plus **item 54** (ADR-017's record duties and SEC-T959-01's interim comparison): 38 numbers. **Dates**: as v44, today 2026-12-09. **User actions**: as v44; no question open.

Arithmetic, from the v44 totals:

| Status | v44 | leaves | enters | v45 |
|---|---:|---|---|---:|
| fixed | 698 | | + 6 from tracked-LOW (SEC-T735-06, SEC-T735-07, SEC-T736-01, SEC-T806-01, -02, -03) | **704** |
| accepted | 47 | | | **47** |
| obsolete | 16 | | | **16** |
| open | 1 | | | **1** |
| tracked-LOW | 69 | - 6 fixed (as above) | + 1 new (SEC-T959-01) | **64** |
| **all** | **831** | | + 1 new | **832** |

Check: 704 + 47 + 16 + 1 + 64 = 832. Open or tracked: 64 + 1 = 65, the size of section 5.

### 1.1 Ids by v44 status and status now

| v44 status | ids | now fixed | now accepted | now obsolete | now open | now tracked-LOW |
|---|---:|---:|---:|---:|---:|---:|
| open | 1 | 0 | 0 | 0 | 1 | 0 |
| tracked-LOW | 69 | 6 | 0 | 0 | 0 | 63 |
| accepted | 47 | 0 | 47 | 0 | 0 | 0 |
| fixed | 698 | 698 | 0 | 0 | 0 | 0 |
| obsolete | 16 | 0 | 0 | 16 | 0 | 0 |
| **all v44 ids** | **831** | **704** | **47** | **16** | **1** | **63** |
| new in v45 | 1 | 0 | 0 | 0 | 0 | 1 |
| **all v45 ids** | **832** | **704** | **47** | **16** | **1** | **64** |

### 1.2 New ids by source and final status

| Source | Ids | Grade | Final status | Fixed by |
|---|---|---|---|---|
| T959 review (`security-review-t959-adr-017-apply-v1.md`, PASS) | SEC-T959-01 | `SECURITY:LOW` | tracked-LOW (1), batch R | — (interim measure: item 54 point 2) |

**Ids minted in the range: 1.** A search of the 1146 lines added in `fa99b4ab..76979ab6` (`git diff -U0`) for every token of the form `<LETTERS>-T<number>-<suffix>` or `<LETTERS>-<digits>` (which covers `ADR-<digits>`) finds **19 distinct literal tokens**, set against the text of registers v1 to v44 (word match; 44 files):

- **In no register (2)**: SEC-T959-01 (new; section 3); ADR-017 (a decision id, accepted in the range; not a debt id).
- **In earlier registers (17)**:
  - SEC-T735-06, SEC-T735-07, SEC-T736-01, SEC-T806-01, SEC-T806-02, SEC-T806-03: tracked-LOW in R; fixed here (section 2.2).
  - SEC-T693-07: tracked-LOW in R; named by plan-229 § Routes and § Addendum as staying on trigger; no change.
  - SEC-T660-01, SEC-T665-01: accepted MEDIUM for v12.0.0 only; named by ADR-017 Q5 and the T959 review as the acceptances that return at the next release; no change of status (section 6.1).
  - SEC-T720-05, SEC-T720-06, TD-T725-01: fixed since v5 to v7, with "no pin yet: SEC-T736-01 (rest)"; named as the texts T958 now pins; no change.
  - SEC-T802-02: fixed since v16 (ADR-016 W2); named as the route of SEC-T735-07; no change.
  - ADR-011, ADR-012, ADR-015, ADR-016: decision ids; ADR-012, ADR-015 and ADR-016 gained one "Superseded in part by ADR-017" header line each (T959 § Orchestrator's addendum); not debt ids.

**Duplicates: none.**

### 1.3 SEC-T881-02: unchanged

No source in the range changes it (the user, 2026-11-21: "Keep the lock (Recommended)"; it waits for item 17 of § 6.2, the next full regeneration). It stays tracked-LOW in X. This agrees with the plan.

### 1.4 My rulings

**SEC-T736-01 is fixed as a whole id.** Registers v5 to v44 carried it as "SEC-T736-01 (the rest)". v7 defines the rest as four missing pins: "no pin for B2 (`security-engineer.md:86`), SEC-T720-05 (`orchestrator.md:262`), `release-workflow:233`, or TD-T725-01. B1, B3, the hotfix eligibility and the pointer sentence are pinned" (read here). The T959 review § 5 shows each of the four pinned in the source and the mirrors, with 10 mutations (`_b2_errors`, `_or_deploy_errors`, `RW_HOTFIX_LINE` in `RW_CLAUSES`, `_vt_errors` / `_authoring_only_errors` / `_rw_authoring_errors`), and § Status of the closed findings says "SEC-T736-01 (rest): fixed". The part that was not "the rest" was pinned by T736 itself. So nothing of the id remains and it counts once, as fixed. T959 notes that `_authoring_only_errors` catches only the exact old form and does not grade it ("TD-T725-01 is wording debt ... and protects no control"); I mint no residue id.

**SEC-T735-07 is fixed by `018777cb`.** The finding asked for "An acceptance covers" in place of "It covers" at `validation-gates/SKILL.md:70` (T734-T736 review, row SEC-T735-07, read here). ADR-016 row W2 (SEC-T802-02) made exactly that change; the sentence "An acceptance covers only the release it was given for" occurs once in `implementation/knowledge/skills/validation-gates/SKILL.md` and is pinned as `W2_TEXT` in `tests/functional/test_release_self_review_text.py:292` (read here). The finding's route caveat ("This changes ADR-011's A1 text, so confirm the route first") was met by ADR-016's acceptance. The status change is a correction of the record, not a change in the range.

**SEC-T959-01 goes to batch R, not Q.** Its fix is a wording change in `validation-gates` § Verdict Rules (the T959 recommendation: "At the next edit of § Verdict Rules, consider the wording ... That needs a superseding record"), which is batch R's scope (release-gate text, ADR route), as SEC-T806-01 was. Batch Q's due point is a release condition: every Q item must be done in the next release document. SEC-T959-01 itself does not have to be fixed before the next release; only its interim measure binds that release. Putting the id in Q would state a stricter due point than any source sets, and would leave the measure without a checklist home. So: the id sits in R, on trigger (the next edit of § Verdict Rules, through a superseding record the user accepts); the interim comparison is a **release condition** as item 54 point 2 of § 6.2. This differs from the plan's suggested Q, which the plan left open ("Q ... or R ... give the reason").

**SEC-T735-06 is fixed although T959 names residue.** T959 § Status: "fixed by R1, R3 insertion 1 and R5, and pinned ... Residue: SEC-T959-01". The residue has its own id; I count SEC-T735-06 fixed.

**Carried from v44**: SEC-T950-01, -02 stay under the label AC; the triggers of SEC-T934-01, -02 remain my reading (v43 § 1.4). Batch R's route precondition is no longer my reading: plan-229 § Routes records it as met.

## 2. v44 ids re-checked

Every v44 `open`, `tracked-LOW` and `accepted` id (117) is covered: 6 changed. The v44 `fixed` and `obsolete` ids stay as v44 records them.

### 2.1 v44 `open` (1)

**Unchanged (1)**: K-20 (batch U, A-7). No source in the range records a live client check.

### 2.2 v44 `tracked-LOW` (69)

**Fixed (6)**, all batch R:

| Id | Finding (short; the reviews are the record) | Fixed by | Basis |
|---|---|---|---|
| SEC-T735-06 | "As shown to the user" has no source; nothing requires comparing the recorded plan with what was shown | ADR-017 R1, R3 insertion 1, R5 (`3c8af218`), pinned (`7f9708b5`) | T959 § Status ("fixed by R1, R3 insertion 1 and R5, and pinned"); plan-229 Outcome |
| SEC-T735-07 | "It covers only the release" lost its antecedent after B1 | ADR-016 W2 (SEC-T802-02), `018777cb` (plan-157) | plan-229 § Routes and Outcome; T959 § Status ("already fixed by ADR-016 W2"); ADR-017 header (out of scope, already fixed); section 1.4 |
| SEC-T736-01 | The rest: no pin for B2, SEC-T720-05, `release-workflow:233`, TD-T725-01 | T958's pins and 10 mutations (`7f9708b5`) | T959 § 5 and § Status; section 1.4 (whole id) |
| SEC-T806-01 | D2 did not say the dated statement must exist before the user is asked; "earlier" and "later" had no reference point | ADR-017 R2, parts (a) and (b) (`3c8af218`), pinned | T959 § Status; ADR-017 § Decision 2 |
| SEC-T806-02 | The `mitigation` slot did not name the confirming review's date or the dated statement; the gate inputs did not list the review | ADR-017 R3 insertion 2 and R4 (`3c8af218`), pinned | T959 § Status; ADR-017 § Decision 3 |
| SEC-T806-03 | The "An acceptance never covers ..." sentence was not pinned | `NEVER_COVERS` pin and a mutation dropping "or high" (`7f9708b5`) | T959 § Status |

**Unchanged (63)**, by batch: K 8, L 5, M 12, N 10, P 2, Q 5, R 1 (SEC-T693-07), X 6, Y 2, F 2, U 5 (U's sixth id is K-20, open), AB 3, AC 2: 8 + 5 + 12 + 10 + 2 + 5 + 1 + 6 + 2 + 2 + 5 + 3 + 2 = 63. The section 1.2 search agrees.

### 2.3 v44 `accepted` (47)

**Unchanged (47)**, with their v44 qualifiers (as v42 § 2.3). SEC-T660-01 and SEC-T665-01 are named in the range (ADR-017 Q5; T959 § Status) only for what their next acceptance needs; their status and qualifier do not change.

## 3. New ids

| Id | Grade | OWASP | Finding (short; the review is the record) | Status | Batch, due point |
|---|---|---|---|---|---|
| SEC-T959-01 | `SECURITY:LOW` | A01 (my mapping; the review's OWASP table is not repeated here) | The R1 fail-closed comparison covers "the user's words, the release version and the plan" but does not name the finding's id and grade; two accepted findings with the same plan shape (SEC-T660-01, SEC-T665-01) could be paired with the wrong recorded question and still pass. Not a defect of T958: the text is the user-accepted row, verbatim | tracked-LOW | R, on trigger: the next edit of § Verdict Rules, through a superseding record (candidate wording in the review); interim: item 54 point 2 (release condition) |

## 4. Decisions since v44

### 4.1 The user's (words verbatim as recorded)

| Date | Words | What the source records | Source |
|---|---|---|---|
| 2026-12-09 | "v44 go" | Register v44 (plan-228: T956) | plan-231 § Facts |
| 2026-12-09 | "Settle SEC-T735-06/-07" | Request that opened plan-229 | plan-229 § User request |
| 2026-12-09 | "One ADR for all three (Recommended)" | Route of SEC-T735-06, SEC-T806-01, SEC-T806-02: one ADR, ADR-017 | plan-229 § User decision (question quoted there) |
| 2026-12-09 | "Accept with all recommendations (Recommended)" | ADR-017 accepted, Q1 to Q5 as recommended | ADR-017 header (question and option description quoted there); plan-229 § Addendum |
| 2026-12-09 | "run the refresh now" | Root refresh T960 (plan-230) | plan-230 § User request |
| 2026-12-09 | "Then v45" | This register (plan-231: T961) | plan-231 § User request; plan-230 § User request |

I did not verify the words beyond those records. **No risk was accepted in the range**, by the user or by an agent. ADR-017 is a decision on record duties for acceptances, not an acceptance; it loosens no rule (ADR-017 § Decision, "Nothing here loosens a rule"; T959: "the change adds conditions, a record duty and pins").

### 4.2 The orchestrator's rulings, and mine

| Item | Decision | By | Source |
|---|---|---|---|
| SEC-T735-07 recorded as fixed by `018777cb` | Route, as a correction of the record | the orchestrator; verified here | plan-229 § Routes; section 1.4 |
| SEC-T806-03 and SEC-T736-01 (rest) folded into the ADR-017 apply task | Batch R's triggers fire with the release-gate text edit | the orchestrator | plan-229 § Routes and § Addendum |
| SEC-T693-07 stays on trigger | No text fix; closes only if an enforced control is built | the orchestrator (carried) | plan-229 § Routes, § Outcome |
| SEC-T959-01 tracked; interim comparison at the next release | Reviewer's interim measure, adopted | the orchestrator | T959 § Orchestrator's addendum |
| SEC-T736-01 fixed as a whole id; SEC-T959-01 in R, not Q | Register's readings | **mine** | section 1.4 |
| Merges, pinned shas, suite counts, pipelines, ledger, root refresh | As plan-231 § Facts | the orchestrator's record | section 8 |

### 4.3 Differences on the record

- **Against the orchestrator's expected delta: none in ids or counts.** 832 ids, fixed 704, accepted 47, obsolete 16, open 1, tracked-LOW 64; section 5 of 65. I derive the same from v44 and the sources (sections 1, 1.2, 2, 3).
- **One difference in placement**: the plan expected "Batch R keeps one id, SEC-T693-07" and suggested Q for SEC-T959-01. I place SEC-T959-01 in R (section 1.4), so R holds **2** ids and Q stays at 5. The interim measure is a release condition through item 54.
- **Brief wording**: `task-T961.md` § 4 says the counts "match the derivation from v42"; plan-231 and this register derive from v44 (v44 derives from v43, v43 from v42). I read "v42" as a carried slip and derive from v44.
- **Batch R's precondition**: met (plan-229 § Routes: "Batch R's precondition (v12 to v44) is met by this route"). The v43 § 4.3 caveat is closed.
- **Ledger.** Plan-231 § Facts: "0 active, 755 completed before T961". Read here: 755 `| T` rows in `docs/tasks/completed-tasks.md` and one in `active-tasks.md` (T961).
- **Pinned shas.** `ac520410` (!756), `cbb9ff43` (!757) and `9b644a0e` (!758) are taken from plan-231 § Facts and not traced here.
- **Budgets.** Plan-229 Outcome records T957 at about 134k against 80k, T958 at about 161k against 150k and T959 at about 169k against 80k; noted, not a debt id.

## 5. Open items by LOW batch

Every row is self-contained: scope, ids, owner and trigger are resolved from the register that last stated them (listed in Based on), and the **due point** says when the batch must be done. Sizes and members are v44's, unchanged except batch R (7 to 2). Where membership was carried as "as vN § 5", the ids below are the last literal list plus the later "new" entries, and the size agrees at every step; they were not re-checked id by id against every register in between **(unverified beyond the chain)**. "Item N" is a number of the next-release checklist (section 6.2).

Due-point kinds: **release condition** (must be done before the next release is tagged), **release check** (looked at during release preparation, not a condition), **tag pipeline** (proved or acted on at the first `v*` tag pipeline), **on trigger** (done when the named change happens; no date), **external**, **user**, **on hold**.

| Batch | Scope | Ids | Size | Owner | Due point |
|---|---|---|---:|---|---|
| K | Security runtime (`security-audit` servers) | SEC-T714-02, SEC-T714-04, SEC-T714-06, SEC-T714-08, SEV-T690-02, SEV-T690-04, SEC-T665-07, SEC-T825-01 | 8 | devops-engineer; technical-writer (wiki residual of SEC-T714-06) | **On trigger**: the next change to `implementation/runtime/security/`; SEC-T665-07 on its reopening conditions; SEC-T825-01 at the next lock regeneration. Not a release condition |
| L | CWSO helper scripts in emage.code | SEC-T726-01, SEC-T726-02, SEC-T726-03, TD-T726-01, TD-T726-02 | 5 | devops-engineer | **On trigger**: the next change to the CWSO helper scripts; TD-T726-02 before the next Proxmox setup. Not a release condition |
| M | CWSO repository | SEC-T728-01, SEC-T727-01, SEC-T727-02 (these three first), SEC-T727-03, -04, -05, SEC-T728-02, -03, TD-T728-01, -02, -03, SEC-T696-07 | 12 | devops-engineer (in the CWSO repository; agent branch from CWSO `origin/develop`, MR into CWSO `develop`) | **On trigger**: the next CWSO change; TD-T728-02 adoptable since 2026-11-04; TD-T728-01 in the next CWSO release notes; SEC-T696-07 (b) before untrusted modules are accepted. Not an emage.code release condition |
| N | Release tooling, second round (`publish-release.py`, `verify-release-docs.py`, CI locks, the npm step) | SEC-T730-03, -04, -06, SEC-T731-03, -04, -05, SEC-T732-01, -02, TD-T808-01, QA-T818-04 | 10 | devops-engineer | **On trigger**: the next fixing round of the release tooling (no source binds it to a release); TD-T808-01 at the next version of the Brave record at the latest; **QA-T818-04 before the next probe tag** (item 46: until fixed, a probe tag is deleted on the remote and locally) |
| P | Upstream report to the Brave project | SEC-T702-08 (issue #377, filed by the user 2026-11-19), SEC-T925-01 | 2 | upstream (the Brave project) for the fix; devops-engineer for the pin bump that carries it (`docs/wiki/mcp-pin-bump-checklist.md`) | **External**: closes when a Brave release with the fix is published and pinned; **release check** at each Brave pin bump and at next-release preparation; SEC-T925-01 also before `brave_answers` is ever enabled |
| Q | Next release document and its gate rulings | TD-T723-01, SEC-T735-08, SEC-T735-09, TL-T780-09, TL-T821-01 | 5 | release-manager; the orchestrator routes | **Release condition**: each release's preparation (the next release document) |
| R | Release-gate text, third round | SEC-T693-07, SEC-T959-01 | 2 | the orchestrator routes each; for SEC-T959-01 a superseding record by solution-architect that the user accepts, then backend-developer or technical-writer to apply and re-pin, and a Security Engineer review | **On trigger**; the route precondition is **met** (plan-229 § Routes). SEC-T693-07: no text fix; it closes only if an enforced control is built (plan-133; nothing proposes one). SEC-T959-01: at the next edit of `validation-gates` § Verdict Rules, through a superseding record (T959 candidate wording); until then its **interim comparison is a release condition** (item 54 point 2). The id itself is not a release condition |
| V | Release gate, fourth round. **Ended** (plan-227) | none | 0 | devops-engineer | **Release condition met** (item 52) |
| X | The CI pin tests, the git fetch environment and the clone's CA file | SEC-T881-02, SEC-T932-03 (release-gate runner only), SEC-T934-01, SEC-T934-02, SEC-T947-01, SEC-T947-02 | 6 | devops-engineer | SEC-T881-02: **on hold** (the user, 2026-11-21, "Keep the lock (Recommended)"; waits for item 17, the next full regeneration). SEC-T932-03, SEC-T947-01, -02: **tag pipeline**: the first `v*` tag pipeline reads the five words (item 52 point 18.1), then the next plan replaces the five lines with one silent fail-closed check (point 18.2), which fixes SEC-T947-01 and SEC-T947-02 (a, b). SEC-T934-01, -02: **on trigger**, no source trigger; read here as the next edit of `scripts/check-git-ca-pin.sh` or the branch-fetch jobs' pin tests (my reading). Not a release condition (v42 § 6.2) |
| Y | Shipped text and records | SEC-T904-01, SEC-T904-03 | 2 | technical-writer (SEC-T904-01); devops-engineer (SEC-T904-03) | **On trigger**: SEC-T904-01 at the next edit of the pin-bump checklist page, and **at the latest before the next image bump**; SEC-T904-03 at the next edit of the `.gitlab-ci.yml` header |
| F | PoC scanner | SEC-011, SEC-T674-06 | 2 | backend-developer; devops-engineer | **On trigger**: the next PoC-scanner change. Not a release condition |
| U | Live checks and user | K-20 (open), SEC-T658-02, TD-T697-03, SEC-T694-10, SEC-T694-12, SEC-T695-06 | 6 | the user or an authorised live session | **User**: user actions A-2, A-7, A-11, A-15 (K-20 keeps the refused-call, launch and refused-read checks). No date; optional per v42 § 7 |
| AB | Opencode permission, third round: the generator's permission maps and their evidence runs | SEC-T856-02, SEC-T867-03, TL-T876-02 | 3 | devops-engineer (generator, tests and docs; the orchestrator assigns) | **On trigger**: the next change to the Opencode permission generator or its docs, or the next `mcp-agent-denials-evidence` run, whichever comes first; **release check** at next-release preparation (item 49) |
| AC | Installer source-scan tests. **Closed as an effort; maintenance only** (plan-225, "Close batch AC") | SEC-T950-01, SEC-T950-02 | 2 | devops-engineer | **On trigger** (ordinary maintenance, no round 4): the next edit of the scan helpers in `tests/functional/test_install_removed_platform_v11.py` or of `scripts/install.sh`'s notice functions, call sites or `.pi`/`.gemini` lines. A full-file pin of `install.sh` is not planned (T950 § 4). Not a release condition |


Total 8 + 5 + 12 + 10 + 2 + 5 + 2 + 0 + 6 + 2 + 2 + 6 + 3 + 2 = **65** = 64 tracked-LOW + 1 open (K-20). Against v44's 70: - 6 fixed (batch R) + 1 new (SEC-T959-01, batch R). **No open item carries a grade above LOW** on any scale; K-20 and TD-T808-01 have no reviewer's grade.

**By due point**: release conditions before the next release: **Q** (5) and **R's SEC-T959-01 interim comparison** (item 54 point 2; the id itself is on trigger); tag pipeline: X's SEC-T932-03, SEC-T947-01, -02; release checks: P, AB; before the next probe tag: N's QA-T818-04; before the next image bump: Y's SEC-T904-01; on hold: X's SEC-T881-02; user: U; the rest on trigger.

**Rows changed against v44: R** (7 to 2: six fixed, SEC-T959-01 new; renamed "third round"; precondition met). No other row changes.

## 6. Accepted risks, next release and dates

### 6.1 Accepted risks

As v44 § 6.1: **SEC-T660-01 and SEC-T665-01 are accepted by the user for v12.0.0 only** ("Accept for v12.0.0 (Recommended)", 2026-11-19), after T871 (ADR-016); review **2027-01-28** (ADR-015); each returns at the next release that ships it, to be fixed or accepted again (item 43). **New in v45**: ADR-017 applies to every release verdict issued after its acceptance on 2026-12-09 (Q5), so an acceptance of either at the next release also needs ADR-017's record (item 54). TD-T697-07 stays accepted, not release-shipped, ending **2027-01-29**. **SEC-T922-03** stays accepted LOW residue with v37's reopen condition; no source in the range meets it. No risk was accepted in the range.

### 6.2 Next release checklist (the release after v12.0.0)

v44 § 6.2 stands with its numbers and text (37 numbers; item 8 open; item 17 as amended in v29 and v31; item 52 with 18 points; item 53 with six points). Changes:

- **New item 54: ADR-017's record duties and SEC-T959-01's interim comparison.** For every release verdict issued after 2026-12-09 that rests on a user-accepted `SECURITY:MEDIUM` (at the next release: SEC-T660-01 and SEC-T665-01, item 43, if they are accepted again and not fixed):
  1. **ADR-017's record** (rows R1 to R5, now in `validation-gates` § Verdict Rules and `release-manager.md`): the verdict cites the plan or checkpoint section that records the question to the user verbatim, with the commit that recorded it and the date the question was put; the Security Engineer's dated statement that an earlier review still holds is made for that release **before** the user is asked (a review that names no release counts for the first release asked about after its date); the `mitigation` slot names the cited section with its commit and date and, for a "none possible in the harness" fix, the confirming review's artifact and date and, at a later release, the dated statement with its date; the Release gate inputs list the cited section and the confirming review. Before the merge, the top-level session's recorded verification compares the verdict's record (the user's words, the release version and the plan) with the cited section; on a missing section or a mismatch the acceptance does not hold (fail closed).
  2. **SEC-T959-01 interim** (release condition until a superseding text change): the same recorded verification also compares **the finding's id and grade, and the date the question was put**, with the cited section, for each of SEC-T660-01 and SEC-T665-01 separately (T959 § Findings and § Orchestrator's addendum).
  3. **Release notes** (my reading; no source requires it): the next release ships the changed `validation-gates` and `release-manager` text (stricter record duties; nothing loosened). No migration step is known; a note in the release document's changes list is enough.
- **Behaviour change in the range**: shipped knowledge text only (`implementation/knowledge/skills/validation-gates/SKILL.md`, `implementation/knowledge/agents/release-manager.md`, with mirrors and the registry); the root copies were refreshed by T960. No code, CI or installer change.
- **Item 52, points 17 and 18**: unchanged; no tag pipeline ran in the range. **Item 8** stays open.

Count: **38 numbers** (54 new); item 52 has **18 points**, item 53 six, item 54 three.

### 6.3 Dates

As v44 § 6.3; today is 2026-12-09.

- **Passed**: as v44.
- **Future**: **2027-01-28** GitLab token renewal and the SEC-T660-01 / SEC-T665-01 review; **2027-01-29** end of TD-T697-07; **2027-03-20** `test_ci_hash_pins.py` fails on the image review date (`ci_images_reviewed_on: 2026-11-19`; neither `.gitlab-ci.yml` nor that test changed in the range), 2027-03-19 the last passing day; **2027-11-30** the `WIKI_TOKEN` expires (renew before then with the same role, Planner, as `docs/wiki/README.md` documents).

## 7. User actions

v44 § 7 stands, with these changes:

- **Done**: "Settle SEC-T735-06/-07", "One ADR for all three (Recommended)", "Accept with all recommendations (Recommended)" (ADR-017), "run the refresh now" (T960) and "Then v45" for this register (section 4.1).
- **SEC-T881-02 on hold** (the user, 2026-11-21: "Keep the lock (Recommended)").
- **Optional: the scratch-project test job** (A-21), **K-20 / A-7** (the one-time live client checks, open), **the CI/CD variable check** (SEC-T751-05; item 52 point 7), the runner patching rule (item 44) and removing `/tmp/evidence-run`: as v44.

**Questions the user may rule on:** none open on the record. Batch R's carried precondition is settled (plan-229). Not a question now: when § Verdict Rules is next edited, SEC-T959-01's wording change comes to the user as a superseding record to accept (T959 § Findings).

## 8. Method, limits and validation

- **Carried statuses**: v44's rows and lists, plus the sources in Based on. Plan-231 § Facts is the only source for the merges (!756, !757, !758), the pinned shas, the suite count (3100 OK, skipped=25) and the pipelines. No network call was made; no job log was read.
- **The search for changes**: every id-like token was extracted from the 1146 lines added in `fa99b4ab..76979ab6` and set against the text of registers v1 to v44 (word match); the result is section 1.2 (19 distinct tokens: 2 in no register, of which 1 new debt id and 1 ADR; 17 in earlier registers, of which 6 change status).
- **Read here, beyond the sources' word**: SEC-T735-07's fix text in the source and its `W2_TEXT` pin; SEC-T736-01's four-part definition in v7; the drift baseline's empty list; the ledger counts.
- **Section 5**: carried from v44 § 5 (self-contained); only batch R's row and the totals changed.
- **Counting**: 1 id new (tracked-LOW); 6 status changes (tracked-LOW to fixed); section 5 has 65 ids.
- **Still unverified**:
  - Carried from v44 § 8.
  - The fix content of SEC-T735-06, SEC-T806-01 to -03 and SEC-T736-01 (rest) is taken from the T959 review, its addendum and plan-229 Outcome; the code and tests were not re-reviewed or re-run here.
  - The OWASP mapping of SEC-T959-01 (A01) is mine.
- **Not run here**: the suite, the pipelines, the mutations, the release gate, `--print-drift`.
- **Validators run before commit**: `python3 docs/tasks/validate-tasks.py`, `timeout 300 python3 -m unittest tests.functional.test_link_integrity`, `python3 -m unittest discover -s tests -p 'test_team_health*'` (exit codes in the T961 report).

## 9. Review mode and references

- Read-only review; no source modified. Reviewed by: Tech Lead.
- Inputs:
  - `tracked-debt-register-v44.md` (§ 5 carried); registers v1 to v44 (the token search, by grep; v7 for SEC-T736-01's definition); `plan-231-tracked-debt-register-v45.md`; `plan-229-release-acceptance-record-provenance.md`; `plan-230-root-refresh-adr-017.md`; `ADR-017-medium-acceptance-record-provenance.md`; `ADR-016-security-engineer-confirmation-as-validity-condition.md` (row W2); `security-review-t959-adr-017-apply-v1.md`; `security-review-t734-t736-batch-h-v1.md` (rows SEC-T735-06, -07); `security-review-t806-adr-016-apply-v1.md` (rows SEC-T806-01 to -03);
  - `git diff --shortstat`, `--name-only` and `-U0` of `fa99b4ab..76979ab6`; `git log --first-parent fa99b4ab..76979ab6`.
- Decision IDs: ADR-011, ADR-012, ADR-013, ADR-014, ADR-015, ADR-016, ADR-017.
