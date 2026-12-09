# Artifact: tracked-debt-register-v43.md

> Immutable once produced; revisions bump `<N>`.

Based on: `docs/artifacts/tracked-debt-register-v42.md` (827 ids; v42 and earlier stay the record for the text of every id, none of which changed here, and for every id that was `fixed` or `obsolete` there); `docs/plans/plan-226-tracked-debt-register-v43.md` (§ User request, § Facts since v42, § The orchestrator's expected delta, § Task Decomposition) and `docs/tasks/task-T953.md`; `docs/plans/plan-225-batch-ac-close-decision.md` (§ User decision, § What this decides, § Outcome; T952); the T952 row of `docs/tasks/completed-tasks.md`. For the section 5 batch table, which this register makes self-contained: section 5 of registers v12 (batches L, M, N, R, F), v14 (Q owner), v16 and v17 (K, N, R), v20, v21 and v26 (U), v22 and v38 (P), v26 (AB), v34 (Y), v36 (V), v39 (X, with § 3 for SEC-T934-01, -02) and v42 (X, AC). Requirements and architecture artifacts: none apply (a debt register). Decision IDs referenced: ADR-011, ADR-013 (the `.pi` never-delete rule behind SEC-T950-02), ADR-014, ADR-015, ADR-016 (carried in section 6.1; no decision in the range).

## Metadata

- **Producer**: tech-lead (read-only on source; the only file written in the repository is this artifact). **Task**: T953 (plan-226). **Date**: 2026-12-09.
- **Tree read**: branch `agent/tech-lead/T953` (develop `41e67bea` plus the plan-226 commit `b742a03f`). The range for "lines added since v42" is `8323d603..41e67bea`: 3 files, 63 lines added, 0 removed (read here: `git diff --shortstat`, `--name-only`): `docs/plans/plan-225-batch-ac-close-decision.md`, `docs/tasks/task-T952.md` and one row of `docs/tasks/completed-tasks.md`. No code, CI, script, test, wiki or release-document file changed. The one merge on develop's first-parent line after `8323d603` is `41e67bea` (T952) (read here: `git log --first-parent`).
- **Review mode**: read-only. "Unchanged" means no source in the range names the id with a change of status, checked by searching the added lines for every id-like token (section 1.2). "Read here" means a grep, line read or `git` query on this tree. Anything not traced is **(unverified)**.
- **Not opened**: `tests/golden/held-out/`, any `.env*` or credential file, any token file, the user's secret stores and settings files, the CWSO repository, any GitLab job log. No network call was made. No credential, token value or network address is written here.
- **Policy** (unchanged, the user 2026-10-23): "Track LOW items as debt, stop chasing (Recommended)". Status vocabulary, id prefixes and what counts as a debt id: as in v5 and v26.
- **Batch letters**: **AC is closed as an effort, maintenance only** (plan-225); its two ids stay in AC. No batch changes size or members.

## 1. Summary

v43 holds **827 ids**, the 827 of v42; **no new id and no status change**. After v43: **691 fixed**, **47 accepted**, **16 obsolete**, **1 open**, **72 tracked-LOW**.

- **Open above LOW: nothing.** The one open id is K-20 (live checks, the user; no grade). TD-T808-01 has no reviewer's grade (the orchestrator's id, called LOW). SEC-T660-01 and SEC-T665-01 stay **accepted MEDIUM for v12.0.0 only** (accepted, not open). TD-T697-07 (MEDIUM) stays accepted, not release-shipped, ending 2027-01-29.
- **Batch AC**: the user's "Close batch AC" (plan-225) answers v42 § 7 question 1 with option (a). No round 4; SEC-T950-01 and -02 stay tracked-LOW in AC, worked as ordinary maintenance when their trigger fires (section 5).
- **Unchanged**: SEC-T881-02 stays tracked-LOW in X on hold ("Keep the lock (Recommended)", 2026-11-21). SEC-T932-03, SEC-T947-01, -02 still wait for the first `v*` tag pipeline (item 52 points 17 and 18).
- **Section 5** now gives every batch's real scope, ids, owner, trigger and an explicit **due point**, resolved from the earlier registers instead of "as v37". **Next-release checklist**: as v42 (37 numbers; item 52 with 18 points). **Dates**: as v42, today 2026-12-09. **User actions**: v42 § 7 question 1 answered; no question open.

Arithmetic, from the v42 totals:

| Status | v42 | leaves | enters | v43 |
|---|---:|---|---|---:|
| fixed | 691 | | | **691** |
| accepted | 47 | | | **47** |
| obsolete | 16 | | | **16** |
| open | 1 | | | **1** |
| tracked-LOW | 72 | | | **72** |
| **all** | **827** | | | **827** |

Check: 691 + 47 + 16 + 1 + 72 = 827. Open or tracked: 72 + 1 = 73, the size of section 5.

### 1.1 Ids by v42 status and status now

| v42 status | ids | now fixed | now accepted | now obsolete | now open | now tracked-LOW |
|---|---:|---:|---:|---:|---:|---:|
| open | 1 | 0 | 0 | 0 | 1 | 0 |
| tracked-LOW | 72 | 0 | 0 | 0 | 0 | 72 |
| accepted | 47 | 0 | 47 | 0 | 0 | 0 |
| fixed | 691 | 691 | 0 | 0 | 0 | 0 |
| obsolete | 16 | 0 | 0 | 16 | 0 | 0 |
| **all v42 ids** | **827** | **691** | **47** | **16** | **1** | **72** |
| new in v43 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all v43 ids** | **827** | **691** | **47** | **16** | **1** | **72** |

### 1.2 New ids by source and final status

No source in the range mints an id.

**Ids minted in the range: none.** A search of the 63 lines added in `8323d603..41e67bea` (`git diff -U0`) for every token of the form `<LETTERS>-T<number>-<suffix>` or `<LETTERS>-<digits>` (which covers `ADR-<digits>`) finds **3 distinct literal tokens**, set against the text of registers v1 to v42 (word match; 42 files):

- **In no register (0)**.
- **In earlier registers (3)**: SEC-T950-01, SEC-T950-02 (tracked-LOW in AC since v42; named by plan-225 and the T952 row, which keep them tracked-LOW: no change); SEC-T780-03 (fixed at v40 as a recorded limit; named by plan-225 § What this decides, point 3, as a remaining control: no change).

**Duplicates: none.**

### 1.3 SEC-T881-02: unchanged

No source in the range changes it (the user, 2026-11-21: "Keep the lock (Recommended)"; it waits for item 17 of § 6.2, the next full regeneration). It stays tracked-LOW in X. This agrees with the plan.

### 1.4 My rulings

**Batch AC keeps its label and its two ids.** Plan-225 point 4 leaves the choice to the register: keep AC marked "closed as an effort; maintenance only", or move the ids to another maintenance batch. I keep them in AC: no other batch shares their surface (the installer source-scan tests and `scripts/install.sh`'s notice functions), and moving them would lose the link to T950 § 3 and § 4. AC's status column in section 5 says it is closed as an effort.

**Triggers that no source sets.** In resolving section 5, two triggers have no source text; I record my reading and mark it as such: SEC-T934-01 and -02 (v39 § 5 points to § 3, whose rows give only the remediation) and the route of SEC-T735-06 and -07 in batch R (last recorded as "still to be settled before batch R" in v17; no later register records a ruling; read here by grep over v18 to v42) (section 5, section 4.3).

## 2. v42 ids re-checked

Every v42 `open`, `tracked-LOW` and `accepted` id (120) is covered: none changed. The v42 `fixed` and `obsolete` ids stay as v42 records them.

### 2.1 v42 `open` (1)

**Unchanged (1)**: K-20 (batch U, A-7). No source in the range records a live client check.

### 2.2 v42 `tracked-LOW` (72)

**Unchanged (72)**, by batch: K 8, L 5, M 12, N 10, P 2, Q 5, R 7, V 3, X 6, Y 2, F 2, U 5 (U's sixth id is K-20, open), AB 3, AC 2: 8 + 5 + 12 + 10 + 2 + 5 + 7 + 3 + 6 + 2 + 2 + 5 + 3 + 2 = 72. Basis: plan-225 (SEC-T950-01, -02 stay tracked-LOW) and plan-226 § Facts ("No new finding, no status change"); the section 1.2 search agrees.

### 2.3 v42 `accepted` (47)

**Unchanged (47)**, with their v42 qualifiers (as v42 § 2.3). No source in the range names any of them.

## 3. New ids

None.

## 4. Decisions since v42

### 4.1 The user's (words verbatim as recorded)

| Date | Words | What the source records | Source |
|---|---|---|---|
| 2026-12-08 | "v42 go" | Register v42 (plan-224: T951) | plan-224 § User request; plan-226 § Facts |
| 2026-12-09 | "Close batch AC" | Answers v42 § 7 question 1 with option (a): batch AC closed as an active effort; no round 4; SEC-T950-01 and -02 stay tracked-LOW, worked as ordinary maintenance when their trigger fires | plan-225 § User decision, § What this decides |
| 2026-12-09 | "v43 go." | This register. The user's second sentence ("Afterwards, show the list of Batches, Scope, Items, Owner and when it's due and recommend the best next Batch") is for the orchestrator's report after the merge; plan-226 says it adds nothing to the register's scope. Section 5's due-point column serves it | plan-226 § User request |

I did not verify the words beyond those records. **No risk was accepted in the range**, by the user or by an agent.

### 4.2 The orchestrator's rulings, and mine

| Item | Decision | By | Source |
|---|---|---|---|
| Batch AC closed as an effort; SEC-T950-01, -02 tracked-LOW, maintenance only | The user's decision | the user (plan-225) | section 4.1 |
| SEC-T950-01, -02 stay under the label AC | Register's choice per plan-225 point 4 | **mine** | section 1.4 |
| Triggers of SEC-T934-01, -02 and the R route read where no source sets them | Marked as my reading | **mine** | section 1.4, section 5 |
| Merges, pipelines, suite counts, ledger, runtime proof | As plan-226 § Facts | the orchestrator's record | section 8 |

### 4.3 Differences on the record

- **Against the orchestrator's expected delta: none in ids or counts.** 827 ids, fixed 691, accepted 47, obsolete 16, open 1, tracked-LOW 72; section 5 of 73 with v42's batch sizes. I derive the same from v42 and the sources (sections 1, 1.2, 2).
- **SEC-T934-01, -02 have no source trigger.** v39 § 5 says "the new: section 3"; v39 § 3 gives the remediation only. Section 5 states my reading, marked.
- **Batch R's precondition.** Registers v11 to v17 say the route of SEC-T735-06 and -07 is "still to be settled before batch R"; v18 to v42 carry R "as v17" and no register records a ruling. So batch R is not ready to start until the orchestrator, or the user, routes those two ids. Plan-226 does not mention it.
- **Token budget.** The delegation gives 60k, the brief `task-T953.md` 50k. I worked to the lower figure.
- **Ledger.** Plan-226 § Facts: "0 active, 747 completed before T953". Read here: 747 `| T` rows in `docs/tasks/completed-tasks.md` and one in `active-tasks.md` (T953).
- **Pinned shas.** The pinned closeouts `8a147b7b` (!752) and `816bf4fa` (!753) are taken from plan-226 § Facts and not traced here.

## 5. Open items by LOW batch

Every row is now self-contained: scope, ids, owner and trigger are resolved from the register that last stated them (listed in Based on), and the **due point** says when the batch must be done. Sizes and members are v42's, unchanged. Where membership was carried as "as vN § 5", the ids below are the last literal list plus the later "new" entries, and the size agrees at every step; they were not re-checked id by id against every register in between **(unverified beyond the chain)**. "Item N" is a number of the next-release checklist (section 6.2).

Due-point kinds: **release condition** (must be done before the next release is tagged), **release check** (looked at during release preparation, not a condition), **tag pipeline** (proved or acted on at the first `v*` tag pipeline), **on trigger** (done when the named change happens; no date), **external**, **user**, **on hold**.

| Batch | Scope | Ids | Size | Owner | Due point |
|---|---|---|---:|---|---|
| K | Security runtime (`security-audit` servers) | SEC-T714-02, SEC-T714-04, SEC-T714-06, SEC-T714-08, SEV-T690-02, SEV-T690-04, SEC-T665-07, SEC-T825-01 | 8 | devops-engineer; technical-writer (wiki residual of SEC-T714-06) | **On trigger**: the next change to `implementation/runtime/security/`; SEC-T665-07 on its reopening conditions; SEC-T825-01 at the next lock regeneration. Not a release condition |
| L | CWSO helper scripts in emage.code | SEC-T726-01, SEC-T726-02, SEC-T726-03, TD-T726-01, TD-T726-02 | 5 | devops-engineer | **On trigger**: the next change to the CWSO helper scripts; TD-T726-02 before the next Proxmox setup. Not a release condition |
| M | CWSO repository | SEC-T728-01, SEC-T727-01, SEC-T727-02 (these three first), SEC-T727-03, -04, -05, SEC-T728-02, -03, TD-T728-01, -02, -03, SEC-T696-07 | 12 | devops-engineer (in the CWSO repository; agent branch from CWSO `origin/develop`, MR into CWSO `develop`) | **On trigger**: the next CWSO change; TD-T728-02 adoptable since 2026-11-04; TD-T728-01 in the next CWSO release notes; SEC-T696-07 (b) before untrusted modules are accepted. Not an emage.code release condition |
| N | Release tooling, second round (`publish-release.py`, `verify-release-docs.py`, CI locks, the npm step) | SEC-T730-03, -04, -06, SEC-T731-03, -04, -05, SEC-T732-01, -02, TD-T808-01, QA-T818-04 | 10 | devops-engineer | **On trigger**: the next fixing round of the release tooling (no source binds it to a release); TD-T808-01 at the next version of the Brave record at the latest; **QA-T818-04 before the next probe tag** (item 46: until fixed, a probe tag is deleted on the remote and locally) |
| P | Upstream report to the Brave project | SEC-T702-08 (issue #377, filed by the user 2026-11-19), SEC-T925-01 | 2 | upstream (the Brave project) for the fix; devops-engineer for the pin bump that carries it (`docs/wiki/mcp-pin-bump-checklist.md`) | **External**: closes when a Brave release with the fix is published and pinned; **release check** at each Brave pin bump and at next-release preparation; SEC-T925-01 also before `brave_answers` is ever enabled |
| Q | Next release document and its gate rulings | TD-T723-01, SEC-T735-08, SEC-T735-09, TL-T780-09, TL-T821-01 | 5 | release-manager; the orchestrator routes | **Release condition**: each release's preparation (the next release document) |
| R | Release-gate text, second round | SEC-T735-06, SEC-T735-07, SEC-T736-01 (the rest), SEC-T693-07, SEC-T806-01, SEC-T806-02, SEC-T806-03 | 7 | the orchestrator routes each; an ADR by solution-architect for SEC-T806-01, -02 if the text is to change; devops-engineer or backend-developer for SEC-T806-03; suggested: technical-writer for text, devops-engineer for pins | **On trigger**, with a precondition: the route of SEC-T735-06 and -07 is to be settled before batch R starts (v12 to v17; no ruling recorded since, my reading, section 4.3); SEC-T806-01 at the next edit of § Verdict Rules; SEC-T806-03 at the next edit of its test; the rest at the next change to the release-gate text. Not a release condition |
| V | Release gate, fourth round | SEC-T900-02, SEC-T900-04, SEC-T900-06 | 3 | devops-engineer | **Release condition**: the next change to `scripts/verify-release-docs.py`, and **at the latest before the next tag's release document is gated** (item 52) |
| X | The CI pin tests, the git fetch environment and the clone's CA file | SEC-T881-02, SEC-T932-03 (release-gate runner only), SEC-T934-01, SEC-T934-02, SEC-T947-01, SEC-T947-02 | 6 | devops-engineer | SEC-T881-02: **on hold** (the user, 2026-11-21, "Keep the lock (Recommended)"; waits for item 17, the next full regeneration). SEC-T932-03, SEC-T947-01, -02: **tag pipeline**: the first `v*` tag pipeline reads the five words (item 52 point 18.1), then the next plan replaces the five lines with one silent fail-closed check (point 18.2), which fixes SEC-T947-01 and SEC-T947-02 (a, b). SEC-T934-01, -02: **on trigger**, no source trigger; read here as the next edit of `scripts/check-git-ca-pin.sh` or the branch-fetch jobs' pin tests (my reading). Not a release condition (v42 § 6.2) |
| Y | Shipped text and records | SEC-T904-01, SEC-T904-03 | 2 | technical-writer (SEC-T904-01); devops-engineer (SEC-T904-03) | **On trigger**: SEC-T904-01 at the next edit of the pin-bump checklist page, and **at the latest before the next image bump**; SEC-T904-03 at the next edit of the `.gitlab-ci.yml` header |
| F | PoC scanner | SEC-011, SEC-T674-06 | 2 | backend-developer; devops-engineer | **On trigger**: the next PoC-scanner change. Not a release condition |
| U | Live checks and user | K-20 (open), SEC-T658-02, TD-T697-03, SEC-T694-10, SEC-T694-12, SEC-T695-06 | 6 | the user or an authorised live session | **User**: user actions A-2, A-7, A-11, A-15 (K-20 keeps the refused-call, launch and refused-read checks). No date; optional per v42 § 7 |
| AB | Opencode permission, third round: the generator's permission maps and their evidence runs | SEC-T856-02, SEC-T867-03, TL-T876-02 | 3 | devops-engineer (generator, tests and docs; the orchestrator assigns) | **On trigger**: the next change to the Opencode permission generator or its docs, or the next `mcp-agent-denials-evidence` run, whichever comes first; **release check** at next-release preparation (item 49) |
| AC | Installer source-scan tests. **Closed as an effort; maintenance only** (plan-225, "Close batch AC") | SEC-T950-01, SEC-T950-02 | 2 | devops-engineer | **On trigger** (ordinary maintenance, no round 4): the next edit of the scan helpers in `tests/functional/test_install_removed_platform_v11.py` or of `scripts/install.sh`'s notice functions, call sites or `.pi`/`.gemini` lines. A full-file pin of `install.sh` is not planned (T950 § 4). Not a release condition |

Total 8 + 5 + 12 + 10 + 2 + 5 + 7 + 3 + 6 + 2 + 2 + 6 + 3 + 2 = **73** = 72 tracked-LOW + 1 open (K-20). Against v42's 73: no change. **No open item carries a grade above LOW** on any scale; K-20 and TD-T808-01 have no reviewer's grade.

**By due point**: release conditions before the next release: **Q** (5) and **V** (3); tag pipeline: X's SEC-T932-03, SEC-T947-01, -02; release checks: P, AB; before the next probe tag: N's QA-T818-04; before the next image bump: Y's SEC-T904-01; on hold: X's SEC-T881-02; user: U; the rest on trigger.

**Rows changed against v42: none in ids or sizes.** AC's scope now says "closed as an effort; maintenance only"; every row gains its resolved text and a due point.

## 6. Accepted risks, next release and dates

### 6.1 Accepted risks

As v42 § 6.1, unchanged: **SEC-T660-01 and SEC-T665-01 are accepted by the user for v12.0.0 only** ("Accept for v12.0.0 (Recommended)", 2026-11-19), after T871 (ADR-016); review **2027-01-28** (ADR-015); each returns at the next release that ships it, to be fixed or accepted again (item 43). TD-T697-07 stays accepted, not release-shipped, ending **2027-01-29**. **SEC-T922-03** stays accepted LOW residue with v37's reopen condition; no source in the range meets it. No risk was accepted in the range.

### 6.2 Next release checklist (the release after v12.0.0)

v42 § 6.2 stands with its numbers and text (37 numbers; item 8 open; item 17 as amended in v29 and v31; item 52 with 18 points, point 17 as extended in v39, point 18 from plan-222; item 53 with six points). Changes: none.

- **Behaviour change in the range: none.** Plan-225 is a record; no code, CI or shipped text changed. No migration note is needed.
- **Item 52, points 17 and 18**: unchanged; no tag pipeline ran in the range. **Item 8** stays open.
- Batch AC's closing is not a release condition; its debt is not a release condition (section 5).

Count: **37 numbers**, none new; item 52 has **18 points**, item 53 six.

### 6.3 Dates

As v42 § 6.3; today is 2026-12-09.

- **Passed**: as v42.
- **Future**: **2027-01-28** GitLab token renewal and the SEC-T660-01 / SEC-T665-01 review; **2027-01-29** end of TD-T697-07; **2027-03-20** `test_ci_hash_pins.py` fails (`ci_images_reviewed_on: 2026-11-19` at `.gitlab-ci.yml` line 25, re-read here; `.gitlab-ci.yml` did not change in the range), 2027-03-19 the last passing day; **2027-11-30** the `WIKI_TOKEN` expires (renew before then with the same role, Planner, as `docs/wiki/README.md` documents).

## 7. User actions

v42 § 7 stands, with these changes:

- **Done**: the user's "Close batch AC" (plan-225) and "v43 go." for this register (section 4.1).
- **SEC-T881-02 on hold** (the user, 2026-11-21: "Keep the lock (Recommended)").
- **Optional: the scratch-project test job** (A-21), **K-20 / A-7** (the one-time live client checks, open), **the CI/CD variable check** (SEC-T751-05; item 52 point 7), the runner patching rule (item 44) and removing `/tmp/evidence-run`: as v42.

**Questions the user may rule on:**

1. **Close batch AC: answered** (plan-225, "Close batch AC"): option (a); no round 4; SEC-T950-01 and -02 tracked-LOW, maintenance only (section 5).
2. **SEC-T932-03's route: decided** (plan-222), as v42.
3. **SEC-T702-09's record: dropped** (plan-220), as v42.

No other question is open on the record. One carried precondition, not a new question: before batch R is started, the orchestrator routes SEC-T735-06 and -07 (section 4.3); if the route needs a text change to the release gate, that may come to the user as an ADR (v16).

## 8. Method, limits and validation

- **Carried statuses**: v42's rows and lists, plus the sources in Based on. Plan-226 § Facts is the only source for the merges (!752, !753), the pinned shas, the suite counts (3073 OK, skipped=25, both) and the pipelines. No network call was made; no job log was read.
- **The search for changes**: every id-like token was extracted from the 63 lines added in `8323d603..41e67bea` and set against the text of registers v1 to v42 (word match); the result is section 1.2 (3 distinct tokens, all in earlier registers, none changes status).
- **Section 5 resolution**: each batch row was traced back through § 5 of the earlier registers (by `awk`/`grep` on the § 5 rows only) to the last register that states the scope, ids, owner or trigger in words; later "new" and "left" entries were applied; sizes agree at every step. v39 § 3 was read for SEC-T934-01, -02.
- **Counting**: 0 ids new; 0 status changes; section 5 has 73 ids.
- **Still unverified**:
  - Carried from v42 § 8.
  - The batch membership for K, L, M, N, R and U, rebuilt from the chain of "as vN § 5" rows rather than re-checked id by id.
  - That no register after v17 recorded a route for SEC-T735-06, -07 outside § 5 in words the grep would miss (grep over v18 to v42 found the id only in a v26 list of ids named without status change).
  - Item numbers 46 and 49 are as the earlier registers cite them; v42 says the 37 numbers stand, not re-read here.
- **Not run here**: the suite, the pipelines, the mutations.
- **Validators run before commit**: `python3 docs/tasks/validate-tasks.py`, `timeout 300 python3 -m unittest tests.functional.test_link_integrity`, `python3 -m unittest discover -s tests -p 'test_team_health*'` (exit codes in the T953 report).

## 9. Review mode and references

- Read-only review; no source modified. Reviewed by: Tech Lead.
- Inputs:
  - `tracked-debt-register-v42.md`; registers v1 to v42 (the token search, by grep); § 5 of registers v5 to v41 (the batch resolution) and v39 § 3 (SEC-T934-01, -02); `plan-226-tracked-debt-register-v43.md`; `plan-225-batch-ac-close-decision.md` (User decision, What this decides, Outcome); the T952 row of `completed-tasks.md`;
  - `git diff --shortstat`, `--name-only` and `-U0` of `8323d603..41e67bea`; `git log --first-parent 8323d603^..41e67bea`; `.gitlab-ci.yml` line 25 (read here).
- Decision IDs: ADR-011, ADR-013, ADR-014, ADR-015, ADR-016.
