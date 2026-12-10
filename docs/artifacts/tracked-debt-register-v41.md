# Artifact: tracked-debt-register-v41.md

> Immutable once produced; revisions bump `<N>`.

Based on: `docs/artifacts/tracked-debt-register-v40.md` (815 ids; v40 and earlier stay the record for the text of every id that did not change, and for every id that was `fixed` or `obsolete` there; its § 5 and § 6 are carried by reference where this register says "as v40"); `docs/plans/plan-219-tracked-debt-register-v41.md` (§ User request, § Facts since v40, § The orchestrator's expected delta, § Task Decomposition) and `docs/tasks/task-T944.md`; `docs/plans/plan-217-batch-ac.md` (§ User request, § Outcome; T940, T941); `docs/plans/plan-218-batch-ac-round-2.md` (§ User request, § The 3 ids, § Outcome; T942, T943); `docs/artifacts/security-review-t941-batch-ac-v1.md` (T941, with the orchestrator's addendum; § 1, § 2, § 3); `docs/artifacts/security-review-t943-batch-ac-round-2-v1.md` (T943, with the orchestrator's addendum; § 1, § 2, § 3, § 5); the T940 to T943 rows of `docs/tasks/completed-tasks.md`; the precedents `tracked-debt-register-v15.md` (an id minted and fixed in the same range: SEC-T796-01) and `-v40.md` (batch AC opened). Requirements and architecture artifacts: none apply (a debt register). Decision IDs referenced: ADR-011, ADR-014 (the `.gemini` never-delete rule behind SEC-T941-02 and SEC-T943-05), ADR-015, ADR-016 (carried in section 6.1; no decision in the range).

## Metadata

- **Producer**: tech-lead (read-only on source; the only file written in the repository is this artifact). **Task**: T944 (plan-219). **Date**: 2026-12-07.
- **Tree read**: branch `agent/tech-lead/T944` (develop `006ff0b9` plus the plan-219 and T944 commits `5d9b848c`, `da661df5`). The range for "lines added since v40" is `92d0339b..006ff0b9`: 12 files, 785 lines added and 25 removed (read here: `git diff --shortstat`, `--name-only`). Code files in the range: `scripts/authoring-only-paths.py` (9 lines added, 5 removed; a runtime change, T940), `tests/functional/test_install_command_audience.py` and `tests/functional/test_install_removed_platform_v11.py`; docs: plans 217 and 218, the T941 and T943 reviews, the completed-tasks ledger and the briefs of T940 to T943. No change to `scripts/install.sh`, `.gitlab-ci.yml`, `docs/releases/`, `docs/wiki/`, `tests/golden/` or any generated mirror (read here: `git diff --name-only`). The range starts at v40's own merge, so v40 and plan-216 are not among the added lines.
- **Review mode**: read-only. "Unchanged" means no source in the range names the id with a change of status, checked by searching the added lines for every id-like token (section 1.2). "Read here" means a grep, line read or `git` query on this tree. Anything not traced is **(unverified)**.
- **Not opened**: `tests/golden/held-out/`, any `.env*` or credential file, any token file, the user's secret stores and settings files, the CWSO repository, any GitLab job log. No network call was made. No credential, token value or network address is written here.
- **Policy** (unchanged, the user 2026-10-23): "Track LOW items as debt, stop chasing (Recommended)". Status vocabulary, id prefixes and what counts as a debt id: as in v5 and v26.
- **Batch letters**: **AC continues** (round 1 and round 2 ran; its two v40 ids are fixed, five new ids enter). No other batch changes.

## 1. Summary

v41 holds **823 ids**: the 815 of v40 and **8 new** (SEC-T941-01 to -03 from T941; SEC-T943-01 to -05 from T943). After v41: **686 fixed**, **47 accepted**, **16 obsolete**, **1 open**, **73 tracked-LOW**.

- **Open above LOW: nothing.** T941 and T943 each found 0 CRITICAL, 0 HIGH, 0 MEDIUM; both verdicts are CONDITIONAL_PASS whose only condition (C1, record the new LOW ids) is met by the plan Outcomes and by this register. The one open id is K-20 (live checks, the user; no grade). TD-T808-01 has no reviewer's grade (the orchestrator's id, called LOW). SEC-T660-01 and SEC-T665-01 stay **accepted MEDIUM for v12.0.0 only** (accepted, not open). TD-T697-07 (MEDIUM) stays accepted, not release-shipped, ending 2027-01-29.
- **Fixed since v40, from tracked-LOW (2)**: SEC-T938-01, SEC-T938-02 (section 2.2).
- **New, fixed in the range (3)**: SEC-T941-01, -02, -03 (minted by T941, fixed by T942, ruled fixed by T943; section 3).
- **New, tracked-LOW (5)**: SEC-T943-01 to -05, batch AC (section 3).
- **Unchanged**: SEC-T881-02 stays tracked-LOW in X on hold ("Keep the lock (Recommended)", 2026-11-21).
- **Runtime proof**: the first `v*` tag pipeline stays the proof of the tag-job lines (item 52 point 17), as v40. **Next-release checklist**: 37 numbers carried, none new; item 53 point 1 extended for T940's stricter entry check (section 6.2). **Dates**: as v40, today 2026-12-07 (section 6.3). **User actions**: as v40, plus an open choice on further batch AC rounds (section 7).

Arithmetic, from the v40 totals:

| Status | v40 | leaves | enters | v41 |
|---|---:|---|---|---:|
| fixed | 681 | | + 2 from tracked-LOW (SEC-T938-01, -02), + 3 new (SEC-T941-01 to -03) | **686** |
| accepted | 47 | | | **47** |
| obsolete | 16 | | | **16** |
| open | 1 | | | **1** |
| tracked-LOW | 70 | - 2 fixed | + 5 new (SEC-T943-01 to -05) | **73** |
| **all** | **815** | | + 8 new ids | **823** |

Check: 686 + 47 + 16 + 1 + 73 = 823. Open or tracked: 73 + 1 = 74, the size of section 5.

### 1.1 Ids by v40 status and status now

| v40 status | ids | now fixed | now accepted | now obsolete | now open | now tracked-LOW |
|---|---:|---:|---:|---:|---:|---:|
| open | 1 | 0 | 0 | 0 | 1 | 0 |
| tracked-LOW | 70 | 2 | 0 | 0 | 0 | 68 |
| accepted | 47 | 0 | 47 | 0 | 0 | 0 |
| fixed | 681 | 681 | 0 | 0 | 0 | 0 |
| obsolete | 16 | 0 | 0 | 16 | 0 | 0 |
| **all v40 ids** | **815** | **683** | **47** | **16** | **1** | **68** |
| new in v41 | 8 | 3 | 0 | 0 | 0 | 5 |
| **all v41 ids** | **823** | **686** | **47** | **16** | **1** | **73** |

### 1.2 New ids by source and final status

| Source | new | fixed | tracked-LOW |
|---|---:|---:|---:|
| `security-review-t941-batch-ac-v1.md` § 2: SEC-T941-01, -02, -03 | 3 | 3 (by T942, T943 § 1) | 0 |
| `security-review-t943-batch-ac-round-2-v1.md` § 2: SEC-T943-01 to -05 | 5 | 0 | 5 |
| **All new** | **8** | **3** | **5** |

**Ids minted in the range beyond the reviews' lists: none.** A search of the 785 lines added in `92d0339b..006ff0b9` (`git diff -U0`) for every token of the form `<LETTERS>-T<number>-<suffix>` or `<LETTERS>-<digits>` (which covers `ADR-<digits>`) finds **12 distinct literal tokens**, set against the text of registers v1 to v40 (word match; 40 files).

- **In no register (8)**: SEC-T941-01, -02, -03 and SEC-T943-01 to -05, the eight new ids (section 3).
- **In earlier registers (4)**: SEC-T938-01, SEC-T938-02 (the two that change status, section 2.2); SEC-T780-03 (fixed at v40; named as text in T943 § 5, "as noted for SEC-T780-03", no change); `ADR-014` (a decision, not a debt id).

**Duplicates: none.** SEC-T941-01 to -03 are residues of SEC-T938-02's fix area (the notice-body source scan) and SEC-T943-01 to -05 residues of SEC-T941-01 to -03's fixes; each names a different bypass form, none restates its parent (the v33 and v40 handling of residues). SEC-T943-05 and SEC-T941-01 both "existed before" the round that found them (the reviewers say so); that does not make them duplicates of an earlier id: no register before v41 names the `#` cut or the whole-line `echo` exemption (read here: the token search above, and a word search of v1 to v40 for `echo exemption` and `split("#"`, no match).

### 1.3 SEC-T881-02: unchanged

No source in the range changes it (the user, 2026-11-21: "Keep the lock (Recommended)"; it waits for item 17 of § 6.2, the next full regeneration). It stays tracked-LOW in X. This agrees with the plan.

### 1.4 My rulings

**SEC-T941-01 to -03: `fixed`, minted and fixed in the same range** (the v15 precedent, SEC-T796-01). T941 minted them, T942 `b6efe697` fixed them, T943 § 1 rules each fixed with evidence and finds no weakening; the orchestrator's addendum confirms from the diff that every removed assertion has an equal or stricter replacement. SEC-T941-03 is fixed "to the remediation in T941"; what remains of it is a separate finding, SEC-T943-04 (the reviewer's split), so SEC-T941-03 is not carried as partly fixed.

**T943 § 5 verification limits: no id.** The `printable`/`ascii_printable` helpers outside `NOTICE_FUNCTIONS`, and indirect `.gem` + `ini` names, are stated as limits of the scan, not findings; the reviewer gave no grade and the runtime snapshot tests remain the control (the v37 § 1.4 precedent: no id without a reviewer's finding or a control effect).

**Batch AC continues** (section 5). Its trigger changes: the five new ids all sit in `tests/functional/test_install_removed_platform_v11.py`'s scan helpers; see section 3 and the open choice in section 7.

## 2. v40 ids re-checked

Every v40 `open`, `tracked-LOW` and `accepted` id (118) is covered: the changed ones have a row here, the rest are unchanged and carried. The v40 `fixed` and `obsolete` ids stay as v40 records them.

### 2.1 v40 `open` (1)

**Unchanged (1)**: K-20 (batch U, A-7). No source in the range records a live client check.

### 2.2 v40 `tracked-LOW` (70)

Basis: the plan-217 Outcome, the T940 and T941 ledger rows and the T941 review with its addendum. Plan-219 § Facts: !745 (develop `b4e3fa76`, pinned `b772baf6`; clean suite 3055 OK, skipped=25; pipelines green). Taken as given, not re-run here.

**Changed to fixed (2).** Evidence is T941 § 1; file:line are the reviewer's.

| Id | v40 batch | now | Evidence |
|---|---|---|---|
| SEC-T938-01 | AC | **fixed** (T940 `21def5ea`; T941) | `scripts/authoring-only-paths.py`: an entry with a `.` or `..` component is refused, and an entry with **any** component equal to a kept name is refused (`any(part in kept for part in parts)`; read here in the range diff), matching rsync's `--exclude=<name>` at any depth. Tests: `test_install_command_audience.py:449-478` (`commands/copilot-instructions.md` refused; `commands/.` and `commands/./plan.md` refused; every shipped manifest passes with the installer's real `*_LOCAL_PATHS`, parsed from `install.sh`) |
| SEC-T938-02 | AC | **fixed** (T940 `b33bbeba`; T941) | `WRITE_OR_DELETE` adds `rmdir`, `unlink`, `truncate`, `dd`, `shred`, `install`, `chown` and a top-level `-delete\b`; mutation case 8 commands x 3 notice bodies = 24 subtests; the per-line check extracted unchanged into `_body_violation` (T941 and the addendum: same verdict on every line) |

**Unchanged (68 tracked-LOW)**: by batch: K 8, L 5, M 12, N 10, P 2 (SEC-T702-08, SEC-T925-01), Q 5, R 7, V 3, X 4 (SEC-T881-02, SEC-T932-03, SEC-T934-01, SEC-T934-02), Y 2, F 2, U 5 (U's sixth id is K-20, open), AB 3: 8 + 5 + 12 + 10 + 2 + 5 + 7 + 3 + 4 + 2 + 2 + 5 + 3 = 68 = the 70 of v40 less 2 fixed. The sizes of unchanged batches are carried from v40 and not recounted id by id.

### 2.3 v40 `accepted` (47)

**Unchanged (47)**, with their v40 qualifiers (as v40 § 2.3). No source in the range names any of them.

## 3. New ids

Grades are the reviewers' own (T941 § 2, T943 § 2), all SECURITY:LOW, OWASP A08 (verification strength of a source-scan heuristic; no defect in today's `install.sh`). Owner: devops-engineer (the reviewers'). Line numbers are the reviewers' and refer to `tests/functional/test_install_removed_platform_v11.py` unless stated.

| Id | Short description | Status | Remediation (the reviewer's) | Batch |
|---|---|---|---|---|
| SEC-T941-01 | The `echo` exemption covered the whole line, so `\| tee`, `&& rm`, `$(…)` or backticks after `echo` passed the scan (existed before T940) | **fixed** (T942 `b6efe697`; T943 § 1: only `ECHO_MESSAGE.fullmatch`, a plain message to `>&2`, is exempt; 8 mutation cases) | - | (AC, closed in the range) |
| SEC-T941-02 | The Gemini name scan kept the old, shorter command list | **fixed** (T942; T943 § 1: `_gemini_line_violations` uses the shared `WRITE_OR_DELETE`; 6 mutation lines) | - | (AC, closed in the range) |
| SEC-T941-03 | The scan was a denylist; Python-level writes and some shell tools were not on it | **fixed** (T942; T943 § 1: `_reader_violations` asserts the read-only reader, 18 mutation forms; shell lines on an allowlist `SHELL_COMMANDS`, denylist kept). Residue: SEC-T943-04 | - | (AC, closed in the range) |
| SEC-T943-01 | `_command_words` (`:667`) does not split on a single `&`, so `test -d "$dir" & perl -pi …` passes the allowlist | **tracked-LOW** (new) | Split on `&` too (or refuse any `&` not part of `&&` on non-echo lines); add the line to the mutation case | AC |
| SEC-T943-02 | The scan is line by line and assumes each line starts outside any quote; three lines with an unbalanced `'` hide a command inside an accepted `echo` line | **tracked-LOW** (new) | Refuse unbalanced quotes on non-echo body lines, or tokenize the whole body once with `shlex`; add the three lines to the mutation case | AC |
| SEC-T943-03 | Substitution is refused only as literal text; `$'\x24(…)'` with `${x@P}` or an arithmetic subscript in `[[ -eq ]]` runs code (bash semantics, not run) | **tracked-LOW** (new) | On non-echo lines refuse `$'`, any `${…}` other than `${name}`, and arithmetic comparisons in `[[`; add the two pairs to the mutation case | AC |
| SEC-T943-04 | The Python reader check (`PYTHON_WRITE`, `_reader_violations`) is still a denylist: `io.open`, `Path.open("w")`, `os.renames`, `os.system`, `subprocess.Popen`, `exec`, `getattr(os, "remove")` pass | **tracked-LOW** (new) | Assert the reader's 17 lines by exact text, or an `ast` allowlist of the calls used today | AC |
| SEC-T943-05 | The Gemini scan cuts each line at the first `#` (`:648`), so `x="#"; rm -rf "$TARGET/.gemini"` passes (existed before T942) | **tracked-LOW** (new) | Strip only a real comment (a `#` at line start or after whitespace, outside quotes, not `${#`), or scan the full line; add the line to the mutation case | AC |

**Why AC, not a new letter.** All five are residues of the batch AC fixes on the same surface (the installer's notice-body and `.gemini` source scans), owner devops-engineer, as for SEC-T938-01/-02. **Scope** (updated): installer source-scan tests. **Trigger** (my suggestion): the next edit of the scan helpers in `tests/functional/test_install_removed_platform_v11.py` or of `scripts/install.sh`'s notice functions or `.gemini` lines; or the user's ruling in section 7. None is a release condition. T943 orders them SEC-T943-01, -04, then -02 and -03, then -05.

## 4. Decisions since v40

### 4.1 The user's (words verbatim as recorded)

| Date | Words | What the source records | Source |
|---|---|---|---|
| 2026-12-07 | "Checv40 go" | Register v40 (plan-216; read by the orchestrator as "v40 go") | plan-216 § User request |
| 2026-12-07 | "AC go" | Batch AC (plan-217: T940, T941) | plan-217 § User request |
| 2026-12-07 | "second batch AC round" | Batch AC round 2 (plan-218: T942, T943), after the orchestrator recommended "a second batch AC round (I'd start with SEC-T941-02, a one-line fix)" | plan-218 § User request |
| 2026-12-07 | "v41 go" | This register | plan-219 § User request |

I did not verify the words beyond those records. **No risk was accepted in the range**, by the user or by an agent. The user has **not** ruled on the orchestrator's recommendation to stop further batch AC scan rounds (section 7).

### 4.2 The orchestrator's rulings, and mine

| Item | Decision | By | Source |
|---|---|---|---|
| SEC-T938-01, -02 fixed | T940; T941 CONDITIONAL_PASS, C1 met | T941 and addendum | plan-217 § Outcome |
| SEC-T941-01 to -03 tracked-LOW, then fixed | T941 minted; T942 fixed; T943 CONDITIONAL_PASS, C1 met | T941, T943 and addenda | plan-217, plan-218 § Outcome |
| SEC-T941-01 to -03 status `fixed` in one register (not tracked-LOW then fixed) | Minted and fixed in the same range (v15 precedent) | **mine** | section 1.4 |
| SEC-T943-01 to -05 tracked LOW | As the reviewer asks | T943 | section 3 |
| Their batch: AC continues | Same surface and owner | **mine** (suggestion) | section 3 |
| T943 § 5 limits: no id | Not graded findings | **mine** | section 1.4 |
| Item 53 point 1 extended for T940's stricter check | One sentence; no new item | **mine** | section 6.2 |
| Recommendation to stop further batch AC scan rounds | **Open choice for the user, not a decision** | the orchestrator (recommendation only) | plan-219 § Facts; section 7 |
| Merges, pipelines, suite counts, ledger, runtime proof | As plan-219 § Facts | the orchestrator's record | section 8 |

### 4.3 Differences on the record

- **Against the orchestrator's expected delta: none in ids or counts.** 823 ids, fixed 686, accepted 47, obsolete 16, open 1, tracked-LOW 73, section 5 of 74, batch AC holding the five SEC-T943 ids; I derive the same from v40 and the sources (sections 1, 1.2, 2.2, 3).
- **"Batch AC is test-only" (plan-219 § Task Decomposition, § 6.2): not quite.** Round 2 (T942) is test-only (`scripts/install.sh` unchanged, T943 header). Round 1 (T940 `21def5ea`) changed `scripts/authoring-only-paths.py`, which `install.sh` runs before the first write (read here: `git diff 92d0339b..006ff0b9 -- scripts/authoring-only-paths.py`, 9 lines added, 5 removed). The installer now also refuses a manifest entry with a `.` component or with a kept name at any component. Generated manifests pass (T941: the shipped-manifest test); a hand-built manifest might not. I extend item 53 point 1 rather than add an item (section 6.2). No count changes.
- **Skipped-test counts.** The plan-217 and plan-218 Outcomes report the developers' suites with skipped=24 (an active row then); plan-219 § Facts reports the pinned closeouts with skipped=25. Consistent with the v40 reading (one test skips only on an empty queue); not re-run here.
- **Ledger.** Plan-219 § Facts: "0 active, 738 completed before T944". Read here: 738 `| T` rows in `docs/tasks/completed-tasks.md` and one in `active-tasks.md` (T944).

## 5. Open items by LOW batch

Carried from v40 § 5; **AC changes**; all other rows unchanged.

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
| X | The CI pin tests, the git fetch environment and the clone's CA file | SEC-T881-02, SEC-T932-03, SEC-T934-01, SEC-T934-02 | 4 | devops-engineer | as v39 |
| Y | Shipped text and records | SEC-T904-01, SEC-T904-03 | 2 | as v37 | as v37 |
| F | PoC scanner | SEC-011, SEC-T674-06 | 2 | as v37 | as v37 |
| U | Live checks and user | as v37 § 5 | 6 | as v37 | as v37 (K-20) |
| AB | Opencode permission, third round | SEC-T856-02, SEC-T867-03, TL-T876-02 | 3 | as v37 | as v37 |
| **AC** | **Installer source-scan tests (third round, if the user wants one)** | Left (fixed): SEC-T938-01, SEC-T938-02; minted and fixed in the range: SEC-T941-01 to -03. **New:** SEC-T943-01, -02, -03, -04, -05 | **5** | devops-engineer | section 3; section 7 |

Total 8 + 5 + 12 + 10 + 2 + 5 + 7 + 3 + 4 + 2 + 2 + 6 + 3 + 5 = **74** = 73 tracked-LOW + 1 open (K-20). Against v40's 71: AC minus 2 fixed, plus 5 new = 71 - 2 + 5 = 74. The fixed ids are in no batch. **No open item carries a grade above LOW** on any scale; K-20 and TD-T808-01 have no reviewer's grade. No MEDIUM or higher finding arose in the range.

**Rows changed against v40: AC.**

## 6. Accepted risks, next release and dates

### 6.1 Accepted risks

As v40 § 6.1, unchanged: **SEC-T660-01 and SEC-T665-01 are accepted by the user for v12.0.0 only** ("Accept for v12.0.0 (Recommended)", 2026-11-19), after T871 (ADR-016); review **2027-01-28** (ADR-015); each returns at the next release that ships it, to be fixed or accepted again (item 43). TD-T697-07 stays accepted, not release-shipped, ending **2027-01-29**. **SEC-T922-03** stays accepted LOW residue with v37's reopen condition; no source in the range meets it. No risk was accepted in the range.

### 6.2 Next release checklist (the release after v12.0.0)

v40 § 6.2 stands with its numbers and text (37 numbers; item 8 open; item 17 as amended in v29 and v31; item 52 with 17 points, point 17 as extended in v39; item 53 with six points). Changes:

- **Item 53, point 1, extended** (T940, SEC-T938-01): the install also stops with exit 1, writing nothing, when a manifest entry has a `.` component or has any path component equal to a name the installer keeps (previously only the first component was compared and `.` passed). Generated manifests are not affected (T941's shipped-manifest test); forks and hand-built `implementation/` trees may be. Fix: `make sync`.
- **No new item.** Round 2 (T942) changes tests only; no other behaviour change in the range.
- **Item 52, point 17: unchanged** (as v40). No tag pipeline ran in the range. **Item 8** stays open. All other items: as v40.
- The batch AC debt is not a release condition.

Count: **37 numbers**, none new; item 52 has 17 points, item 53 six.

### 6.3 Dates

As v40 § 6.3; today is 2026-12-07.

- **Passed**: as v40.
- **Future**: **2027-01-28** GitLab token renewal and the SEC-T660-01 / SEC-T665-01 review; **2027-01-29** end of TD-T697-07; **2027-03-20** `test_ci_hash_pins.py` fails (`ci_images_reviewed_on: 2026-11-19` at `.gitlab-ci.yml` line 25, read here; `.gitlab-ci.yml` unchanged by the range), 2027-03-19 the last passing day; **2027-11-30** the `WIKI_TOKEN` expires (renew before then with the same role, Planner, as `docs/wiki/README.md` documents).

## 7. User actions

v40 § 7 stands, with these changes:

- **Done**: the user's "AC go" (plan-217), "second batch AC round" (plan-218) and "v41 go" for this register (section 4.1). Nothing else was asked of the user in the range.
- **SEC-T881-02 on hold** (the user, 2026-11-21: "Keep the lock (Recommended)").
- **Optional: the scratch-project test job** (A-21), **K-20 / A-7** (the one-time live client checks, open), **the CI/CD variable check** (SEC-T751-05; item 52 point 7), the runner patching rule (item 44) and removing `/tmp/evidence-run`: as v40.

**Questions the user may rule on (not decided here):**

1. **Further batch AC scan rounds (new).** The orchestrator recommends (2026-12-07, plan-219 § Facts) stopping further source-scan rounds on batch AC: each round has closed its ids and found new, narrower bypass forms of a heuristic (2 ids, then 3, then 5), and the runtime snapshot and FIFO tests are the real control. **The user has not ruled.** The options as I read them: (a) stop, and leave SEC-T943-01 to -05 tracked-LOW in AC under the policy "Track LOW items as debt, stop chasing (Recommended)" (2026-10-23), worked only when their trigger (section 3) fires; or (b) a third round, at least the two cheap and strongest fixes T943 ranks first (SEC-T943-01, a one-alternative split; SEC-T943-04, exact-text comparison of the 17-line reader, which turns the last denylist into an allowlist). No count in this register depends on the choice.
2. **SEC-T932-03's route** (carried from v39): record as residue (T932 option a), or a pinned third hook line after observing the clone's CA file on all three runners (option b, needs a runtime proof on each).
3. **SEC-T702-09's record** (carried from v37 § 7): the register records it fixed at v22; plan-204 and the v11.0.0 release document record it as the open shipped MEDIUM. Not decided here; no count depends on it.

## 8. Method, limits and validation

- **Carried statuses**: v40's rows and lists, plus the sources in Based on. Plan-219 § Facts and the plan-217/-218 Outcomes are the only sources for the merges (!744, !745, !746), the pinned shas, the suite counts and the pipelines. No network call was made; no job log was read.
- **The search for changes**: every id-like token was extracted from the 785 lines added in `92d0339b..006ff0b9` and set against the text of registers v1 to v40 (word match); the result is section 1.2 (12 distinct tokens; 8 in no register, the eight new ids; 3 debt ids and `ADR-014` in earlier registers).
- **Status reads**: v40 § 3 and § 5 for SEC-T938-01/-02 (tracked-LOW in AC); T941 § 1 and T943 § 1 with their addenda for the rulings; the range diff of `scripts/authoring-only-paths.py`; `.gitlab-ci.yml` line 25 for the image review date; the ledgers for the counts.
- **Counting**: 8 ids new (3 by T941, 5 by T943); no duplicate; 3 fixed in the range, 5 tracked-LOW; 2 status changes into `fixed` from tracked-LOW. Section 5 has 74 ids; the sizes of unchanged batches are v40's, not recounted id by id.
- **Still unverified**:
  - Carried from v40 § 8.
  - The suite and mutation results of T940 and T942 (agent-reported); T941 and T943 ran no test, mutation or bash (their § Method); the orchestrator's addenda record the diff reads and the clean suites (3055 and 3060 OK, skipped=25).
  - The bash behaviour behind SEC-T943-01 to -03 (from bash semantics, per T943 § 5).
  - The runtime behaviour of the tag jobs (item 52, points 1 to 17); no tag pipeline ran in the range.
  - The batch membership behind "as v37 § 5" for the unchanged batches.
- **Not run here**: the suite, the pipelines, the mutations.
- **Validators run before commit**: `python3 docs/tasks/validate-tasks.py`, `timeout 300 python3 -m unittest tests.functional.test_link_integrity`, `python3 -m unittest discover -s tests -p 'test_team_health*.py'` (exit codes in the T944 report).

## 9. Review mode and references

- Read-only review; no source modified. Reviewed by: Tech Lead.
- Inputs:
  - `tracked-debt-register-v40.md`; registers v1 to v40 (the token search, by grep); `-v15.md` (precedent); `plan-219-tracked-debt-register-v41.md`; `plan-217-batch-ac.md` and `plan-218-batch-ac-round-2.md` (User request, Outcome); `security-review-t941-batch-ac-v1.md` and `security-review-t943-batch-ac-round-2-v1.md` (§ 1 to § 3, verdicts, addenda; T943 § 5); the T940 to T943 rows of `completed-tasks.md`;
  - `git diff --shortstat`, `--name-only` and `-U0` of `92d0339b..006ff0b9`; `git diff 92d0339b..006ff0b9 -- scripts/authoring-only-paths.py`; `.gitlab-ci.yml` line 25 (read here).
- Decision IDs: ADR-011, ADR-014, ADR-015, ADR-016.
