# Artifact: tracked-debt-register-v44.md

> Immutable once produced; revisions bump `<N>`.

Based on: `docs/artifacts/tracked-debt-register-v43.md` (827 ids; v43 and earlier stay the record for the text of every id that did not change here, and for every id that was `fixed` or `obsolete` there); `docs/plans/plan-228-tracked-debt-register-v44.md` (§ User request, § Facts since v43, § The orchestrator's expected delta, § Task Decomposition) and `docs/tasks/task-T956.md`; `docs/plans/plan-227-batch-v-fifth-round.md` (§ Outcome; T954, T955); `docs/artifacts/security-review-t955-batch-v-fifth-round-v1.md` (§ findings table, rows SEC-T900-02, -04, -06 and SEC-T955-01 to -04; § Orchestrator's addendum). Section 5 is carried from v43 § 5, which is self-contained, with batch V's row changed. Requirements and architecture artifacts: none apply (a debt register). Decision IDs referenced: ADR-011, ADR-013, ADR-014, ADR-015, ADR-016 (carried in section 6.1; no decision in the range).

## Metadata

- **Producer**: tech-lead (read-only on source; the only file written in the repository is this artifact). **Task**: T956 (plan-228). **Date**: 2026-12-09.
- **Tree read**: branch `agent/tech-lead/T956` (develop `c475f038` plus the plan-228 commit `bd6c9a14`). The range for "lines added since v43" is `7f6812bc..c475f038`: 8 files, 703 lines added, 14 removed (read here: `git diff --shortstat`, `--name-only`): `scripts/verify-release-docs.py`, `tests/functional/test_verify_release_docs.py`, `tests/functional/test_ci_hash_pins.py` (3 files, 454 added, 14 removed), `docs/artifacts/security-review-t955-batch-v-fifth-round-v1.md`, `docs/plans/plan-227-batch-v-fifth-round.md`, `docs/tasks/task-T954.md`, `docs/tasks/task-T955.md` and rows of `docs/tasks/completed-tasks.md`. `.gitlab-ci.yml` did not change. The one merge on develop's first-parent line after `7f6812bc` is `c475f038` (squash `a09d0382`, T954, T955) (read here: `git log --first-parent`).
- **Review mode**: read-only. "Unchanged" means no source in the range names the id with a change of status, checked by searching the added lines for every id-like token (section 1.2). "Read here" means a grep, line read or `git` query on this tree. Anything not traced is **(unverified)**.
- **Not opened**: `tests/golden/held-out/`, any `.env*` or credential file, any token file, the user's secret stores and settings files, the CWSO repository, any GitLab job log. No network call was made. No credential, token value or network address is written here.
- **Policy** (unchanged, the user 2026-10-23): "Track LOW items as debt, stop chasing (Recommended)". Status vocabulary, id prefixes and what counts as a debt id: as in v5 and v26.
- **Batch letters**: **V ends** (0 items): SEC-T900-02, -04 and -06 are fixed. No other batch changes size or members. AC stays closed as an effort, maintenance only (v43).

## 1. Summary

v44 holds **831 ids**: the 827 of v43 and **4 new** (SEC-T955-01 to -04, minted by T955 and fixed in the same MR). After v44: **698 fixed**, **47 accepted**, **16 obsolete**, **1 open**, **69 tracked-LOW**.

- **Open above LOW: nothing.** The one open id is K-20 (live checks, the user; no grade). The four new ids are `SECURITY:LOW` and fixed. TD-T808-01 has no reviewer's grade (the orchestrator's id, called LOW). SEC-T660-01 and SEC-T665-01 stay **accepted MEDIUM for v12.0.0 only** (accepted, not open). TD-T697-07 (MEDIUM) stays accepted, not release-shipped, ending 2027-01-29.
- **Batch V ended**: SEC-T900-02, -04 and -06 fixed by T954 (`5caeb3e2`, `db013067`; T955 PASS). V's release condition is met (section 5, section 6.2).
- **Unchanged**: SEC-T881-02 stays tracked-LOW in X on hold ("Keep the lock (Recommended)", 2026-11-21). SEC-T932-03, SEC-T947-01, -02 still wait for the first `v*` tag pipeline (item 52 points 17 and 18).
- **Section 5**: 70 ids (69 tracked-LOW + K-20), v43's rows with V ended. **Next-release checklist**: as v43 (37 numbers; item 52 with 18 points), batch V's condition met. **Dates**: as v43, today 2026-12-09. **User actions**: as v43; no question open.

Arithmetic, from the v43 totals:

| Status | v43 | leaves | enters | v44 |
|---|---:|---|---|---:|
| fixed | 691 | | + 3 from tracked-LOW (SEC-T900-02, -04, -06) + 4 new (SEC-T955-01 to -04) | **698** |
| accepted | 47 | | | **47** |
| obsolete | 16 | | | **16** |
| open | 1 | | | **1** |
| tracked-LOW | 72 | - 3 fixed (SEC-T900-02, -04, -06) | | **69** |
| **all** | **827** | | + 4 new | **831** |

Check: 698 + 47 + 16 + 1 + 69 = 831. Open or tracked: 69 + 1 = 70, the size of section 5.

### 1.1 Ids by v43 status and status now

| v43 status | ids | now fixed | now accepted | now obsolete | now open | now tracked-LOW |
|---|---:|---:|---:|---:|---:|---:|
| open | 1 | 0 | 0 | 0 | 1 | 0 |
| tracked-LOW | 72 | 3 | 0 | 0 | 0 | 69 |
| accepted | 47 | 0 | 47 | 0 | 0 | 0 |
| fixed | 691 | 691 | 0 | 0 | 0 | 0 |
| obsolete | 16 | 0 | 0 | 16 | 0 | 0 |
| **all v43 ids** | **827** | **694** | **47** | **16** | **1** | **69** |
| new in v44 | 4 | 4 | 0 | 0 | 0 | 0 |
| **all v44 ids** | **831** | **698** | **47** | **16** | **1** | **69** |

### 1.2 New ids by source and final status

| Source | Ids | Grade | Final status | Fixed by |
|---|---|---|---|---|
| T955 review (`security-review-t955-batch-v-fifth-round-v1.md`, PASS) | SEC-T955-01, SEC-T955-02, SEC-T955-03, SEC-T955-04 | `SECURITY:LOW` each | fixed (4) | `db013067`, same MR !755 (review § Orchestrator's addendum; plan-227 Outcome) |

**Ids minted in the range: 4.** A search of the 703 lines added in `7f6812bc..c475f038` (`git diff -U0`) for every token of the form `<LETTERS>-T<number>-<suffix>` or `<LETTERS>-<digits>` (which covers `ADR-<digits>`) finds **11 distinct literal tokens**, set against the text of registers v1 to v43 (word match; 43 files):

- **In no register (4)**: SEC-T955-01, SEC-T955-02, SEC-T955-03, SEC-T955-04 (new; section 3).
- **In earlier registers (7)**:
  - SEC-T900-02, SEC-T900-04, SEC-T900-06: tracked-LOW in V since v32; fixed here (section 2.2).
  - SEC-T888-01, SEC-T888-03: fixed since v32 (batch V's first round); named in code comments and the review as the origin of a rule; no change.
  - SEC-T900-01: fixed before merge since v32; named in docstrings; no change.
  - SEC-T918-01: new tracked-LOW in X at v37, fixed by v39 (v40 lists it as fixed in earlier registers; not in v43 § 5); the hash-pin control; named by the review addendum as the control the pin update follows; no change.

**Duplicates: none.** No ADR token occurs in the added lines.

### 1.3 SEC-T881-02: unchanged

No source in the range changes it (the user, 2026-11-21: "Keep the lock (Recommended)"; it waits for item 17 of § 6.2, the next full regeneration). It stays tracked-LOW in X. This agrees with the plan.

### 1.4 My rulings

**SEC-T900-04 and SEC-T900-06 are counted fixed.** The review grades SEC-T900-04 "fixed (intended relaxation)" and SEC-T900-06 "fixed per its remediation, with two declared deviations". The two deviations (a link whose text is only code stays unchecked, as before T954; the parser path is skipped for a file already failing as "cannot check") were accepted by T955 and are not new ids; SEC-T955-04 records the first one as a documentation finding, fixed by the corrected help text. I mint no residue id.

**Carried from v43**: SEC-T950-01, -02 stay under the label AC; the triggers of SEC-T934-01, -02 and the route of SEC-T735-06, -07 (batch R) remain my reading (v43 § 1.4, § 4.3).

## 2. v43 ids re-checked

Every v43 `open`, `tracked-LOW` and `accepted` id (120) is covered: 3 changed. The v43 `fixed` and `obsolete` ids stay as v43 records them.

### 2.1 v43 `open` (1)

**Unchanged (1)**: K-20 (batch U, A-7). No source in the range records a live client check.

### 2.2 v43 `tracked-LOW` (72)

**Fixed (3)**: SEC-T900-02, SEC-T900-04, SEC-T900-06 (batch V). Basis: T955 review findings table rows 16 to 18 (read here) and plan-227 Outcome ("Fixed: SEC-T900-02, -04 and -06").

**Unchanged (69)**, by batch: K 8, L 5, M 12, N 10, P 2, Q 5, R 7, X 6, Y 2, F 2, U 5 (U's sixth id is K-20, open), AB 3, AC 2: 8 + 5 + 12 + 10 + 2 + 5 + 7 + 6 + 2 + 2 + 5 + 3 + 2 = 69. The section 1.2 search agrees.

### 2.3 v43 `accepted` (47)

**Unchanged (47)**, with their v43 qualifiers (as v42 § 2.3). No source in the range names any of them.

## 3. New ids

| Id | Grade | OWASP | Finding (short; the review is the record) | Status | Fix |
|---|---|---|---|---|---|
| SEC-T955-01 | `SECURITY:LOW` | A03 | An HTML comment that holds a `\|` and then a tag-shaped `<` was cut by both cuts of the table rule (same backstop gap as SEC-T900-02, in comments) | fixed | `db013067`: such a comment is no longer cut; test `test_sec_t955_01_a_comment_holding_a_pipe_is_not_cut`; the orchestrator ran the reverting mutation |
| SEC-T955-02 | `SECURITY:LOW` | A04 | The help text said an autolink "still counts"; email autolinks are not fully covered | fixed | `db013067`: help text corrected, wording pinned by a test |
| SEC-T955-03 | `SECURITY:LOW` | A04 / A05 | The parser link check parsed every required file, `scripts/install.sh` included (resource use, false refusal) | fixed | `db013067`: parser link check only for `.md` files; a test keeps each required `.md` under 80% of `MAX_DOCUMENT_CHARS` and below the nesting limit |
| SEC-T955-04 | `SECURITY:LOW` | A04 | A link or image whose text is only a code span is checked by neither path (as before, T899); the help text did not say so | fixed | `db013067`: help text corrected, wording pinned by a test; the behaviour stays an accepted deviation (section 1.4) |

## 4. Decisions since v43

### 4.1 The user's (words verbatim as recorded)

| Date | Words | What the source records | Source |
|---|---|---|---|
| 2026-12-09 | "V go" | Batch V fifth round (plan-227: T954, T955) | plan-228 § Facts |
| 2026-12-09 | "v44 go" | This register (plan-228: T956) | plan-228 § User request |

I did not verify the words beyond those records. **No risk was accepted in the range**, by the user or by an agent; the two deviations of section 1.4 are accepted behaviour of the release gate by the reviewer (T955), not accepted risks under ADR-011.

### 4.2 The orchestrator's rulings, and mine

| Item | Decision | By | Source |
|---|---|---|---|
| SEC-T955-01 to -04 fixed in the same MR | Done by the developer at the review's request | T955 recommendation; the orchestrator's addendum | review § Orchestrator's addendum |
| The sha256 pin of `scripts/verify-release-docs.py` moved to the reviewed file (`7f683b6e`) | Pin update after 26 pin tests failed | the orchestrator | review addendum; plan-227 Outcome |
| SEC-T900-04, -06 counted fixed, no residue id | Register's reading of the review grades | **mine** | section 1.4 |
| Merges, pipelines, suite counts, ledger, runtime proof | As plan-228 § Facts | the orchestrator's record | section 8 |

### 4.3 Differences on the record

- **Against the orchestrator's expected delta: none in ids or counts.** 831 ids, fixed 698, accepted 47, obsolete 16, open 1, tracked-LOW 69; section 5 of 70, batch V ended (0). I derive the same from v43 and the sources (sections 1, 1.2, 2, 3).
- **Batch R's precondition** (v43 § 4.3) stands: the route of SEC-T735-06 and -07 is still not recorded.
- **Ledger.** Plan-228 § Facts: "0 active, 750 completed before T956". Read here: 750 `| T` rows in `docs/tasks/completed-tasks.md` and one in `active-tasks.md` (T956).
- **Pinned shas.** `2813d81b` (!754) and `7f683b6e` (!755) are taken from plan-228 § Facts and not traced here beyond the review addendum's mention of the pin update.
- **Budgets.** Plan-227 Outcome records T954 at about 220k against 100k and T955 at about 108k against 60k; noted, not a debt id.

## 5. Open items by LOW batch

Every row is now self-contained: scope, ids, owner and trigger are resolved from the register that last stated them (listed in Based on), and the **due point** says when the batch must be done. Sizes and members are v43's, unchanged except batch V, which ends (0 items). Where membership was carried as "as vN § 5", the ids below are the last literal list plus the later "new" entries, and the size agrees at every step; they were not re-checked id by id against every register in between **(unverified beyond the chain)**. "Item N" is a number of the next-release checklist (section 6.2).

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
| V | Release gate, fourth round. **Ended** (plan-227) | none (SEC-T900-02, -04, -06 fixed by T954, `5caeb3e2`, `db013067`; T955 PASS) | 0 | devops-engineer | **Release condition met** (item 52): the release gate carries the fix before the next tag's release document is gated |
| X | The CI pin tests, the git fetch environment and the clone's CA file | SEC-T881-02, SEC-T932-03 (release-gate runner only), SEC-T934-01, SEC-T934-02, SEC-T947-01, SEC-T947-02 | 6 | devops-engineer | SEC-T881-02: **on hold** (the user, 2026-11-21, "Keep the lock (Recommended)"; waits for item 17, the next full regeneration). SEC-T932-03, SEC-T947-01, -02: **tag pipeline**: the first `v*` tag pipeline reads the five words (item 52 point 18.1), then the next plan replaces the five lines with one silent fail-closed check (point 18.2), which fixes SEC-T947-01 and SEC-T947-02 (a, b). SEC-T934-01, -02: **on trigger**, no source trigger; read here as the next edit of `scripts/check-git-ca-pin.sh` or the branch-fetch jobs' pin tests (my reading). Not a release condition (v42 § 6.2) |
| Y | Shipped text and records | SEC-T904-01, SEC-T904-03 | 2 | technical-writer (SEC-T904-01); devops-engineer (SEC-T904-03) | **On trigger**: SEC-T904-01 at the next edit of the pin-bump checklist page, and **at the latest before the next image bump**; SEC-T904-03 at the next edit of the `.gitlab-ci.yml` header |
| F | PoC scanner | SEC-011, SEC-T674-06 | 2 | backend-developer; devops-engineer | **On trigger**: the next PoC-scanner change. Not a release condition |
| U | Live checks and user | K-20 (open), SEC-T658-02, TD-T697-03, SEC-T694-10, SEC-T694-12, SEC-T695-06 | 6 | the user or an authorised live session | **User**: user actions A-2, A-7, A-11, A-15 (K-20 keeps the refused-call, launch and refused-read checks). No date; optional per v42 § 7 |
| AB | Opencode permission, third round: the generator's permission maps and their evidence runs | SEC-T856-02, SEC-T867-03, TL-T876-02 | 3 | devops-engineer (generator, tests and docs; the orchestrator assigns) | **On trigger**: the next change to the Opencode permission generator or its docs, or the next `mcp-agent-denials-evidence` run, whichever comes first; **release check** at next-release preparation (item 49) |
| AC | Installer source-scan tests. **Closed as an effort; maintenance only** (plan-225, "Close batch AC") | SEC-T950-01, SEC-T950-02 | 2 | devops-engineer | **On trigger** (ordinary maintenance, no round 4): the next edit of the scan helpers in `tests/functional/test_install_removed_platform_v11.py` or of `scripts/install.sh`'s notice functions, call sites or `.pi`/`.gemini` lines. A full-file pin of `install.sh` is not planned (T950 § 4). Not a release condition |


Total 8 + 5 + 12 + 10 + 2 + 5 + 7 + 0 + 6 + 2 + 2 + 6 + 3 + 2 = **70** = 69 tracked-LOW + 1 open (K-20). Against v43's 73: - 3 (batch V). **No open item carries a grade above LOW** on any scale; K-20 and TD-T808-01 have no reviewer's grade.

**By due point**: release conditions before the next release: **Q** (5) (V's condition met); tag pipeline: X's SEC-T932-03, SEC-T947-01, -02; release checks: P, AB; before the next probe tag: N's QA-T818-04; before the next image bump: Y's SEC-T904-01; on hold: X's SEC-T881-02; user: U; the rest on trigger.

**Rows changed against v43: V** (3 to 0, ended). No other row changes.

## 6. Accepted risks, next release and dates

### 6.1 Accepted risks

As v43 § 6.1, unchanged: **SEC-T660-01 and SEC-T665-01 are accepted by the user for v12.0.0 only** ("Accept for v12.0.0 (Recommended)", 2026-11-19), after T871 (ADR-016); review **2027-01-28** (ADR-015); each returns at the next release that ships it, to be fixed or accepted again (item 43). TD-T697-07 stays accepted, not release-shipped, ending **2027-01-29**. **SEC-T922-03** stays accepted LOW residue with v37's reopen condition; no source in the range meets it. No risk was accepted in the range.

### 6.2 Next release checklist (the release after v12.0.0)

v43 § 6.2 stands with its numbers and text (37 numbers; item 8 open; item 17 as amended in v29 and v31; item 52 with 18 points, point 17 as extended in v39, point 18 from plan-222; item 53 with six points). Changes:

- **Item 52, batch V's condition: met.** Batch V was due "at the latest before the next tag's release document is gated" (v33 onward). `scripts/verify-release-docs.py` now carries the fixes of SEC-T900-02, -04, -06 and SEC-T955-01 to -04 (`a09d0382` on develop); the orchestrator ran the v12.0.0 gate at `db013067` (exit 0, plan-227 Outcome; not re-run here). No point is added or removed.
- **Behaviour change in the range: the release gate only** (project tooling, not shipped to installed projects; read here: the range changes no `implementation/` file). The table rule now refuses a `|` and a tag outside the parser's own code spans and comments, and counts only a `<` that can start raw HTML or an autolink (an intended relaxation, SEC-T900-04); link targets are also taken from the parser tokens for `.md` files. The developer's sweeps found no release document and no required file newly failing (plan-227 Outcome; not re-run here). No migration note is needed.
- **Item 52, points 17 and 18**: unchanged; no tag pipeline ran in the range. **Item 8** stays open.

Count: **37 numbers**, none new; item 52 has **18 points**, item 53 six.

### 6.3 Dates

As v43 § 6.3; today is 2026-12-09.

- **Passed**: as v43.
- **Future**: **2027-01-28** GitLab token renewal and the SEC-T660-01 / SEC-T665-01 review; **2027-01-29** end of TD-T697-07; **2027-03-20** `test_ci_hash_pins.py` fails on the image review date (`ci_images_reviewed_on: 2026-11-19`; `.gitlab-ci.yml` did not change in the range; the range changed only `SCRIPT_SHA256` in that test), 2027-03-19 the last passing day; **2027-11-30** the `WIKI_TOKEN` expires (renew before then with the same role, Planner, as `docs/wiki/README.md` documents).

## 7. User actions

v43 § 7 stands, with these changes:

- **Done**: the user's "V go" (plan-227) and "v44 go" for this register (section 4.1).
- **SEC-T881-02 on hold** (the user, 2026-11-21: "Keep the lock (Recommended)").
- **Optional: the scratch-project test job** (A-21), **K-20 / A-7** (the one-time live client checks, open), **the CI/CD variable check** (SEC-T751-05; item 52 point 7), the runner patching rule (item 44) and removing `/tmp/evidence-run`: as v43.

**Questions the user may rule on:** none open on the record. v43's three are answered or decided (Close batch AC, SEC-T932-03's route, SEC-T702-09's record). The carried precondition stands: before batch R is started, the orchestrator routes SEC-T735-06 and -07 (v43 § 4.3); if the route needs a text change to the release gate, that may come to the user as an ADR (v16).

## 8. Method, limits and validation

- **Carried statuses**: v43's rows and lists, plus the sources in Based on. Plan-228 § Facts is the only source for the merges (!754, !755), the pinned shas, the suite count (3090 OK, skipped=25) and the pipelines. No network call was made; no job log was read.
- **The search for changes**: every id-like token was extracted from the 703 lines added in `7f6812bc..c475f038` and set against the text of registers v1 to v43 (word match); the result is section 1.2 (11 distinct tokens: 4 new, 7 in earlier registers, of which 3 change status).
- **Section 5**: carried from v43 § 5 (self-contained); only batch V's row and the totals changed.
- **Counting**: 4 ids new (all fixed); 3 status changes (tracked-LOW to fixed); section 5 has 70 ids.
- **Still unverified**:
  - Carried from v43 § 8.
  - The fix content of SEC-T900-02, -04, -06 and SEC-T955-01 to -04 is taken from the T955 review and its addendum; the code was not re-reviewed or re-run here.
- **Not run here**: the suite, the pipelines, the mutations, the release gate.
- **Validators run before commit**: `python3 docs/tasks/validate-tasks.py`, `timeout 300 python3 -m unittest tests.functional.test_link_integrity`, `python3 -m unittest discover -s tests -p 'test_team_health*'` (exit codes in the T956 report).

## 9. Review mode and references

- Read-only review; no source modified. Reviewed by: Tech Lead.
- Inputs:
  - `tracked-debt-register-v43.md` (§ 5 carried); registers v1 to v43 (the token search, by grep); `plan-228-tracked-debt-register-v44.md`; `plan-227-batch-v-fifth-round.md` (Outcome); `security-review-t955-batch-v-fifth-round-v1.md` (findings table, addendum);
  - `git diff --shortstat`, `--name-only` and `-U0` of `7f6812bc..c475f038`; `git log --first-parent 7f6812bc..c475f038`.
- Decision IDs: ADR-011, ADR-013, ADR-014, ADR-015, ADR-016.
