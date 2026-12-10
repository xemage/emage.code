# Artifact: tracked-debt-register-v46.md

> Immutable once produced; revisions bump `<N>`.

Based on: `docs/artifacts/tracked-debt-register-v45.md` (832 ids; v45 and earlier stay the record for the text of every id that did not change here, and for every id that was `fixed` or `obsolete` there); `docs/plans/plan-233-tracked-debt-register-v46.md` (§ User request, § Facts since v45, § The orchestrator's expected delta, § Task Decomposition) and `docs/tasks/task-T975.md`; `docs/plans/plan-232-next-release.md` (§ Version, § Not in scope, Addenda 1 to 13, § Outcome); `docs/checkpoints/checkpoint-045-release-v13.0.0.md` (§ Phase summary, § Key decisions, § Open / carried over); `docs/releases/v13.0.0.md` (K-7, K-18, K-32, K-36, K-44 to K-48, MI-1, the verdict's Conditions lines); the plan-232 artifacts `release-next-audit-v2.md` (§ 5, § 6, § 10), `mcp-pin-audit-next-v2.md`, `security-confirmation-t964-sec-t660-t665-v1.md`, `security-confirmation-t974-sec-t660-t665-v1.md`, `security-review-t973-t963-findings-v1.md`, `qa-gate-release-v13-v1.md`, `tech-lead-release-v13-v1.md`, `security-review-t971-release-v13-v1.md`, `independent-check-t972-v1.md`; and, for SEC-T932-03's closing rule, `security-review-t947-sec-t932-03-observe-v1.md` (§ 5) and `tracked-debt-register-v42.md` (§ 6.2, item 52 point 18.1). Section 5 is carried from v45 § 5, which is self-contained, with batches N, X and Y changed and batch AD new. Requirements and architecture artifacts: none apply (a debt register). Decision IDs referenced: ADR-011, ADR-015, ADR-016, ADR-017 (none accepted or superseded in the range).

## Metadata

- **Producer**: tech-lead (read-only on source; the only file written in the repository is this artifact). **Task**: T975 (plan-233). **Date**: 2026-12-10.
- **Tree read**: branch `agent/tech-lead/T975` (develop `fe9b8d7a` plus the plan-233 commit `8e7b36ce`). The range for "lines added since v45" is `3fbe4c0b..fe9b8d7a`: 29 files, 2845 lines added, 9 removed (read here: `git diff --shortstat`, `--name-only`). The files: the nine plan-232 artifacts above, checkpoint-045, plan-232, `docs/releases/v13.0.0.md`, `docs/tasks/task-T962.md` to `task-T964.md`, `task-T966.md`, `task-T967.md`, `task-T969.md` to `task-T974.md`, rows of `docs/tasks/completed-tasks.md`, `README.md`, `implementation/README.md`, `docs/wiki/README.md`, `docs/wiki/home.md`, `docs/wiki/implementation-guide.md`. No code, CI, installer, knowledge or test file changed; `.gitlab-ci.yml` did not change. The three merges on develop's first-parent line after `3fbe4c0b` are `1cfdf154` (MR !760, wave 1), `c7b48286` (MR !761, `release/v13.0.0`, no squash) and `fe9b8d7a` (MR !763, closeout) (read here: `git log --first-parent`). MR !762 (`main`, `6de28ab2`) is from plan-232 Outcome, not traced here.
- **Review mode**: read-only. "Unchanged" means no source in the range names the id with a change of status, checked by searching the added lines for every id-like token (section 1.2). "Read here" means a grep, line read or `git` query on this tree. Anything not traced is **(unverified)**.
- **Not opened**: `tests/golden/held-out/`, any `.env*` or credential file, any token file, the user's secret stores and settings files, the CWSO repository, any GitLab job log. No network call was made. No credential, token value or network address is written here.
- **Policy** (unchanged, the user 2026-10-23): "Track LOW items as debt, stop chasing (Recommended)". Status vocabulary, id prefixes and what counts as a debt id: as in v5 and v26. Migration item labels (`MI-*`), release-document item labels (`K-*` other than K-20, `A-0*`, `B-*`, `F-*`, `X-*`) and advisory or weakness ids (CVE, GHSA, CWE) are not debt ids.
- **Batch letters**: **AD is new** (3: SEC-T973-01 to -03, CI image and MCP pin bumps after v13.0.0). **N grows** from 10 to 11 (TL-T970-03). **X shrinks** from 6 to 5 (SEC-T932-03 fixed). **Y grows** from 2 to 3 (TL-T962-01). No other batch changes size or members. V stays ended (0); AC stays closed as an effort, maintenance only (v43).

## 1. Summary

v46 holds **842 ids**: the 832 of v45 and **10 new** (minted by T962, T969, T970, T971 and T973 in plan-232). After v46: **710 fixed**, **47 accepted**, **16 obsolete**, **1 open**, **68 tracked-LOW**.

- **Open above LOW: nothing.** The one open id is K-20 (live checks, the user; no grade). The new security ids are `SECURITY:LOW`; the new TL and QA ids are LOW or a met condition. TD-T808-01 has no reviewer's grade (the orchestrator's id, called LOW). SEC-T660-01 and SEC-T665-01 are now **accepted MEDIUM for v13.0.0 only** (accepted, not open); each returns at the next release that ships it. TD-T697-07 (MEDIUM) stays accepted, not release-shipped, ending 2027-01-29.
- **v13.0.0 is published** (plan-232 Outcome; checkpoint-045): annotated tag `v13.0.0` (tag object `eb5f6586`) on `bcea3927` (read here: `git cat-file -t v13.0.0` gives `tag`, `v13.0.0^{commit}` is `bcea3927`); tag pipeline 3178841258, all three jobs green on runner #59129270.
- **Fixed from tracked-LOW (1)**: SEC-T932-03, closed by observation on the release-gate runner (the probe pipeline 3178398736 and the tag pipeline 3178841258 read all five words as required; section 1.4).
- **New and fixed in the range (5)**: TL-T970-01, TL-T970-02, QA-T969-01 (the v13.0.0 document, `c1579384`); TL-T962-02 (settled by the orchestrator, carried out on both pipelines); SEC-T971-01 (fixed by this register's rows for SEC-T973-01 to -03; section 1.4).
- **New, tracked-LOW (5)**: SEC-T973-01, -02, -03 (batch AD, new), TL-T962-01 (Y), TL-T970-03 (N).
- **Batch Q**: all five ids were carried out for v13.0.0 and stay tracked-LOW: each recurs at every release (section 1.4).
- **Root refresh**: no drift (read here: `tests/_baselines/root-install-drift.json` holds `"drift": []`).
- **Section 5**: 69 ids (68 tracked-LOW + K-20). **Next-release checklist**: now for the release after v13.0.0; 38 numbers carried, item 53 closed (met at v13.0.0), item 52 reduced to point 18.2 and item 54 to points 1 and 2; 37 live numbers. **Dates**: today 2026-12-10; new 2027-03-19 deadline for SEC-T973-02, -03. **User actions**: as v45 with plan-232's done; no question open.

Arithmetic, from the v45 totals:

| Status | v45 | leaves | enters | v46 |
|---|---:|---|---|---:|
| fixed | 704 | | + 1 from tracked-LOW (SEC-T932-03); + 5 new (TL-T962-02, TL-T970-01, TL-T970-02, QA-T969-01, SEC-T971-01) | **710** |
| accepted | 47 | | (SEC-T660-01, SEC-T665-01: qualifier now "for v13.0.0 only") | **47** |
| obsolete | 16 | | | **16** |
| open | 1 | | | **1** |
| tracked-LOW | 64 | - 1 fixed (SEC-T932-03) | + 5 new (SEC-T973-01, -02, -03, TL-T962-01, TL-T970-03) | **68** |
| **all** | **832** | | + 10 new | **842** |

Check: 710 + 47 + 16 + 1 + 68 = 842. Open or tracked: 68 + 1 = 69, the size of section 5.

### 1.1 Ids by v45 status and status now

| v45 status | ids | now fixed | now accepted | now obsolete | now open | now tracked-LOW |
|---|---:|---:|---:|---:|---:|---:|
| open | 1 | 0 | 0 | 0 | 1 | 0 |
| tracked-LOW | 64 | 1 | 0 | 0 | 0 | 63 |
| accepted | 47 | 0 | 47 | 0 | 0 | 0 |
| fixed | 704 | 704 | 0 | 0 | 0 | 0 |
| obsolete | 16 | 0 | 0 | 16 | 0 | 0 |
| **all v45 ids** | **832** | **705** | **47** | **16** | **1** | **63** |
| new in v46 | 10 | 5 | 0 | 0 | 0 | 5 |
| **all v46 ids** | **842** | **710** | **47** | **16** | **1** | **68** |

### 1.2 New ids by source and final status

| Source | Ids | Grade | Final status | Fixed by |
|---|---|---|---|---|
| T962 audit (`release-next-audit-v2.md` § 10) | TL-T962-01 | LOW | tracked-LOW (1), batch Y | — (the release-document part met by MI-1 and K-47; the `PREREQUISITES.md` part remains) |
| T962 audit (same) | TL-T962-02 | info | fixed (1) | the orchestrator's ruling (plan-232 Addendum 4) and both readings (Addendum 11; Outcome; checkpoint-045) |
| T973 review (`security-review-t973-t963-findings-v1.md`, CONDITIONAL_PASS) | SEC-T973-01, SEC-T973-02, SEC-T973-03 | `SECURITY:LOW` | tracked-LOW (3), batch AD | — |
| T969 QA gate (`qa-gate-release-v13-v1.md`, CONDITIONAL_PASS) | QA-T969-01 | Low | fixed (1) | `c1579384` (X-08, X-09, MI-7, K-7, Rollback Plan); independent check PASS (`1bf7db58`) |
| T970 review (`tech-lead-release-v13-v1.md`, CONDITIONAL_PASS) | TL-T970-01 | Major (condition C-1) | fixed (1) | `c1579384` (K-36, K-32, the T969 sentence) |
| T970 review (same) | TL-T970-02 | LOW | fixed (1) | `c1579384` (A-04 no longer lists "more than 40 link hops") |
| T970 review (same) | TL-T970-03 | LOW | tracked-LOW (1), batch N | — |
| T971 review (`security-review-t971-release-v13-v1.md`, CONDITIONAL_PASS) | SEC-T971-01 | `SECURITY:LOW` | fixed (1) | this register (section 3 rows of SEC-T973-01 to -03; section 1.4) |

**Ids minted in the range: 10.** A search of the 2845 lines added in `3fbe4c0b..fe9b8d7a` (`git diff -U0`, `tests/golden/held-out/` excluded) for every token of the form `<LETTERS>-T<number>-<suffix>` or `<LETTERS>-<digits>` (two to five capitals; covers `ADR-<digits>`) finds **83 distinct literal tokens**, set against the text of registers v1 to v45 (word match; 45 files):

- **In no register (16)**: the 10 new ids above; four placeholders of the briefs' finding templates (`QA-T969-NN`, `SEC-T971-NN`, `SEC-T973-NN`, `TL-T970-NN`); `CWE-862` (a weakness class in T973); `MI-6` (a migration item label of the v13.0.0 document). Not debt ids except the 10.
- **In earlier registers, not debt ids (16)**: ADR-011, ADR-015, ADR-016, ADR-017; DEC-T681-1 (a decision id); `MI-1` to `MI-5`, `MI-7` to `MI-9` (labels; earlier registers used the same strings for other documents); `UTF-8`; `CVE-2026` and `GHSA-5648` (fragments of advisory ids cut by the pattern).
- **In earlier registers, debt ids (51)**:
  - SEC-T932-03: tracked-LOW in X; **fixed** here (section 1.4).
  - SEC-T660-01, SEC-T665-01: accepted MEDIUM; the qualifier changes from "v12.0.0 only" to "v13.0.0 only" (section 6.1); still accepted.
  - TD-T723-01, SEC-T735-08, SEC-T735-09, TL-T780-09, TL-T821-01: batch Q, carried out for v13.0.0, stay tracked-LOW (section 1.4).
  - SEC-T947-01, SEC-T947-02: tracked-LOW in X; wait for point 18.2; no change.
  - SEC-T881-02 (X, on hold), QA-T818-04 (N), SEC-T702-08, SEC-T925-01 (P), SEC-T856-02, SEC-T867-03, TL-T876-02 (AB), SEC-T959-01 (R), SEC-T714-02, SEV-T690-02, SEV-T690-04 (K), SEC-T658-02 (U): tracked-LOW, named in the v13.0.0 document or the gate reviews; no change.
  - TD-T697-07: accepted; named in the dates; no change.
  - SEC-T678-03, SEC-T702-09, SEC-T722-01, -03, -04, -05, SEC-T724-01, SEC-T725-01, -02, -03, SEC-T735-06, SEC-T741-17, SEC-T762-05, SEC-T768-03, SEC-T780-04, SEC-T784-01, SEC-T786-01, SEC-T806-01, -02, SEC-T835-03, SEC-T925-02, SEC-T938-01, TD-T724-01, TL-T753-05, TL-T780-03, TL-T819-04, TL-T869-01 (27), and TL-T753-06 (obsolete since v40, T938) (1): fixed or obsolete in earlier registers; named as the fixes the v13.0.0 document ships, or as history; no change. SEC-T741-17's reopen condition (a `v*` tag job off runner #59129270) is not met: all three tag jobs ran on #59129270 (plan-232 Outcome). SEC-T784-01 is not reopened: T973 puts the stale `PREREQUISITES.md` Node floors into SEC-T973-02's remediation ("with SEC-T784-01"), not into a new SEC-T784-01 finding.
  - 1 + 2 + 5 + 2 + 12 + 1 + 28 = 51.

Check: 16 + 16 + 51 = 83. **Duplicates: none.** SEC-T973-02 and SEC-T784-01 share the `PREREQUISITES.md` floor line but are different findings (the Node advisory of 2026-12 against the one of 2026-11); SEC-T973-02 carries the current fix.

### 1.3 SEC-T881-02: unchanged

No source in the range changes it (the user, 2026-11-21: "Keep the lock (Recommended)"; it waits for item 17 of § 6.2, the next full regeneration; T962 § 5 routes item 17 as on hold). It stays tracked-LOW in X.

### 1.4 My rulings

**SEC-T932-03 is fixed, not waiting for point 18.2.** Its closing rule was set before the observation: T947 § 5, "Release-gate runner: stays tracked-LOW ... the first `v*` tag pipeline prints the five words automatically. Close the residue there if all five read as above", and v42 § 6.2 item 52 point 18.1, "If all five read `ca-file-var=yes ca-file-nonempty=yes clone-ca-config=yes clone-ca-is-ca-file=yes git-ssl-cainfo-var=no`, SEC-T932-03 is closed for the release-gate runner too" (both read here). The probe pipeline 3178398736 (plan-232 Addendum 11) and the tag pipeline 3178841258 (Outcome; checkpoint-045) read exactly those five words in all four gate jobs on runner #59129270. Point 18.2 is a different thing: it replaces the five observation lines with one silent fail-closed check, which fixes SEC-T947-01 and SEC-T947-02 (v42 § 5; T947 § 6). So SEC-T932-03 is fixed by observation; the docker and dind part was closed in v42. Limits: the words were read by the orchestrator from the job logs (Addendum 11: "only these lines", the output lines, not the echoed commands); no security review graded the tag pipeline's reading, and SEC-T947-02 (a to d) still limits what the observation proves; that residue keeps its own id. The runner's executor is not shell on this record (a shell executor would have printed `clone-ca-config=no`, SEC-T947-02 d).

**Batch Q: all five stay tracked-LOW, recurring.** Sources: `release-next-audit-v2.md` § 6 ("All five stay tracked after the release: each recurs at every release") and `docs/releases/v13.0.0.md` K-18 ("Batch Q ... stays tracked: each recurs at every release"). For v13.0.0 each was carried out: TD-T723-01 (installer lines re-read on `release/v13.0.0`; T970 "met"); SEC-T735-08 (the question recorded verbatim and committed before it was asked, `517af016`, Addendum 8; T971 confirms); SEC-T735-09 (no template pointer sentence; T970, T972's independent check); TL-T780-09 (MI-1 to MI-9 reviewed by hand, T970); TL-T821-01 (the swap and hibernation clause attributed to T974, T964, T871 in the Conditions lines; T970, T971). None is fixed as an id, because the duty returns at the next release document; that is the same reading as v17 to v45.

**SEC-T971-01 is fixed by this register.** Its remediation is "the next tracked-debt register records SEC-T973-01 to -03 with their deadlines against v13.0.0 ... It should note that T973's 'after v12.1.0' means the release now named v13.0.0 (plan-232 Addendum 7)"; owner tech-lead; deadline "the next register after v13.0.0" (T971 § 8 and Conditions). Section 3 and batch AD record exactly that. Nothing else of the finding remains (no control is affected; the T973 artifact is immutable and is not edited).

**TL-T962-02 is fixed.** The source grades it "info" and asks the orchestrator to settle item 52's split between probe and real tag before T968 (`release-next-audit-v2.md` § 10). The orchestrator ruled "read on both the probe and the real tag pipeline, and both are recorded" (Addendum 4), and both readings are recorded (Addendum 11; Outcome; checkpoint-045). An info item that asked for a decision and got it, carried out, counts as fixed; precedent v1 counted info items as ids with a status.

**TL-T962-01 stays tracked-LOW, in Y.** Its route T967 was met: MI-1 and K-47 of `docs/releases/v13.0.0.md` carry the refusal (read here: 6 occurrences of `BRAVE_MCP_ENABLED_TOOLS` in the document, 0 in `implementation/PREREQUISITES.md`). The source names the rest: "Whether `PREREQUISITES.md` should also carry it is a later text change, not a release condition", and K-47 lists it as "LOW, tracked". Shipped text, so batch Y (owner technical-writer), on trigger: the next edit of `implementation/PREREQUISITES.md`, at the latest with SEC-T973-02's Node floor change, which edits that file.

**SEC-T973-01 to -03 go to a new batch AD, not Y.** Y holds shipped text and records (SEC-T904-01, SEC-T904-03); these three are a supply-chain pin bump (`@zereight/mcp-gitlab` to 2.3.7 or later with the named-tool review of the seven GitLab roles) and two CI image digest bumps (Node 24.24.0 or later; OpenSSL 3.5.10), with a date deadline that no Y item has. One owner, devops-engineer, and one plan shape (T973 § Conditions), so one batch. The link to Y stays explicit: SEC-T904-01 is due "at the latest before the next image bump", which AD's SEC-T973-02, -03 is. Due point: the first plan after v13.0.0 (T973's "the next sprint after v12.1.0", re-based by plan-232 Addendum 7 and T971 § 8); for -02 and -03 no later than **2027-03-19**, the last day `test_ci_hash_pins.py` passes on the image review date.

**TL-T970-03 goes to N.** `scripts/dry-run-publish-release.py` is release tooling (N's scope); `scripts/sync-wiki.py` is maintainer tooling with the same owner and the same "next change of the script" trigger (T970 § Findings: "split at the next change of either script"). No other batch holds maintainer scripts; a one-id batch is not worth a letter.

**Carried from v45**: SEC-T959-01 in R (on trigger; its interim comparison was met at v13.0.0, Addendum 13, and binds the next release again, item 54 point 2); SEC-T950-01, -02 under the label AC; the triggers of SEC-T934-01, -02 remain my reading (v43 § 1.4).

## 2. v45 ids re-checked

Every v45 `open`, `tracked-LOW` and `accepted` id (112) is covered: 1 changed status, 2 changed qualifier. The v45 `fixed` and `obsolete` ids stay as v45 records them.

### 2.1 v45 `open` (1)

**Unchanged (1)**: K-20 (batch U, A-7). No source in the range records a live client check (v13.0.0 K-20 carries it as open).

### 2.2 v45 `tracked-LOW` (64)

**Fixed (1)**:

| Id | Finding (short; the reviews are the record) | Fixed by | Basis |
|---|---|---|---|
| SEC-T932-03 | Release-gate runner only: the CA file the helper's clone trusts was not observed | Observation: all five words as required on pipelines 3178398736 (probe) and 3178841258 (tag), runner #59129270 | T947 § 5 closing rule; v42 § 6.2 item 52 point 18.1; plan-232 Addendum 11 and Outcome; checkpoint-045; section 1.4 |

**Unchanged (63)**, by batch: K 8, L 5, M 12, N 10, P 2, Q 5, R 2, X 5, Y 2, F 2, U 5 (U's sixth id is K-20, open), AB 3, AC 2: 8 + 5 + 12 + 10 + 2 + 5 + 2 + 5 + 2 + 2 + 5 + 3 + 2 = 63. The section 1.2 search agrees. Batch P: Brave #377 open and PR #382 unmerged (T963, read 2026-12-09; K-48). Batch N's QA-T818-04: the workaround held for v13.0.0 (the probe tag deleted on origin by the user and locally by the orchestrator; read here: no `v13.0.0-gate.1` locally), but the id is not fixed. Batch AB: T962 § 6 finds its trigger not met.

### 2.3 v45 `accepted` (47)

**Unchanged in status (47)**, with their v45 qualifiers (as v42 § 2.3), except two qualifiers:

| Id | v45 qualifier | v46 qualifier | Source |
|---|---|---|---|
| SEC-T660-01 | accepted MEDIUM for v12.0.0 only | accepted MEDIUM **for v13.0.0 only**; review 2027-01-28 | "Accept for v13.0.0 (Recommended)", 2026-12-10 (Addendum 9, on the question recorded in Addendum 8, `517af016`); T974 dated statement; recorded comparison PASS (Addendum 13) |
| SEC-T665-01 | as SEC-T660-01 | as SEC-T660-01 | same |

The v12.1.0 acceptances (Addendum 3) are history: v12.1.0 was never tagged and they are not cited for v13.0.0 (Addendum 7).

## 3. New ids

| Id | Grade | OWASP | Finding (short; the review is the record) | Status | Batch, due point |
|---|---|---|---|---|---|
| SEC-T973-01 | `SECURITY:LOW` | A01 (T973) | `@zereight/mcp-gitlab@2.2.5` is in the range of GHSA-5xhm-p3jx-2fmc (moderate; CVSS 5.4, T973's correction of T963), in the opt-in `gitlab_api_request` tool that is not registered in the shipped entry and that no agent holds | tracked-LOW | **AD**; owner devops-engineer; pin bump to `>= 2.3.7` with the named-tool review of the seven GitLab roles and the `PREREQUISITES.md` citation; due **the first plan after v13.0.0** (T973's "the next sprint after v12.1.0", re-based: plan-232 Addendum 7 renamed that release v13.0.0; T971 § 8) |
| SEC-T973-02 | `SECURITY:LOW` | A06 (T973) | Node 24.22.3 in the CI default image and in `unit-tests`; Node 24.24.0 fixes four CVEs that Node rates high, none with its precondition in any CI job; the `PREREQUISITES.md` Node floors are below the December releases | tracked-LOW | **AD**; owner devops-engineer; `node:24-alpine` digest to Node `>= 24.24.0`, `unit-tests` `nodejs` to 24.24.x, `PREREQUISITES.md` floors raised; due the first plan after v13.0.0 (re-based as above), **no later than 2027-03-19** |
| SEC-T973-03 | `SECURITY:LOW` | A06 (T973) | OpenSSL 3.5.9 (`libssl3`/`libcrypto3` 3.5.9-r0) in both pinned images (13 vendor-Low CVEs); `main-develop-drift-gate` installs `openssl~=3.5` (T973's correction of T963) | tracked-LOW | **AD**; owner devops-engineer; the same digest bumps (OpenSSL 3.5.10); due as SEC-T973-02, **no later than 2027-03-19** |
| SEC-T971-01 | `SECURITY:LOW` | A09 (T971) | T973's deadlines name v12.1.0; the release document re-based them to v13.0.0 without saying so | **fixed** (this register) | — (section 1.4) |
| TL-T962-01 | LOW | — | The `BRAVE_MCP_ENABLED_TOOLS` refusal (MI-1) is in no shipped target file; the release document carries it (MI-1, K-47), `implementation/PREREQUISITES.md` does not | tracked-LOW | **Y**; owner technical-writer; on trigger: the next edit of `implementation/PREREQUISITES.md`, at the latest with SEC-T973-02's floor change. Not a release condition (T962 § 10) |
| TL-T962-02 | info | — | Item 52's split between the probe and the real tag pipeline, and where point 18.1 is read, were the orchestrator's to settle before T968 | **fixed** | — (Addendum 4 ruling; both readings recorded) |
| TL-T970-01 | Major (condition C-1) | — | K-36, K-32 and the Migration Guide's T969 sentence reported the probe and T969 as not yet run | **fixed** | — (`c1579384`; independent check PASS) |
| TL-T970-02 | LOW | — | A-04 listed "more than 40 link hops" as a new refusal; v12.0.0 already had it | **fixed** | — (`c1579384`) |
| TL-T970-03 | LOW | — | Two pre-existing coding-standard breaches grew: `run_dry_run` (`scripts/dry-run-publish-release.py`) 58 to 74 lines; `upsert_page` (`scripts/sync-wiki.py`) 6 parameters, body grew. Maintainer tooling only | tracked-LOW | **N**; owner devops-engineer; on trigger: split at the next change of either script |
| QA-T969-01 | Low | — | "Shipped text" that an `--update` does not deliver: the `docs/wiki/` templates reach only a new install; `implementation/SECURITY.md` and `prepare-release` are not in a target | **fixed** | — (`c1579384`: X-08, X-09, MI-7, K-7, Rollback Plan) |

## 4. Decisions since v45

### 4.1 The user's (words verbatim as recorded)

| Date | Words | What the source records | Source |
|---|---|---|---|
| 2026-12-09 | "release preparation go" | Request that opened plan-232 | plan-232 § User decision; checkpoint-045 |
| 2026-12-09 | "Approve (Recommended)" | plan-232 approved | Addendum 1 |
| 2026-12-09 | "v12.1.0, MINOR (Recommended)" | First version (later changed) | Addendum 1 |
| 2026-12-09 | "Yes, probe first (Recommended)" | Probe tag T968; T965 not created, QA-T818-04 stays open | Addendum 1 |
| 2026-12-09 | "Accept for v12.1.0 (Recommended)", once for SEC-T660-01 and once for SEC-T665-01 | Acceptances for v12.1.0 (history; v12.1.0 never tagged; not cited for v13.0.0) | Addendum 3 |
| 2026-12-10 | "v13.0.0, MAJOR (Recommended)" | Version changed to v13.0.0 | Addendum 7 |
| 2026-12-10 | "Accept for v13.0.0 (Recommended)", once for SEC-T660-01 and once for SEC-T665-01 | Acceptances for v13.0.0 only, on the question recorded in Addendum 8 (`517af016`) | Addendum 9 |
| 2026-12-10 | "Yes, push the probe tag (Recommended)" | Probe tag `v13.0.0-gate.1` pushed | Addendum 11 |
| 2026-12-10 | "Yes, merge to develop (Recommended)" | MR !761 | Outcome |
| 2026-12-10 | "Yes, merge to main (Recommended)" | MR !762 | Outcome |
| 2026-12-10 | "Yes, push the tag (Recommended)" | Tag `v13.0.0` | Outcome |
| 2026-12-10 | "v46 go" | This register (plan-233: T975) | plan-233 § User request; `task-T975.md` |

I did not verify the words beyond those records. **Risks accepted in the range**: only SEC-T660-01 and SEC-T665-01, by the user, for v13.0.0 (and, as history, for v12.1.0). The user also deleted the probe tag `v13.0.0-gate.1` on origin (Outcome); that is an action, not a decision.

### 4.2 The orchestrator's rulings, and mine

| Item | Decision | By | Source |
|---|---|---|---|
| Read the five words on both the probe and the tag pipeline (TL-T962-02) | Both read and recorded | the orchestrator | Addendum 4, Addendum 11, Outcome |
| SEC-T973-01 to -03 tracked LOW for the next register; release proceeds | Reviewer's condition, adopted | the orchestrator | Addendum 5 |
| T974 as the dated statement for v13.0.0; Addenda 2 and 3 not cited | ADR-011, ADR-017 R2 | the orchestrator | Addendum 7 |
| Recorded comparison (ADR-017 R1; item 54 points 1 and 2): 15 checks per finding, PASS | Acceptances hold | the orchestrator | Addendum 13 |
| Point 18.2 is a plan after the release | Not in plan-232's scope | the orchestrator | plan-232 § Not in scope; Addendum 11 |
| SEC-T932-03 fixed; batch Q recurring; SEC-T971-01 and TL-T962-02 fixed; batch AD; TL-T962-01 in Y; TL-T970-03 in N | Register's readings | **mine** | section 1.4 |
| Merges, pinned shas, suite counts, pipelines, ledger | As plan-233 § Facts and plan-232 | the orchestrator's record | section 8 |

### 4.3 Differences on the record

Against the orchestrator's expected delta (plan-233):

- **SEC-T971-01: fixed, not tracked-LOW.** Its remediation is this register's rows for SEC-T973-01 to -03 re-based to v13.0.0 (section 1.4). Effect: new tracked-LOW 5, not 6; new fixed 5, not 3.
- **TL-T962-02: fixed.** The plan left its status to "the status its source gives"; the source gives the grade "info", not a status. I rule it fixed, because the decision it asked for was made and carried out (section 1.4).
- **SEC-T932-03: fixed.** The plan left it open (fixed or waiting for point 18.2). The closing rule recorded in T947 § 5 and v42 item 52 point 18.1 is met; point 18.2 fixes SEC-T947-01, -02, not SEC-T932-03 (section 1.4).
- **Batch Q: no difference.** The plan asked for a ruling; all five recur (section 1.4).
- **Placement**: SEC-T973-01 to -03 in a new batch **AD**, not with SEC-T904-01 in Y (the plan offered both); TL-T962-01 in Y; TL-T970-03 in N; SEC-T973-xx due points as suggested (the first plan after v13.0.0; -02, -03 by 2027-03-19).
- **Totals that follow**: 842 ids; fixed 710, accepted 47, obsolete 16, open 1, tracked-LOW 68; section 5 of 69. The plan stated no totals.
- **Open above LOW**: none, as the plan expected.
- **Checkpoint-045's list** names TL-T970-02 and QA-T969-01 among "New tracked LOW" and then says they are fixed in the document; it does not name TL-T970-01. I follow the reviews and `c1579384`: all three are new and fixed.
- **Ledger.** plan-233 § Facts: "0 active, 767 completed before T975". Read here: 767 `| T` rows in `docs/tasks/completed-tasks.md` and one in `active-tasks.md` (T975).
- **Pinned shas and pipelines** (`41b43189`, 3178385178, 3178444916, the MR pipelines) are taken from plan-232 and not traced here.
- **Brief wording**: `task-T975.md` § 3 sets the commit trailer to "Claude Sonnet 5.5"; this register was written by a different model, so the commit carries the trailer that names it (reported to the orchestrator).
- **Budgets.** checkpoint-045 records most plan-232 tasks over their budgets, up to about 2 times (T971 about 207k against 100k); noted, not a debt id.

## 5. Open items by LOW batch

Every row is self-contained: scope, ids, owner and trigger are resolved from the register that last stated them (listed in Based on), and the **due point** says when the batch must be done. Sizes and members are v45's, changed only in batches N, X, Y and the new AD. Where membership was carried as "as vN § 5", the ids below are the last literal list plus the later "new" entries, and the size agrees at every step; they were not re-checked id by id against every register in between **(unverified beyond the chain)**. "Item N" is a number of the next-release checklist (section 6.2).

Due-point kinds: **release condition** (must be done before the next release is tagged), **release check** (looked at during release preparation, not a condition), **plan and date** (the first plan after a named release, with a last date), **on trigger** (done when the named change happens; no date), **external**, **user**, **on hold**.

| Batch | Scope | Ids | Size | Owner | Due point |
|---|---|---|---:|---|---|
| K | Security runtime (`security-audit` servers) | SEC-T714-02, SEC-T714-04, SEC-T714-06, SEC-T714-08, SEV-T690-02, SEV-T690-04, SEC-T665-07, SEC-T825-01 | 8 | devops-engineer; technical-writer (wiki residual of SEC-T714-06) | **On trigger**: the next change to `implementation/runtime/security/`; SEC-T665-07 on its reopening conditions; SEC-T825-01 at the next lock regeneration. Not a release condition |
| L | CWSO helper scripts in emage.code | SEC-T726-01, SEC-T726-02, SEC-T726-03, TD-T726-01, TD-T726-02 | 5 | devops-engineer | **On trigger**: the next change to the CWSO helper scripts; TD-T726-02 before the next Proxmox setup. Not a release condition |
| M | CWSO repository | SEC-T728-01, SEC-T727-01, SEC-T727-02 (these three first), SEC-T727-03, -04, -05, SEC-T728-02, -03, TD-T728-01, -02, -03, SEC-T696-07 | 12 | devops-engineer (in the CWSO repository; agent branch from CWSO `origin/develop`, MR into CWSO `develop`) | **On trigger**: the next CWSO change; TD-T728-02 adoptable since 2026-11-04; TD-T728-01 in the next CWSO release notes; SEC-T696-07 (b) before untrusted modules are accepted. Not an emage.code release condition |
| N | Release and maintainer tooling (`publish-release.py`, `verify-release-docs.py`, `dry-run-publish-release.py`, `sync-wiki.py`, CI locks, the npm step) | SEC-T730-03, -04, -06, SEC-T731-03, -04, -05, SEC-T732-01, -02, TD-T808-01, QA-T818-04, **new:** TL-T970-03 | 11 | devops-engineer | **On trigger**: the next fixing round of the release tooling (no source binds it to a release); TD-T808-01 at the next version of the Brave record at the latest; TL-T970-03 at the next change of `scripts/dry-run-publish-release.py` or `scripts/sync-wiki.py` (split `run_dry_run`, reduce `upsert_page`'s parameters); **QA-T818-04 before the next probe tag** (item 46: until fixed, a probe tag is deleted on the remote and locally) |
| P | Upstream report to the Brave project | SEC-T702-08 (issue #377, filed by the user 2026-11-19), SEC-T925-01 | 2 | upstream (the Brave project) for the fix; devops-engineer for the pin bump that carries it (`docs/wiki/mcp-pin-bump-checklist.md`) | **External**: closes when a Brave release with the fix is published and pinned (#377 open, PR #382 unmerged, T963); **release check** at each Brave pin bump and at next-release preparation; SEC-T925-01 also before `brave_answers` is ever enabled |
| Q | Next release document and its gate rulings | TD-T723-01, SEC-T735-08, SEC-T735-09, TL-T780-09, TL-T821-01 | 5 | release-manager; the orchestrator routes | **Release condition**: each release's preparation (the next release document). Carried out for v13.0.0; recurs |
| R | Release-gate text, third round | SEC-T693-07, SEC-T959-01 | 2 | the orchestrator routes each; for SEC-T959-01 a superseding record by solution-architect that the user accepts, then backend-developer or technical-writer to apply and re-pin, and a Security Engineer review | **On trigger**; the route precondition is **met** (plan-229 § Routes). SEC-T693-07: no text fix; it closes only if an enforced control is built (plan-133; nothing proposes one). SEC-T959-01: at the next edit of `validation-gates` § Verdict Rules, through a superseding record (T959 candidate wording); until then its **interim comparison is a release condition** (item 54 point 2; met for v13.0.0, Addendum 13). The id itself is not a release condition |
| V | Release gate, fourth round. **Ended** (plan-227) | none | 0 | devops-engineer | **Release condition met** (item 52) |
| X | The CI pin tests, the git fetch environment and the clone's CA file | SEC-T881-02, SEC-T934-01, SEC-T934-02, SEC-T947-01, SEC-T947-02. **Left (fixed):** SEC-T932-03 | 5 | devops-engineer | SEC-T881-02: **on hold** (the user, 2026-11-21, "Keep the lock (Recommended)"; waits for item 17, the next full regeneration). SEC-T947-01, -02: **on trigger**: the next batch X plan, which replaces the five observation lines with one silent fail-closed check (item 52 point 18.2; plan-222 "Decision: Replace them with one silent check"); point 18.1 was met at v13.0.0. SEC-T934-01, -02: **on trigger**, no source trigger; read here as the next edit of `scripts/check-git-ca-pin.sh` or the branch-fetch jobs' pin tests (my reading). Not a release condition (v42 § 6.2) |
| Y | Shipped text and records | SEC-T904-01, SEC-T904-03, **new:** TL-T962-01 | 3 | technical-writer (SEC-T904-01, TL-T962-01); devops-engineer (SEC-T904-03) | **On trigger**: SEC-T904-01 at the next edit of the pin-bump checklist page, and **at the latest before the next image bump** (so before or with batch AD's SEC-T973-02, -03); SEC-T904-03 at the next edit of the `.gitlab-ci.yml` header; TL-T962-01 at the next edit of `implementation/PREREQUISITES.md`, at the latest with SEC-T973-02's Node floor change. Not a release condition |
| AD | **New.** CI image and MCP pin bumps after v13.0.0 | SEC-T973-01, SEC-T973-02, SEC-T973-03 | 3 | devops-engineer (a Security Engineer review of the bump; items 19, 35, 50 apply) | **Plan and date**: the first plan after v13.0.0 (T973's "after v12.1.0", re-based by plan-232 Addendum 7; T971 § 8); SEC-T973-02 and -03 **no later than 2027-03-19** (the image review date's last passing day). Not a release condition on any source |
| F | PoC scanner | SEC-011, SEC-T674-06 | 2 | backend-developer; devops-engineer | **On trigger**: the next PoC-scanner change. Not a release condition |
| U | Live checks and user | K-20 (open), SEC-T658-02, TD-T697-03, SEC-T694-10, SEC-T694-12, SEC-T695-06 | 6 | the user or an authorised live session | **User**: user actions A-2, A-7, A-11, A-15 (K-20 keeps the refused-call, launch and refused-read checks). No date; optional per v42 § 7 |
| AB | Opencode permission, third round: the generator's permission maps and their evidence runs | SEC-T856-02, SEC-T867-03, TL-T876-02 | 3 | devops-engineer (generator, tests and docs; the orchestrator assigns) | **On trigger**: the next change to the Opencode permission generator or its docs, or the next `mcp-agent-denials-evidence` run, whichever comes first (not met in plan-232, T962 § 6); **release check** at next-release preparation (item 49) |
| AC | Installer source-scan tests. **Closed as an effort; maintenance only** (plan-225, "Close batch AC") | SEC-T950-01, SEC-T950-02 | 2 | devops-engineer | **On trigger** (ordinary maintenance, no round 4): the next edit of the scan helpers in `tests/functional/test_install_removed_platform_v11.py` or of `scripts/install.sh`'s notice functions, call sites or `.pi`/`.gemini` lines. A full-file pin of `install.sh` is not planned (T950 § 4). Not a release condition |

Total 8 + 5 + 12 + 11 + 2 + 5 + 2 + 0 + 5 + 3 + 3 + 2 + 6 + 3 + 2 = **69** = 68 tracked-LOW + 1 open (K-20). Against v45's 65: - 1 fixed (SEC-T932-03, X) + 5 new (TL-T970-03 in N, TL-T962-01 in Y, SEC-T973-01 to -03 in AD). **No open item carries a grade above LOW** on any scale; K-20 and TD-T808-01 have no reviewer's grade.

**By due point**: release conditions before the next release: **Q** (5) and **R's SEC-T959-01 interim comparison** (item 54 point 2; the id itself is on trigger); plan and date: **AD** (the first plan after v13.0.0; -02, -03 by 2027-03-19); release checks: P, AB; before the next probe tag: N's QA-T818-04; before the next image bump: Y's SEC-T904-01; on hold: X's SEC-T881-02; user: U; the rest on trigger (X's SEC-T947-01, -02 with the point 18.2 plan).

**Rows changed against v45: N** (10 to 11: TL-T970-03; scope names the two scripts), **X** (6 to 5: SEC-T932-03 fixed; the tag-pipeline due point is replaced by the point 18.2 trigger), **Y** (2 to 3: TL-T962-01; SEC-T904-01's link to AD), **AD** (new, 3). Batch P's and AB's rows gain a source note only; Q's and R's rows note v13.0.0. No other row changes.

## 6. Accepted risks, next release and dates

### 6.1 Accepted risks

**SEC-T660-01 and SEC-T665-01 are accepted by the user for v13.0.0 only** ("Accept for v13.0.0 (Recommended)", each, 2026-12-10; plan-232 Addendum 9 on the question recorded verbatim in Addendum 8, commit `517af016`, question put on 2026-12-10), after T974's dated statement made for v13.0.0 (2026-12-10), with T964 (2026-12-09) and T871 (2026-11-19, the confirming review); ADR-017's record was met and the recorded comparison (with SEC-T959-01's interim id, grade and date checks) passed 15 checks per finding (Addendum 13); v13.0.0 was tagged before the deadline. Review **2027-01-28** (ADR-015; the token renewal). Each returns at the next release that ships it, to be fixed or accepted again (item 43), with ADR-017's record (item 54). The v12.1.0 acceptances of 2026-12-09 are history only. TD-T697-07 stays accepted, not release-shipped, ending **2027-01-29**. **SEC-T922-03** stays accepted LOW residue with v37's reopen condition (a reading of the runner source showing that the runner's own job-token calls trust only the CA file); the clone observation that fixed SEC-T932-03 is not that reading, so the condition is not met.

### 6.2 Next release checklist (the release after v13.0.0)

v45 § 6.2 stands with its numbers and text (38 numbers; item 52 with 18 points, item 53 six, item 54 three), now for the release after v13.0.0. Status at v13.0.0 from T962 § 5 (routes), the gate reviews, Addenda 11 to 13 and the Outcome:

- **Met at v13.0.0 and recurring at the next release** (the rule or duty returns with each release document or tag): 3, 4 (TD-T723-01), 6, 7, 9, 10 (SEC-T735-09), 11, 12, 14, 15, 16, 18, 20, 21, 22, 23, 24, 25, 27, 28, 29, 30, 35, 43, 44, 46, 47, 48, 49, 50, 51. Notes for the next release:
  - **Item 43**: SEC-T660-01 and SEC-T665-01 are accepted for v13.0.0 only; the next release needs a fix or a new acceptance, with a Security Engineer's dated statement made for that release first. If that release is tagged after **2027-01-28**, the review date has passed and the question must state it and carry a new deadline still ahead.
  - **Item 46**: QA-T818-04 is still open; a probe tag is deleted on the remote (the user) and locally.
  - **Items 19, 35 and 50**: batch AD's bumps (SEC-T973-01 to -03) trigger them if they land before the next release: the digest-bump recipe (19), both CA-chain jobs on the release commit (35), and the pin age check with any young-pin exception voided by a bump (50).
- **On hold, carried**: 17 (SEC-T881-02, "Keep the lock (Recommended)").
- **n/a at v13.0.0, carried**: 19 (no bump in plan-232; applies again with AD), 26 (`run-allowlisted.py`).
- **Open, carried**: 8 (the npm step in a tag pipeline; musl lock). The `release` job succeeded on 3178841258, but no source in the range records the npm step's lines; it stays open **(unverified)**.
- **Item 52**: points 1 to 18.1 are met by the first `v*` tag pipelines (probe 3178398736 for the gate points and 18.1; tag 3178841258 for all three jobs on runner #59129270, `release` included, "RELEASE TAG TREE: PASS", and 18.1 again). The record gives the runner, the gate lines, the green `release` job and the five words; it does not list points 4 and 8 to 12 one by one **(unverified point by point)**. **Point 18.2 carries** as the next batch X plan (SEC-T947-01, -02), not a release condition. Every `v*` tag pipeline must still show runner #59129270 for all three tag jobs (item 44; SEC-T741-17 reopens otherwise).
- **Item 53: met at v13.0.0; closed.** Its six points were batch I's migration notes for the release that shipped batch I (T967 MI-2 to MI-6; T969 fresh install and `--update`). Nothing recurs.
- **Item 54**: points 1 and 2 met at v13.0.0 (Addendum 13) and **recur** for every release verdict that rests on a user-accepted `SECURITY:MEDIUM` (point 2 until SEC-T959-01's superseding text change). **Point 3** (release notes for the changed `validation-gates` and `release-manager` text) **was met** by MI-7 of `docs/releases/v13.0.0.md`; it does not recur.

Count: **38 numbers** carried, of which **37 live** (53 closed); item 52 reduced to point 18.2, item 54 to points 1 and 2. No new number: batch AD is not a release condition, and its checks fall under items 19, 35 and 50.

### 6.3 Dates

As v45 § 6.3; today is 2026-12-10.

- **Passed**: as v45; and 2026-12-10, v13.0.0 tagged before the 2027-01-28 deadline of its two acceptances (met).
- **Future**: **2027-01-28** GitLab token renewal and the SEC-T660-01 / SEC-T665-01 review; **2027-01-29** end of TD-T697-07; **2027-03-19** last day for SEC-T973-02 and -03 (batch AD) and the last passing day of `test_ci_hash_pins.py` on the image review date; **2027-03-20** that test fails (`ci_images_reviewed_on: 2026-11-19`, read here at `.gitlab-ci.yml:25`; `.gitlab-ci.yml` did not change in the range); **2027-11-30** the `WIKI_TOKEN` expires (renew before then with the same role, Planner, as `docs/wiki/README.md` documents).

## 7. User actions

v45 § 7 stands, with these changes:

- **Done**: the plan-232 answers and approvals (section 4.1); the deletion of the probe tag `v13.0.0-gate.1` on origin (Outcome); "v46 go" for this register.
- **Housekeeping, optional**: a stale local tag `v11.0.0-gate.1` in the shared repository (read here: `git tag -l '*gate*'` lists only `v11.0.0-gate.1`; not on origin per checkpoint-045); the user may delete it locally. The remote branch `release/v13.0.0` is kept, as earlier release branches (checkpoint-045); no action.
- **Before 2027-01-28**: the GitLab token renewal and the SEC-T660-01 / SEC-T665-01 review (ADR-015); any release after that date needs the user's new decision on both (item 43).
- **SEC-T881-02 on hold** (the user, 2026-11-21: "Keep the lock (Recommended)").
- **Optional: the scratch-project test job** (A-21), **K-20 / A-7** (the one-time live client checks, open), **the CI/CD variable check** (SEC-T751-05; item 52 point 7), the runner patching rule (item 44) and removing `/tmp/evidence-run`: as v45.

**Questions the user may rule on:** none open on the record. Each further step (batch X point 18.2, batch AD) needs the user's word (checkpoint-045 § Next steps), which is a go, not an open question.

## 8. Method, limits and validation

- **Carried statuses**: v45's rows and lists, plus the sources in Based on. Plan-233 § Facts and plan-232 are the only sources for the merges (!760 to !763), the pinned shas, the suite counts (3100 OK, skipped=25 on `develop` and at the release tip; skipped=24 in T969) and the pipelines. No network call was made; no job log was read.
- **The search for changes**: every id-like token was extracted from the 2845 lines added in `3fbe4c0b..fe9b8d7a` and set against the text of registers v1 to v45 (word match); the result is section 1.2 (83 distinct tokens: 16 in no register, of which 10 new debt ids; 16 non-debt tokens in registers; 51 debt ids in registers, of which 1 changes status and 2 change qualifier).
- **Read here, beyond the sources' word**: SEC-T932-03's closing rule in T947 § 5 and v42 § 6.2; T971's remediation text for SEC-T971-01; `c1579384`'s diff for TL-T970-01, -02 and QA-T969-01; the `BRAVE_MCP_ENABLED_TOOLS` counts in the release document and `PREREQUISITES.md`; the tag object and its commit; the local gate tags; the image review date; the drift baseline's empty list; the ledger counts.
- **Section 5**: carried from v45 § 5 (self-contained); rows N, X, Y changed, AD new, totals changed.
- **Counting**: 10 ids new (5 tracked-LOW, 5 fixed); 1 status change (tracked-LOW to fixed); 2 qualifier changes (accepted); section 5 has 69 ids.
- **Still unverified**:
  - Carried from v45 § 8.
  - The five observation words and the tag pipeline's results are taken from plan-232 and checkpoint-045; no job log was read here.
  - Item 52 points 4 and 8 to 12 at the tag pipeline, point by point; item 8.
  - The fix content of the T973 findings (advisory ranges, Node and OpenSSL versions) is taken from T963 and T973.
- **Not run here**: the suite, the pipelines, the release gate, `--print-drift`, any audit.
- **Validators run before commit**: `python3 docs/tasks/validate-tasks.py`, `timeout 300 python3 -m unittest tests.functional.test_link_integrity`, `python3 -m unittest discover -s tests -p 'test_team_health*'` (exit codes in the T975 report).

## 9. Review mode and references

- Read-only review; no source modified. Reviewed by: Tech Lead.
- Inputs:
  - `tracked-debt-register-v45.md` (§ 5 carried); registers v1 to v45 (the token search, by grep; v42 for SEC-T932-03's rule and item 52); `plan-233-tracked-debt-register-v46.md`; `plan-232-next-release.md`; `checkpoint-045-release-v13.0.0.md`; `docs/releases/v13.0.0.md`; `release-next-audit-v2.md`; `mcp-pin-audit-next-v2.md`; `security-confirmation-t964-sec-t660-t665-v1.md`; `security-confirmation-t974-sec-t660-t665-v1.md`; `security-review-t973-t963-findings-v1.md`; `qa-gate-release-v13-v1.md`; `tech-lead-release-v13-v1.md`; `security-review-t971-release-v13-v1.md`; `independent-check-t972-v1.md`; `security-review-t947-sec-t932-03-observe-v1.md` (§ 5, § 6);
  - `git diff --shortstat`, `--name-only` and `-U0` of `3fbe4c0b..fe9b8d7a`; `git log --first-parent 3fbe4c0b..fe9b8d7a`; `git show c1579384`; `git cat-file -t v13.0.0`; `git tag -l '*gate*'`.
- Decision IDs: ADR-011, ADR-015, ADR-016, ADR-017.
