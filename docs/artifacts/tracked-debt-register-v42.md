# Artifact: tracked-debt-register-v42.md

> Immutable once produced; revisions bump `<N>`.

Based on: `docs/artifacts/tracked-debt-register-v41.md` (823 ids; v41 and earlier stay the record for the text of every id that did not change, and for every id that was `fixed` or `obsolete` there; its § 5 and § 6 are carried by reference where this register says "as v41"); `docs/plans/plan-224-tracked-debt-register-v42.md` (§ User request, § Facts since v41, § The orchestrator's expected delta, § Task Decomposition) and `docs/tasks/task-T951.md`; `docs/plans/plan-220-sec-t702-09-record.md` (§ Ruling, § Outcome; T945); `docs/plans/plan-221-sec-t932-03-observe.md` (§ User request, § Outcome; T946, T947); `docs/artifacts/security-review-t947-sec-t932-03-observe-v1.md` (T947, with the orchestrator's addendum; § 3, § 5, § 6, verdict); `docs/plans/plan-222-sec-t932-03-silent-check-decision.md` (§ User decision, § What this decides; T948); `docs/plans/plan-223-batch-ac-round-3.md` (§ User request, § Outcome; T949, T950); `docs/artifacts/security-review-t950-batch-ac-round-3-v1.md` (T950, with the orchestrator's addendum; § 2, § 3, § 4, verdict); the T945 to T950 rows of `docs/tasks/completed-tasks.md`. Requirements and architecture artifacts: none apply (a debt register). Decision IDs referenced: ADR-011, ADR-013 (the `.pi` never-delete rule behind SEC-T950-02), ADR-014, ADR-015, ADR-016 (carried in section 6.1; no decision in the range).

## Metadata

- **Producer**: tech-lead (read-only on source; the only file written in the repository is this artifact). **Task**: T951 (plan-224). **Date**: 2026-12-08.
- **Tree read**: branch `agent/tech-lead/T951` (develop `aec8fbb2` plus the plan-224 commits `0c990da2`, `adebc6ac`). The range for "lines added since v41" is `ce073c2b..aec8fbb2`: 16 files, 980 lines added and 8 removed (read here: `git diff --shortstat`, `--name-only`). Code and CI files in the range: `.gitlab-ci.yml` (T946: five observation lines in `default.hooks.pre_get_sources_script` and their comment; one comment line changed), `tests/functional/test_ci_hash_pins.py` (T946) and `tests/functional/test_install_removed_platform_v11.py` (T949); docs: plans 220 to 223, the T947 and T950 reviews, the completed-tasks ledger and the briefs of T945 to T950. No change to `scripts/`, `implementation/`, `docs/releases/`, `docs/wiki/` or `tests/golden/` (read here: `git diff --shortstat` on those paths, empty). The four merges on develop's first-parent line are `5d8a4127` (T945), `7981789d` (T946), `83c080a8` (T948), `aec8fbb2` (T949) (read here: `git log --first-parent`).
- **Review mode**: read-only. "Unchanged" means no source in the range names the id with a change of status, checked by searching the added lines for every id-like token (section 1.2). "Read here" means a grep, line read or `git` query on this tree. Anything not traced is **(unverified)**.
- **Not opened**: `tests/golden/held-out/`, any `.env*` or credential file, any token file, the user's secret stores and settings files, the CWSO repository, any GitLab job log. No network call was made. No credential, token value or network address is written here.
- **Policy** (unchanged, the user 2026-10-23): "Track LOW items as debt, stop chasing (Recommended)". Status vocabulary, id prefixes and what counts as a debt id: as in v5 and v26.
- **Batch letters**: **AC continues** (round 3 ran; its five v41 ids are fixed, two new ids enter; closing it is an open choice for the user, section 7). **X** gains two ids. No other batch changes.

## 1. Summary

v42 holds **827 ids**: the 823 of v41 and **4 new** (SEC-T947-01, -02 from T947; SEC-T950-01, -02 from T950). After v42: **691 fixed**, **47 accepted**, **16 obsolete**, **1 open**, **72 tracked-LOW**.

- **Open above LOW: nothing.** T947 (PASS) and T950 (CONDITIONAL_PASS) each found 0 CRITICAL, 0 HIGH, 0 MEDIUM; T950's conditions (C1 record the ids, C2 a clean suite at the merge commit) are met by the plan-223 Outcome and the orchestrator's addendum. The one open id is K-20 (live checks, the user; no grade). TD-T808-01 has no reviewer's grade (the orchestrator's id, called LOW). SEC-T660-01 and SEC-T665-01 stay **accepted MEDIUM for v12.0.0 only** (accepted, not open). TD-T697-07 (MEDIUM) stays accepted, not release-shipped, ending 2027-01-29.
- **Fixed since v41, from tracked-LOW (5)**: SEC-T943-01 to -05 (section 2.2; -02 and -03 for the five pinned notice bodies, their raised scope).
- **Narrowed, still tracked-LOW (1)**: SEC-T932-03, closed by observation for the docker and dind runners, open for the release-gate runner until the first `v*` tag pipeline (section 2.2).
- **New, tracked-LOW (4)**: SEC-T947-01, -02 (batch X); SEC-T950-01, -02 (batch AC) (section 3).
- **Unchanged**: SEC-T702-09 stays `fixed` (plan-220: the v41 § 7 question 3 misstated the record; dropped). SEC-T881-02 stays tracked-LOW in X on hold ("Keep the lock (Recommended)", 2026-11-21).
- **Runtime proof**: the first `v*` tag pipeline stays the proof of the tag-job lines (item 52 point 17) and now also reads the five observation words on the release-gate runner (item 52 point 18, new). **Next-release checklist**: 37 numbers carried, none new; item 52 gains point 18 (plan-222) (section 6.2). **Dates**: as v41, today 2026-12-08 (section 6.3). **User actions**: question 1 replaced by the open choice on closing batch AC, question 2 decided, question 3 dropped (section 7).

Arithmetic, from the v41 totals:

| Status | v41 | leaves | enters | v42 |
|---|---:|---|---|---:|
| fixed | 686 | | + 5 from tracked-LOW (SEC-T943-01 to -05) | **691** |
| accepted | 47 | | | **47** |
| obsolete | 16 | | | **16** |
| open | 1 | | | **1** |
| tracked-LOW | 73 | - 5 fixed | + 4 new (SEC-T947-01, -02, SEC-T950-01, -02) | **72** |
| **all** | **823** | | + 4 new ids | **827** |

Check: 691 + 47 + 16 + 1 + 72 = 827. Open or tracked: 72 + 1 = 73, the size of section 5.

### 1.1 Ids by v41 status and status now

| v41 status | ids | now fixed | now accepted | now obsolete | now open | now tracked-LOW |
|---|---:|---:|---:|---:|---:|---:|
| open | 1 | 0 | 0 | 0 | 1 | 0 |
| tracked-LOW | 73 | 5 | 0 | 0 | 0 | 68 |
| accepted | 47 | 0 | 47 | 0 | 0 | 0 |
| fixed | 686 | 686 | 0 | 0 | 0 | 0 |
| obsolete | 16 | 0 | 0 | 16 | 0 | 0 |
| **all v41 ids** | **823** | **691** | **47** | **16** | **1** | **68** |
| new in v42 | 4 | 0 | 0 | 0 | 0 | 4 |
| **all v42 ids** | **827** | **691** | **47** | **16** | **1** | **72** |

### 1.2 New ids by source and final status

| Source | new | fixed | tracked-LOW |
|---|---:|---:|---:|
| `security-review-t947-sec-t932-03-observe-v1.md` § 3: SEC-T947-01, -02 | 2 | 0 | 2 (X) |
| `security-review-t950-batch-ac-round-3-v1.md` § 3: SEC-T950-01, -02 | 2 | 0 | 2 (AC) |
| **All new** | **4** | **0** | **4** |

**Ids minted in the range beyond the reviews' lists: none.** A search of the 980 lines added in `ce073c2b..aec8fbb2` (`git diff -U0`) for every token of the form `<LETTERS>-T<number>-<suffix>` or `<LETTERS>-<digits>` (which covers `ADR-<digits>`) finds **20 distinct literal tokens**, set against the text of registers v1 to v41 (word match; 41 files).

- **In no register (4)**: SEC-T947-01, -02, SEC-T950-01, -02, the four new ids (section 3).
- **In earlier registers (16)**:
  - SEC-T943-01 to -05 (the five that change status, section 2.2); SEC-T932-03 (narrowed, section 2.2);
  - SEC-T702-09 (fixed since v22; named by plan-220, no change); SEC-T780-03 (fixed at v40; named as text in T950 § 4, no change); SEC-T920-03 (fixed at v39; named in T947 § 3 as "SEC-T920-03's side", no change); SEC-T941-02 (fixed at v41; named in T950 § 2 and § 3 as the precedent, no change);
  - `ADR-013`, `ADR-014` (decisions, not debt ids);
  - `K-28`, `M-4`, `X-04` (labels of the v11.0.0 and v12.0.0 release documents, cited by plan-220; earlier registers list them as labels that are not debt ids);
  - `O-1` (T950's observation without a grade; the same literal is an unrelated label in earlier registers; no id, section 1.4).

**Duplicates: none.** SEC-T950-01 (the pins bind text, not what the name runs) and SEC-T950-02 (the Pi scan's short word list) are residues of round 3; SEC-T950-01 is part of the wider known limit SEC-T780-03 (fixed at v40 as a recorded limit) but names a different control, the five pins (T950 § 3, Summary). SEC-T950-02 is the Pi-scan counterpart of SEC-T941-02 (Gemini scan, fixed); different scan, not a restatement. SEC-T947-01 and -02 concern T946's new observation lines and guard; SEC-T947-02 (b) touches the `GIT_SSL_CAPATH` side of SEC-T920-03 (fixed) but names a gap in the observation, not in T931's hook.

### 1.3 SEC-T881-02: unchanged

No source in the range changes it (the user, 2026-11-21: "Keep the lock (Recommended)"; it waits for item 17 of § 6.2, the next full regeneration). It stays tracked-LOW in X. This agrees with the plan.

### 1.4 My rulings

**SEC-T943-02 and -03: `fixed`, not partly fixed.** T950 § 2 rules them "closed for the pinned bodies", which is the scope they were raised in (T943 raised them against the notice-body scan). The line-by-line heuristic keeps the gap only as a second layer behind the pins; that is a property of the heuristic, not a remainder of the finding, and T950 mints no residue id for it. So both are fixed, as plan-223 § Outcome records.

**SEC-T932-03: tracked-LOW, scope narrowed.** T947 § 5 closes it by observation for the docker and dind runners and keeps it tracked-LOW for the release-gate runner. Status is unchanged; the scope column now reads "release-gate runner only" (section 2.2).

**O-1 of T950: no id.** It is an observation without a grade (the reader assertion prints repository source on mismatch; no secret). The v37 § 1.4 precedent: no id without a reviewer's finding or a control effect.

**SEC-T947-02 after the plan-222 replacement.** Plan-222 says the replacement fixes SEC-T947-02 (a, b). Parts (c) repo-local config and (d) shell-executor behaviour are not addressed by that shape: on a shell executor a fail-closed check would fail the job rather than print a false "no". I record this for the replacement's security review to rule (fixed, or a residue id); it changes no count now (section 6.2, item 52 point 18).

## 2. v41 ids re-checked

Every v41 `open`, `tracked-LOW` and `accepted` id (121) is covered: the changed ones have a row here, the rest are unchanged and carried. The v41 `fixed` and `obsolete` ids stay as v41 records them, SEC-T702-09 included (plan-220).

### 2.1 v41 `open` (1)

**Unchanged (1)**: K-20 (batch U, A-7). No source in the range records a live client check.

### 2.2 v41 `tracked-LOW` (73)

Basis: the plan-221 and plan-223 Outcomes, the T945 to T950 ledger rows and the T947 and T950 reviews with their addenda. Plan-224 § Facts: !748 to !751 (pinned `bd3bd3a6`, `b481928d`, `8cef0956`, `3d68eee4`; clean suites 3060, 3064, 3064, 3073 OK, skipped=25; pipelines green for !749 and !751). Taken as given, not re-run here.

**Changed to fixed (5).** Evidence is T950 § 2; file:line are the reviewer's and refer to `tests/functional/test_install_removed_platform_v11.py` at T949 `71c851e1`.

| Id | v41 batch | now | Evidence |
|---|---|---|---|
| SEC-T943-01 | AC | **fixed** (T949 `71c851e1`; T950 § 2) | `:694-695`: any `&` left after removing `&&` is refused on a non-echo line (`a & b`, trailing `&`, `\|&`, `&&&`); mutation test `:883-889` (4 cases plus a negative `&&` case) |
| SEC-T943-02 | AC | **fixed** for the five pinned notice bodies (T949; T950 § 2) | sha256 pins `NOTICE_BODY_SHA256`: any added line changes the hash; mutation `:924-929` with the literal lines and the no-inner-quote variant, in every pinned body (`:978-984`). Heuristic gap remains as a second layer only (section 1.4) |
| SEC-T943-03 | AC | **fixed** for the five pinned notice bodies (T949; T950 § 2) | Same pins; mutation `:930-931` (`${x@P}` and the arithmetic subscript under `-eq`) |
| SEC-T943-04 | AC | **fixed** (T949; T950 § 2) | Reader pinned twice: the `manifest_declares_platform` sha256 and the exact text `EXPECTED_READER` (T943's remediation); all 17 listed forms refused (`:933-938`, `:986-996`) |
| SEC-T943-05 | AC | **fixed** (T949; T950 § 2) | `:651` (Gemini) and `:253` (Pi) scan the full line; mutation `:596-597` |

**Narrowed, unchanged status (1).**

| Id | v41 batch | now | Evidence |
|---|---|---|---|
| SEC-T932-03 | X | **tracked-LOW**, scope narrowed to the **release-gate runner** | T946 `49fcac80` added five observation-only lines; all 14 jobs of pipelines 3169560474 and 3169560570 on runners `gitlab-runner-16025-docker`, `-16026-docker`, `-16025-dind`, `-16027-dind` printed `ca-file-var=yes ca-file-nonempty=yes clone-ca-config=yes clone-ca-is-ca-file=yes git-ssl-cainfo-var=no` (plan-221 § Outcome; T947 § 5; the orchestrator's addendum). Closed by observation for docker and dind. The release-gate runner runs only `v*` tag jobs, which did not run; the tag jobs inherit the same hooks, so the first `v*` tag pipeline prints the five words. Residue SEC-T947-02 (a to d) limits what the observation proves. Route decided by plan-222 (section 7) |

**Unchanged (67 tracked-LOW, plus SEC-T932-03 above = 68)**: by batch: K 8, L 5, M 12, N 10, P 2 (SEC-T702-08, SEC-T925-01), Q 5, R 7, V 3, X 4 (SEC-T881-02, SEC-T932-03 narrowed, SEC-T934-01, SEC-T934-02), Y 2, F 2, U 5 (U's sixth id is K-20, open), AB 3: 8 + 5 + 12 + 10 + 2 + 5 + 7 + 3 + 4 + 2 + 2 + 5 + 3 = 68 = the 73 of v41 less 5 fixed. The sizes of unchanged batches are carried from v41 and not recounted id by id.

### 2.3 v41 `accepted` (47)

**Unchanged (47)**, with their v41 qualifiers (as v41 § 2.3). No source in the range names any of them.

## 3. New ids

Grades are the reviewers' own, all SECURITY:LOW. Owner: devops-engineer (the reviewers'). None is a defect in today's `.gitlab-ci.yml` or `install.sh`; each concerns how much a test or an observation proves.

| Id | Short description | OWASP | Status | Remediation (the reviewer's) | Batch |
|---|---|---|---|---|---|
| SEC-T947-01 | `hook_guard_problems` (`tests/functional/test_ci_hash_pins.py:197-199, 212-242`) is a denylist and its comment overclaims ("still cannot print a value or set a CA"): `printenv`, `head`, `od`, `base64`, `awk`, `sed`, `git config --list`, `git var -l` and pipes are not refused. The exact `DEFAULT_HOOKS` pin with review on change stays the primary control | A09 / A05 | **tracked-LOW** (new) | Make the guard an allowlist of a few line shapes; refuse `\|`, backticks and any other `$(`; correct the comment; add `printenv`, `head -c 64 …`, `git config --list` to `PRINTS_A_VALUE`. Plan-222: fixed by the silent-check replacement, which pins one silent line | X |
| SEC-T947-02 | The observation (`.gitlab-ci.yml:71-73` at T946) does not fully match the clone's trust inputs: (a) urlmatch on `CI_SERVER_URL`, not the clone URL; (b) `GIT_SSL_CAPATH` not checked; (c) repo-local `.git/config` effect unverified (build dir reused); (d) a shell executor would give a false "no" | A02 | **tracked-LOW** (new) | Use the token-free `"${CI_PROJECT_URL:-}.git"` as the urlmatch target; check `GIT_SSL_CAPATH`; pin both with mutation cases; confirm the release-gate runner's executor before relying on a "no". Plan-222: (a) and (b) fixed by the replacement; (c) and (d) for that plan's review (section 1.4) | X |
| SEC-T950-01 | The pins bind the text of the five notice bodies, not what bash runs when a pinned name is called: a redefinition not at line start, an alias, a trap, shadowing of `echo`, `test` or `python3`, or a call-site redirection (`install.sh:1391-1393`) leaves every pinned text unchanged | A08 | **tracked-LOW** (new) | Count definitions anywhere; refuse `alias`, `eval`, `source`, traps and shadowing function names; pin `printable`/`ascii_printable` and the three call sites. A full-file pin would close it but is not recommended (T950 § 4) | AC |
| SEC-T950-02 | The Pi line scan (`test_install_removed_platform_v11.py:255`) keeps its own short word list; `unlink`, `find -delete`, `rmdir`, `truncate`, `shred`, `dd of=`, `chown` on `.pi` paths pass outside the five pinned bodies (existed before T949; ADR-013 never-delete `.pi`) | A08 | **tracked-LOW** (new) | Use the shared `WRITE_OR_DELETE` in the Pi scan, plus a mutation case | AC |

**Why X and AC.** SEC-T947-01/-02 sit on the same surface as SEC-T932-03 (the CI clone's CA file, `default.hooks` and its pin test), owner devops-engineer: batch X. SEC-T950-01/-02 are residues of the round-3 fix on the installer source-scan tests, owner devops-engineer: batch AC (the plan and the reviewer agree).

## 4. Decisions since v41

### 4.1 The user's (words verbatim as recorded)

| Date | Words | What the source records | Source |
|---|---|---|---|
| 2026-12-07 | "SEC-T702-09 go" | The SEC-T702-09 record question (plan-220: T945) | plan-220 § User request; plan-224 § Facts |
| 2026-12-08 | "SEC-T932-03 go", then "Observe, then decide (Recommended)" | Observation-only hook lines (plan-221: T946, T947) | plan-221 § User request |
| 2026-12-08 | "Decision: Replace them with one silent check" | Answers v41 § 7 question 2: keep the five lines until the first `v*` tag pipeline, then replace them with one silent fail-closed check | plan-222 § User decision |
| 2026-12-08 | "Batch AC third round" | Answers v41 § 7 question 1 with option (b) (plan-223: T949, T950); the orchestrator had recommended stopping | plan-223 § User request |
| 2026-12-08 | "v42 go" | This register | plan-224 § User request |

I did not verify the words beyond those records. **No risk was accepted in the range**, by the user or by an agent. The user has **not** ruled on closing batch AC (section 7).

### 4.2 The orchestrator's rulings, and mine

| Item | Decision | By | Source |
|---|---|---|---|
| SEC-T702-09 stays fixed; v41 § 7 question 3 dropped | No conflict between the records; v41 § 7 question 3 misstated plan-204 and the v11.0.0 release document | the orchestrator (no user decision needed) | plan-220 § Ruling, § Outcome |
| SEC-T932-03 closed by observation for docker and dind, tracked-LOW for the release-gate runner | T947 PASS | T947 and addendum | plan-221 § Outcome; T947 § 5 |
| SEC-T947-01, -02 tracked LOW, batch X | As the reviewer asks | T947; **I confirm** the batch | section 3 |
| SEC-T943-01 to -05 fixed (-02, -03 for the pinned bodies) | T949; T950 CONDITIONAL_PASS, C1 and C2 met | T950 and addendum | plan-223 § Outcome |
| SEC-T943-02, -03 status `fixed`, not partly fixed | Raised scope is the pinned bodies | **mine** | section 1.4 |
| SEC-T950-01, -02 tracked LOW, batch AC | As the reviewer asks | T950 | section 3 |
| O-1 of T950: no id | Not a graded finding | **mine** | section 1.4 |
| The plan-222 step as item 52 point 18, not a new item | Same first `v*` tag pipeline (the v33 and v39 precedent for point 17) | **mine** | section 6.2 |
| Closing batch AC with round 3 | **Open choice for the user, not a decision** | the reviewer (T950 § 4) and the orchestrator (recommendation only) | plan-223 § Outcome; plan-224 § Facts; section 7 |
| Merges, pipelines, suite counts, ledger, runtime proof | As plan-224 § Facts | the orchestrator's record | section 8 |

### 4.3 Differences on the record

- **Against the orchestrator's expected delta: none in ids or counts.** 827 ids, fixed 691, accepted 47, obsolete 16, open 1, tracked-LOW 72; section 5 of 73, batch X 6, batch AC 2. I derive the same from v41 and the sources (sections 1, 1.2, 2.2, 3).
- **SEC-T947-02 (c, d) after the replacement.** Plan-224 and plan-222 say the replacement fixes SEC-T947-01 and -02 (a, b). Parts (c) and (d) are not covered by T947 § 6's shape; on a shell executor the fail-closed check would fail the job. Not a difference in counts; recorded for the replacement's review (section 1.4, section 6.2).
- **Skipped-test counts.** Plan-221 § Outcome and T947's addendum report the clean suite at `49fcac80` as 3064 OK, skipped=24 (two active ledger rows then); plan-224 § Facts reports the pinned closeout `b481928d` with skipped=25. Different commits; consistent with the v40 reading (one test skips only on an empty queue). Not re-run here.
- **Pinned shas.** The four merges are squash merges (read here: `git log --first-parent`); the pinned closeout shas `bd3bd3a6`, `b481928d`, `8cef0956`, `3d68eee4` are taken from plan-224 § Facts and not traced here.
- **Ledger.** Plan-224 § Facts: "0 active, 745 completed before T951". Read here: 745 `| T` rows in `docs/tasks/completed-tasks.md` and one in `active-tasks.md` (T951).

## 5. Open items by LOW batch

Carried from v41 § 5; **X and AC change**; all other rows unchanged.

| Batch | Scope | Ids | Size | Owner | Trigger |
|---|---|---|---:|---|---|
| K | Security runtime | as v37 § 5 | 8 | as v37 | as v37 |
| L | CWSO helper scripts in emage.code | as v37 § 5 | 5 | as v37 | as v37 |
| M | CWSO repository | as v37 § 5 | 12 | as v37 | as v37 |
| N | Release tooling, second round | as v37 § 5 | 10 | as v37 | as v37 |
| P | Upstream report to the Brave project | SEC-T702-08 (issue #377), SEC-T925-01 | 2 | as v37 | as v38 |
| Q | Next release document and its gate rulings | TD-T723-01, SEC-T735-08, SEC-T735-09, TL-T780-09, TL-T821-01 | 5 | as v37 | each release's preparation |
| R | Release-gate text, second round | as v37 § 5 | 7 | as v37 | as v37 |
| V | Release gate, fourth round | SEC-T900-02, SEC-T900-04, SEC-T900-06 | 3 | devops-engineer | as v37 |
| **X** | **The CI pin tests, the git fetch environment and the clone's CA file** | SEC-T881-02, SEC-T932-03 (release-gate runner only), SEC-T934-01, SEC-T934-02. **New:** SEC-T947-01, SEC-T947-02 | **6** | devops-engineer | as v39; SEC-T932-03, SEC-T947-01, -02: the first `v*` tag pipeline, then the plan-222 replacement (section 6.2, item 52 point 18) |
| Y | Shipped text and records | SEC-T904-01, SEC-T904-03 | 2 | as v37 | as v37 |
| F | PoC scanner | SEC-011, SEC-T674-06 | 2 | as v37 | as v37 |
| U | Live checks and user | as v37 § 5 | 6 | as v37 | as v37 (K-20) |
| AB | Opencode permission, third round | SEC-T856-02, SEC-T867-03, TL-T876-02 | 3 | as v37 | as v37 |
| **AC** | **Installer source-scan tests** | Left (fixed): SEC-T943-01 to -05. **New:** SEC-T950-01, SEC-T950-02 | **2** | devops-engineer | the next edit of the scan helpers in `tests/functional/test_install_removed_platform_v11.py` or of `scripts/install.sh`'s notice functions, call sites or `.pi`/`.gemini` lines (ordinary maintenance, as T950 § 4 suggests); or the user's ruling in section 7 |

Total 8 + 5 + 12 + 10 + 2 + 5 + 7 + 3 + 6 + 2 + 2 + 6 + 3 + 2 = **73** = 72 tracked-LOW + 1 open (K-20). Against v41's 74: AC minus 5 fixed plus 2 new, X plus 2 new = 74 - 5 + 4 = 73. The fixed ids are in no batch. **No open item carries a grade above LOW** on any scale; K-20 and TD-T808-01 have no reviewer's grade. No MEDIUM or higher finding arose in the range.

**Rows changed against v41: X, AC.**

## 6. Accepted risks, next release and dates

### 6.1 Accepted risks

As v41 § 6.1, unchanged: **SEC-T660-01 and SEC-T665-01 are accepted by the user for v12.0.0 only** ("Accept for v12.0.0 (Recommended)", 2026-11-19), after T871 (ADR-016); review **2027-01-28** (ADR-015); each returns at the next release that ships it, to be fixed or accepted again (item 43). TD-T697-07 stays accepted, not release-shipped, ending **2027-01-29**. **SEC-T922-03** stays accepted LOW residue with v37's reopen condition; no source in the range meets it. No risk was accepted in the range. SEC-T702-09's v11.0.0 acceptance is history (plan-220), not an accepted risk now; the rollback risk to v11.0.0 or earlier is already recorded in `docs/releases/v12.0.0.md` (plan-220).

### 6.2 Next release checklist (the release after v12.0.0)

v41 § 6.2 stands with its numbers and text (37 numbers; item 8 open; item 17 as amended in v29 and v31; item 52 with 17 points, point 17 as extended in v39; item 53 with six points, point 1 as extended in v41). Changes:

- **Item 52, point 18 (new, plan-222)**, next to point 17, after the first `v*` tag pipeline:
  1. Read the five observation words in the tag jobs' logs on the release-gate runner. If all five read `ca-file-var=yes ca-file-nonempty=yes clone-ca-config=yes clone-ca-is-ca-file=yes git-ssl-cainfo-var=no`, SEC-T932-03 is closed for the release-gate runner too. If any word differs, first confirm that runner's executor (a shell executor gives a false "no", SEC-T947-02 d), then bring option b or the cause back to the user before the replacement.
  2. In the next plan after that pipeline, replace the five lines with one silent, fail-closed check in the shape of T947 § 6 (the clone's resolved `http.sslCAInfo` for the token-free `"${CI_PROJECT_URL:?}.git"` equals the runner's non-empty CA file; neither `GIT_SSL_CAINFO` nor `GIT_SSL_CAPATH` is set), pinned with mutation cases in `tests/functional/test_ci_hash_pins.py`, with a Security Engineer review. This fixes SEC-T947-01 and SEC-T947-02 (a, b); that review rules on SEC-T947-02 (c, d) (section 1.4).
  3. Until then, the five lines stay unchanged (they always exit 0 and cannot break the tag pipeline, T947 § 4).
- **Behaviour change in the range: none user-facing.** Plan-221 is CI-only (five lines in every job's log; no trust changed, always exit 0); plan-223 is test-only (`scripts/install.sh` unchanged); plans 220 and 222 are records. No migration note is needed.
- **Item 52, point 17: unchanged** (as v41). No tag pipeline ran in the range. **Item 8** stays open. All other items: as v41.
- The batch X and AC debt is not a release condition.

Count: **37 numbers**, none new; item 52 has **18 points**, item 53 six.

### 6.3 Dates

As v41 § 6.3; today is 2026-12-08.

- **Passed**: as v41.
- **Future**: **2027-01-28** GitLab token renewal and the SEC-T660-01 / SEC-T665-01 review; **2027-01-29** end of TD-T697-07; **2027-03-20** `test_ci_hash_pins.py` fails (`ci_images_reviewed_on: 2026-11-19` at `.gitlab-ci.yml` line 25, re-read here; `.gitlab-ci.yml` changed in the range, but only from line 56 on, `default.hooks`), 2027-03-19 the last passing day; **2027-11-30** the `WIKI_TOKEN` expires (renew before then with the same role, Planner, as `docs/wiki/README.md` documents).

## 7. User actions

v41 § 7 stands, with these changes:

- **Done**: the user's "SEC-T702-09 go" (plan-220), "SEC-T932-03 go" and "Observe, then decide (Recommended)" (plan-221), "Decision: Replace them with one silent check" (plan-222), "Batch AC third round" (plan-223) and "v42 go" for this register (section 4.1).
- **SEC-T881-02 on hold** (the user, 2026-11-21: "Keep the lock (Recommended)").
- **Optional: the scratch-project test job** (A-21), **K-20 / A-7** (the one-time live client checks, open), **the CI/CD variable check** (SEC-T751-05; item 52 point 7), the runner patching rule (item 44) and removing `/tmp/evidence-run`: as v41.

**Questions the user may rule on (not decided here):**

1. **Close batch AC with round 3 (new; replaces v41's question 1, which the user answered with "Batch AC third round").** The reviewer (T950 § 4) and the orchestrator (plan-223 § Outcome, plan-224 § Facts) recommend closing batch AC with this round: the source-scan cycle is ended for the pinned bodies; what remains (SEC-T950-01, plus unpinned code reaching `.gemini` or `.pi` through a variable path, SEC-T780-03) has no end through source scans, and its controls are review of every `install.sh` change and the installer-run snapshot and FIFO tests. **The user has not ruled.** The options as I read them: (a) close the batch as an active effort and leave SEC-T950-01 and -02 tracked-LOW, worked as ordinary maintenance when their trigger (section 5) fires, under the policy "Track LOW items as debt, stop chasing (Recommended)" (2026-10-23); or (b) a round 4 for SEC-T950-01 and -02 (T950 § 3's static assertions; T950 advises against a full-file pin of `install.sh`). Either way batch AC stays in section 5 while its two ids are open. No count in this register depends on the choice.
2. **SEC-T932-03's route: decided** (plan-222, "Decision: Replace them with one silent check"): the five lines stay until the first `v*` tag pipeline, then one silent fail-closed check replaces them (section 6.2, item 52 point 18).
3. **SEC-T702-09's record: dropped** (plan-220): there is no conflict; SEC-T702-09 is fixed since v22 and shipped in v12.0.0; v41's wording of this question misstated plan-204 and the v11.0.0 release document.

## 8. Method, limits and validation

- **Carried statuses**: v41's rows and lists, plus the sources in Based on. Plan-224 § Facts and the plan-220 to -223 Outcomes are the only sources for the merges (!748 to !751), the pinned shas, the suite counts and the pipelines. No network call was made; no job log was read.
- **The search for changes**: every id-like token was extracted from the 980 lines added in `ce073c2b..aec8fbb2` and set against the text of registers v1 to v41 (word match); the result is section 1.2 (20 distinct tokens; 4 in no register, the four new ids; 10 debt ids, 2 ADRs and 4 labels in earlier registers).
- **Status reads**: v41 § 3 and § 5 for SEC-T943-01 to -05 (tracked-LOW in AC) and SEC-T932-03 (tracked-LOW in X); v39 for SEC-T920-03 (fixed); T947 § 3, § 5, § 6 and T950 § 2, § 3, § 4 with their addenda for the rulings; plan-222 for the decision; `.gitlab-ci.yml` line 25 and the range diff of `.gitlab-ci.yml` for the image review date; the ledgers for the counts.
- **Counting**: 4 ids new (2 by T947, 2 by T950); no duplicate; 0 fixed in the range among the new; 5 status changes into `fixed` from tracked-LOW; 1 scope narrowing without status change. Section 5 has 73 ids; the sizes of unchanged batches are v41's, not recounted id by id.
- **Still unverified**:
  - Carried from v41 § 8.
  - The suite and mutation results of T946 and T949 (agent-reported); T947 and T950 ran no test, mutation or bash; the orchestrator's addenda record the diff reads, the clean suites and the extraction of the five words from the 14 job traces.
  - The gitlab-runner source reading behind T946 (T947: line numbers unverified; the substance checked against gitlab.com).
  - The runtime behaviour of the tag jobs (item 52, points 1 to 18) and the release-gate runner's executor; no tag pipeline ran in the range.
  - The bash behaviour behind SEC-T950-01 (sketches, none run, T950 § 3).
  - The batch membership behind "as v37 § 5" for the unchanged batches.
- **Not run here**: the suite, the pipelines, the mutations.
- **Validators run before commit**: `python3 docs/tasks/validate-tasks.py`, `timeout 300 python3 -m unittest tests.functional.test_link_integrity`, `python3 -m unittest discover -s tests -p 'test_team_health*'` (exit codes in the T951 report).

## 9. Review mode and references

- Read-only review; no source modified. Reviewed by: Tech Lead.
- Inputs:
  - `tracked-debt-register-v41.md`; registers v1 to v41 (the token search, by grep); `-v39.md` (SEC-T920-03); `plan-224-tracked-debt-register-v42.md`; `plan-220-sec-t702-09-record.md` (Ruling, Outcome); `plan-221-sec-t932-03-observe.md`, `plan-222-sec-t932-03-silent-check-decision.md` and `plan-223-batch-ac-round-3.md` (User request or decision, Outcome); `security-review-t947-sec-t932-03-observe-v1.md` (§ 3, § 4, § 5, § 6, verdict, addendum) and `security-review-t950-batch-ac-round-3-v1.md` (§ 1 to § 6, verdict, addendum); the T945 to T950 rows of `completed-tasks.md`;
  - `git diff --shortstat`, `--name-only` and `-U0` of `ce073c2b..aec8fbb2`; `git diff ce073c2b..aec8fbb2 -- .gitlab-ci.yml`; `git log --first-parent ce073c2b^..aec8fbb2`; `.gitlab-ci.yml` line 25 (read here).
- Decision IDs: ADR-011, ADR-013, ADR-014, ADR-015, ADR-016.
