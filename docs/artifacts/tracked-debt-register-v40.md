# Artifact: tracked-debt-register-v40.md

> Immutable once produced; revisions bump `<N>`.

Based on: `docs/artifacts/tracked-debt-register-v39.md` (813 ids; v39 and earlier stay the record for the text of every id that did not change, and for every id that was `fixed` or `obsolete` there; its § 5 and § 6 are carried by reference where this register says "as v39"); `docs/plans/plan-216-tracked-debt-register-v40.md` (§ User request, § Facts since v39, § The orchestrator's expected delta, § Task Decomposition) and `docs/tasks/task-T939.md`; `docs/plans/plan-215-batch-i.md` (§ User request, § The 25 ids, § Outcome; T936, T937, T938); `docs/artifacts/security-review-t938-batch-i-v1.md` (T938, with the orchestrator's addendum; § 1, § 2, § 3, § 4); the T935 to T938 rows of `docs/tasks/completed-tasks.md`; the batch I lists of `tracked-debt-register-v12.md`, `-v14.md`, `-v17.md` to `-v20.md`, `-v22.md`, `-v23.md`, `-v28.md`; the precedents `tracked-debt-register-v12.md` (an ended letter is not reused), `-v17.md` and `-v26.md` (a dismissed or no-longer-applying item is `obsolete`), `-v37.md` § 1.4 (no id for a wording point without a control effect) and `-v39.md` (SEC-T918-05, a non-finding, `obsolete`). Requirements and architecture artifacts: none apply (a debt register). Decision IDs referenced: ADR-011, ADR-014 (D4.4, via T938's ruling on TL-T780-03), ADR-015, ADR-016 (carried in section 6.1; no decision in the range).

## Metadata

- **Producer**: tech-lead (read-only on source; the only file written in the repository is this artifact). **Task**: T939 (plan-216). **Date**: 2026-12-07.
- **Tree read**: branch `agent/tech-lead/T939` (develop `57f76788` plus the plan-216 and T939 commit `9524afaf`). The range for "lines added since v39" is `7d5e53a3..57f76788`: 27 files, 1823 lines added and 176 removed (read here: `git diff --shortstat`, `--name-only`). Code files in the range: `implementation/runtime/memory/context_retriever.py`, `.../context_retriever_mcp_server/server.py`, `implementation/scripts/sync.mjs`, `scripts/authoring-only-paths.py` (new), `scripts/install.sh`, `scripts/merge-mcp-json.py`, and 13 test files under `tests/functional/` (`test_context_retriever.py`, `test_context_retriever_mcp_server.py`, `test_github_removal_notes.py`, `test_install_command_audience.py`, `test_install_removed_platform_v11.py`, `test_install_robustness.py`, `test_mcp_agent_denials.py`, `test_mcp_tool_name_mapping.py`, `test_memory_indexing_pipeline.py`, `test_merge_mcp_json_guards.py`, `test_sync_inline_array.py`, `test_sync_symlink_hop_limit.py`); docs: register v39, plans 214 and 215, the T938 review, the completed-tasks ledger and the briefs of T935 to T938. No change to `.gitlab-ci.yml`, `docs/releases/`, `docs/wiki/`, `tests/golden/` or any generated mirror (read here: `git diff --name-only`). The range starts before v39's own merge, so v39 and plan-214 are among the added lines.
- **Review mode**: read-only. "Unchanged" means no source in the range names the id with a change of status, checked by searching the added lines for every id-like token (section 1.2). "Read here" means a grep, line read or `git` query on this tree. Anything not traced is **(unverified)**.
- **Not opened**: `tests/golden/held-out/`, any `.env*` or credential file, any token file, the user's secret stores and settings files, the CWSO repository, any GitLab job log. No network call was made. No credential, token value or network address is written here.
- **Policy** (unchanged, the user 2026-10-23): "Track LOW items as debt, stop chasing (Recommended)". Status vocabulary, id prefixes and what counts as a debt id: as in v5 and v26.
- **Batch letters**: **I ends** (its 25 ids: 24 fixed, 1 obsolete; the letter is not reused, the v12 precedent). **AC is new** (my suggestion): SEC-T938-01 and SEC-T938-02, owner devops-engineer. No other batch changes.

## 1. Summary

v40 holds **815 ids**: the 813 of v39 and **2 new** (SEC-T938-01, SEC-T938-02 from T938). After v40: **681 fixed**, **47 accepted**, **16 obsolete**, **1 open**, **70 tracked-LOW**.

- **Open above LOW: nothing.** T938 found 0 CRITICAL, 0 HIGH, 0 MEDIUM; its condition C1 (the only path to a MEDIUM, "if (a) is missing") is closed by the orchestrator's addendum. The one open id is K-20 (live checks, the user; no grade). TD-T808-01 has no reviewer's grade (the orchestrator's id, called LOW); TD-T888-01, the other one, is now fixed. SEC-T660-01 and SEC-T665-01 stay **accepted MEDIUM for v12.0.0 only** (accepted, not open). TD-T697-07 (MEDIUM) stays accepted, not release-shipped, ending 2027-01-29.
- **Fixed since v39, from tracked-LOW (24)**: all of batch I except TL-T753-06 (section 2.2).
- **Obsolete since v39, from tracked-LOW (1)**: TL-T753-06, ruled "no reader" (section 1.4).
- **New, tracked-LOW (2)**: SEC-T938-01, SEC-T938-02, batch AC (section 3).
- **Unchanged**: SEC-T881-02 stays tracked-LOW in X on hold ("Keep the lock (Recommended)", 2026-11-21).
- **Runtime proof**: the `GIT_SSL_*`/`sslVerify` check ran green on develop pipeline 3161076519 (done); the first `v*` tag pipeline stays the proof of the tag-job lines (item 52 point 17). **Next-release checklist**: 36 numbers carried, **1 new** (item 53: the six batch I migration notes, section 6.2). **Dates**: as v39, today 2026-12-07 (section 6.3). **User actions**: as v39; SEC-T881-02 on hold (section 7).

Arithmetic, from the v39 totals:

| Status | v39 | leaves | enters | v40 |
|---|---:|---|---|---:|
| fixed | 657 | | + 24 from tracked-LOW (batch I less TL-T753-06) | **681** |
| accepted | 47 | | | **47** |
| obsolete | 15 | | + 1 from tracked-LOW (TL-T753-06) | **16** |
| open | 1 | | | **1** |
| tracked-LOW | 93 | - 24 fixed, - 1 obsolete | + 2 new (SEC-T938-01, SEC-T938-02) | **70** |
| **all** | **813** | | + 2 new ids | **815** |

Check: 681 + 47 + 16 + 1 + 70 = 815. Open or tracked: 70 + 1 = 71, the size of section 5.

### 1.1 Ids by v39 status and status now

| v39 status | ids | now fixed | now accepted | now obsolete | now open | now tracked-LOW |
|---|---:|---:|---:|---:|---:|---:|
| open | 1 | 0 | 0 | 0 | 1 | 0 |
| tracked-LOW | 93 | 24 | 0 | 1 | 0 | 68 |
| accepted | 47 | 0 | 47 | 0 | 0 | 0 |
| fixed | 657 | 657 | 0 | 0 | 0 | 0 |
| obsolete | 15 | 0 | 0 | 15 | 0 | 0 |
| **all v39 ids** | **813** | **681** | **47** | **16** | **1** | **68** |
| new in v40 | 2 | 0 | 0 | 0 | 0 | 2 |
| **all v40 ids** | **815** | **681** | **47** | **16** | **1** | **70** |

### 1.2 New ids by source and final status

| Source | new | fixed | tracked-LOW |
|---|---:|---:|---:|
| `security-review-t938-batch-i-v1.md` § 2: SEC-T938-01, SEC-T938-02 | 2 | 0 | 2 |
| **All new** | **2** | **0** | **2** |

**Ids minted in the range beyond the review's list: none.** A search of the 1823 lines added in `7d5e53a3..57f76788` (`git diff -U0`) for every token of the form `<LETTERS>-T<number>-<suffix>` or `<LETTERS>-<digits>` (which covers `ADR-<digits>`) finds **102 distinct literal tokens**, set against the text of registers v1 to v39 (word match).

- **In no register (2)**: SEC-T938-01 and SEC-T938-02, the two new ids (section 3).
- **In earlier registers (100)**: 85 debt ids and 15 tokens that are not debt ids. The 15: `ADR-010`, `ADR-011`, `ADR-013`, `ADR-014`, `ADR-015`, `ADR-016` (decisions), `A-4`, `A-7`, `A-21` (user actions), `B-T928-01` (T928's blocker label), `L-8` (inside "T638-L-8"), `O-1`, `O-3` (observation labels), `SEC-T928-08` ("not used" in T928 v3) and `UTF-8`. Of the 85 debt ids, the 25 of batch I change status (section 2.2); the other 60 are references in v39's own text, plan-214/-215, the briefs, comments or test text with no status change (among them SEC-T881-02, SEC-T932-01 to -03, SEC-T934-01, -02, SEC-T918-01 to -05, SEC-T920-01, -03, -04, SEC-T922-01, -03, SEC-T925-01, -03, SEC-T928-01, -05, SEC-T756-01, -02, SEC-T702-07 to -09, SEC-T660-01, SEC-T665-01, TD-T697-07, TD-T808-01, TD-T923-02, TD-T929-01, K-20, and the batch I history ids TD-T774-01, QA-T818-03, SEC-T829-01, SEC-T832-01, TD-T849-01, all fixed in earlier registers).

**Duplicates: none.** SEC-T938-01 is a narrower residue of SEC-T725-02 (fixed): it names one comparison the fix did not make (any path component against the kept names) and a `.` component. SEC-T938-02 is a residue of SEC-T780-03 (fixed): the scan's command list. Neither restates its parent; each keeps its own id (the v33 precedent, an item gains a point; the v39 handling of SEC-T934-01 and -02).

### 1.3 SEC-T881-02: unchanged

No source in the range changes it (the user, 2026-11-21: "Keep the lock (Recommended)"; it waits for item 17 of § 6.2, the next full regeneration). It stays tracked-LOW in X. This agrees with the plan.

### 1.4 My rulings

**TL-T753-06: obsolete (no defect remains), not fixed.** The condition is unchanged: a target's `.generated-manifest.json` still lists the withheld command in `files`. T936 ruled, and T938 § 1 accepts with evidence, that nothing reads `files` from a target (`install.sh` reads only the source-side manifest and a removed platform's `"platform"`; `context_retriever.py` reads only `platform`; `sync.mjs` writes it). v12 already recorded "No reader of `files` found (audit)". Register precedent: an item whose finding names no defect that remains is `obsolete` (v26 § 2, TL-T869-02 and TL-T876-03; v39, SEC-T918-05, a non-finding). It is not `fixed`, because no change was made, and not `accepted`, because no one accepted a risk. **Reopen condition** (T938): any future reader of a target's `files` must subtract `authoringOnly`; such a reader without that subtraction reopens the finding under a new id.

**TL-T780-04, TL-T773-02, TL-T773-03, TL-T780-05: fixed.** T938 left them "not verified (nit)"; the orchestrator's addendum locates each (TL-T780-04: the 146-character `denyTools` comment re-wrapped in `c43943be`; TL-T773-02: `test_kept_literal_and_literal_path_notes`, read here at `tests/functional/test_merge_mcp_json_guards.py:138`; TL-T773-03 and TL-T780-05: `69b26878`, read here: it touches `sync.mjs`, `test_github_removal_notes.py` and `test_merge_mcp_json_guards.py`). I accept the addendum.

**The new 160-character comment line at `sync.mjs:1247`: no id** (the v37 § 1.4 precedent: no wording point without a control effect gets an id; no rule enforces a width). The orchestrator's addendum says the same.

**SEC-T722-04: fixed, from tracked-LOW (not from "partly fixed").** Read here: no register records it as partly fixed; v12 § 2 says "A note, not a fix" and keeps it tracked-LOW in I, and no register after v14 names it (the T797 redaction recorded in v15 is SEC-T796-01's fix and does not name SEC-T722-04). T938 rules both halves done: the redaction by T797/T831/T834/T835 and the new one-line `RemoteResolutionError` exit in `server.py`'s `main()`.

**SEC-T722-02: fixed, with the musl CI change.** `94a81fee` accepts either outcome for the 40-link chain (followed to its end, or refused fail-closed with ELOOP by `fs.realpath`) but never a refusal by the hand-hop bound; the 41-link refusal test is unchanged; T938 accepts the 41-hop bound as an equivalent mutant kept as a defensive limit. The plan-215 Outcome rules that SEC-T722-02 stays fixed; I agree. musl's own link limit is not stated (unverified).

**Batch AC for SEC-T938-01 and -02** (section 3).

## 2. v39 ids re-checked

Every v39 `open`, `tracked-LOW` and `accepted` id (141) is covered: the changed ones have a row here, the rest are unchanged and carried. The v39 `fixed` and `obsolete` ids stay as v39 records them.

### 2.1 v39 `open` (1)

**Unchanged (1)**: K-20 (batch U, A-7). No source in the range records a live client check.

### 2.2 v39 `tracked-LOW` (93)

Basis: the plan-215 Outcome, the T936 to T938 ledger rows and the T938 review with its addendum. Plan-216 § Facts: !742 (develop `246282f4`, register v39), !743 (develop `57f76788`, pinned `219ce854`; clean suite 3051 OK, skipped=25; pipelines 3161465381 and 3161465360 green). Taken as given, not re-run here.

**Batch I membership (read here).** v39 carries I "as v37 § 5" (25). Traced: v14 § 5 lists 23 ids; v17 adds QA-T818-03 and TL-T819-04; v18 drops TD-T774-01 and QA-T818-03 (fixed) and adds SEC-T829-01, -02; v19 swaps those for SEC-T832-01, -02; v20 drops them and adds SEC-T835-03; v22 adds and v23 drops TD-T849-01; v28 adds TD-T888-01. Result: v14's 23 less TD-T774-01, plus TL-T819-04, SEC-T835-03, TD-T888-01 = **25**, the same 25 as plan-215 § The 25 ids and the expected delta. The v39 status of each is `tracked-LOW` in I (the last register naming each: v14 for 21 of them, v19 for TL-T819-04, v20 for SEC-T835-03, v34 for TL-T753-06 as text only, v39 for TD-T888-01).

**Changed to fixed (24).** Evidence is T938 § 1 (and the addendum for the four nits); file:line are the reviewer's.

| Id | v39 batch | now | Evidence |
|---|---|---|---|
| SEC-T725-02 | I | **fixed** (T936 `0bdc7372`; T938) | `scripts/authoring-only-paths.py` fails closed (exit 1, one `error:` line) on a missing manifest, missing `authoringOnly`/`files`, an entry not in `files`, outside the commands directory or under a kept name, and an `outputDir` mismatch; run for every selected platform before the first write, dry-run included. Residue: SEC-T938-01 |
| SEC-T762-05 | I | **fixed** (T938) | The timing condition: SEC-T725-02 done first in the batch and fixed |
| SEC-T725-01 | I | **fixed** (T936 `b46a7ca7`; T938) | `-ef` on the tree and the entry's directory (not per file; T938 accepts directory comparison as more precise). The contrived bind-mount residual stays as graded |
| SEC-T725-03 | I | **fixed** (refused, not documented; T936 `b46a7ca7`; T938) | `guard_authoring_marker` refuses a symlink at `implementation`, `implementation/registry` and `.../index.json` in every mode before the first write |
| SEC-T780-04 | I | **fixed** (T936 `697fd19e`; T938) | `manifest_declares_platform` opens with `O_NONBLOCK\|O_NOFOLLOW\|O_NOCTTY`, checks `S_ISREG` on the descriptor, reads at most 1 MiB |
| SEC-T780-07 | I | **fixed** (T936 `2d9b2d72`; T938) | `ascii_printable` on the raw argv echoes (unknown option, `--platform`) |
| SEC-T780-03 | I | **fixed** (T936 `697fd19e`; T938) | `TestNoticeBodiesNeverWrite` scans every notice body line for write/delete commands and redirections other than `>&2`. Residue: SEC-T938-02 |
| TL-T780-03 | I | **fixed** (T936 `697fd19e`; T938, within ADR-014 D4.4) | Shared `previous_install_detected`; each notice keeps its message and sidecar test |
| TL-T780-06 | I | **fixed** (T936 `697fd19e`; T938) | `run_in_own_group`: `start_new_session=True`, `killpg(SIGKILL)` on timeout |
| SEC-T722-01 | I | **fixed** (T937 `f1978c43`; T938) | `resolveLinkText` resolves component by component; `..` after a missing component refused |
| SEC-T722-02 | I | **fixed** (T937 `f1978c43`, `94a81fee`; T938) | `MAX_LINK_HOPS = 40`; 40 links pass or fail closed with ELOOP, 41 refused (section 1.4) |
| SEC-T722-03 | I | **fixed** (T937 `196a9446`; T938; C1 (a) closed by the addendum) | Unknown or case-variant MCP server tokens and object-form `tools` maps with an `mcp__` key refused, nothing written; tests `test_mcp_tool_name_mapping.py:362-388` (addendum) |
| SEC-T722-05 | I | **fixed** (T937 `f1978c43`; T938) | `assertMcpFilesPhysicallyInside` before the first write; the documented post-check race unchanged |
| TL-T819-04 | I | **fixed** (T937 `c43943be`; T938) | `validateArgPlaceholders` scans every string of a server entry, keys included |
| TL-T780-04 | I | **fixed** (T937 `c43943be`; addendum) | The 146-character comment re-wrapped (section 1.4) |
| TL-T773-02 | I | **fixed** (T937 `69b26878`; addendum) | Test renamed `test_kept_literal_and_literal_path_notes` (read here) |
| TL-T773-03 | I | **fixed** (T937 `69b26878`; addendum) | Rationale wording |
| TL-T773-04 | I | **fixed** (T937 `196a9446`; T938) | `sync.mjs` states that "selected" means `selectedFor` |
| TL-T780-05 | I | **fixed** (T937 `69b26878`; addendum) | Docstring |
| SEC-T724-01 | I | **fixed** (T937 `a33b7120`; T938) | `_ref_for` picks the reference form per wrapper; only the "differs" notice depends on it |
| TD-T724-01 | I | **fixed** (T937 `a33b7120`; T938) | `GENERATED_LITERALS` keyed by server and key; an edited value still reads as edited |
| SEC-T722-04 | I | **fixed** (T797/T831/T834/T835 redaction; T937 `216167c0` for `main()`; T938) | One-line exit 2 on `RemoteResolutionError`, no traceback (section 1.4) |
| SEC-T835-03 | I | **fixed** (T937 `216167c0`; T938) | git's `stderr` never decoded; a failed git call gives "could not resolve" |
| TD-T888-01 | I | **fixed** (T937 `b039d725`; T938) | `_scrubbed` removes both forms of the temp path; prefix forced to `t937-bob-`, so a missing scrub fails every run |

**Changed to obsolete (1).**

| Id | v39 batch | now | Evidence |
|---|---|---|---|
| TL-T753-06 | I | **obsolete** (no reader; T936 ruling, T938 accepts; my ruling on the status) | No code reads `files` from a target's manifest (T938 § 1). Reopen condition in section 1.4 |

**Unchanged (68 tracked-LOW)**: by batch: K 8, L 5, M 12, N 10, P 2 (SEC-T702-08, SEC-T925-01), Q 5, R 7, V 3, X 4 (SEC-T881-02, SEC-T932-03, SEC-T934-01, SEC-T934-02), Y 2, F 2, U 5 (U's sixth id is K-20, open), AB 3: 8 + 5 + 12 + 10 + 2 + 5 + 7 + 3 + 4 + 2 + 2 + 5 + 3 = 68 = the 93 of v39 less 24 fixed and 1 obsolete. The sizes of unchanged batches are carried from v39 and not recounted id by id.

### 2.3 v39 `accepted` (47)

**Unchanged (47)**, with their v39 qualifiers: SEC-T660-01 and SEC-T665-01 accepted MEDIUM for v12.0.0 only (shipped; review 2027-01-28); TD-T697-07 (MEDIUM; not release-shipped; ends 2027-01-29); the 40 LOW or INFO ids listed in v13 § 2.3; TL-T773-01, TL-T780-01, TL-T780-07; SEC-T922-03 (accepted LOW residue; reopen condition in section 6.1). No source in the range names any of them with a change (TL-T773-01 and TL-T780-01 appear in the added lines as text only).

## 3. New ids

Grades are the reviewer's own (T938 v1 § 2). Owner: devops-engineer (the reviewer's). Line numbers are the reviewer's.

| Id | Grade | Short description | Status | Remediation | Batch |
|---|---|---|---|---|---|
| SEC-T938-01 | SECURITY:LOW (A04, defence in depth) | `scripts/authoring-only-paths.py:81` compares only the first path component with the kept names (`rel.split("/", 1)[0] in kept`), while rsync's `--exclude=<name>` (and the cp fallback) protects a kept name at any depth; and `SAFE` (`:28`) lets a `.` component through (`commands/.` aborts at `rm -f`, deleting nothing). Not reachable today: the commands extensions cannot form a kept name and the manifest comes from the trusted generator | **tracked-LOW** (new) | T938: refuse an entry when any component is a kept name, and refuse `.` components; add a unit case (`kept=("copilot-instructions.md",)`, entry `commands/copilot-instructions.md` in `files`, refused) | AC |
| SEC-T938-02 | SECURITY:LOW (A08, verification strength) | `tests/functional/test_install_removed_platform_v11.py:615` `WRITE_OR_DELETE` lacks `unlink`, `truncate`, `dd` (`of=`), `shred`, `install` and `find -delete`; a later edit writing through `$dir` with one of them would pass the source scan. A heuristic gap, not an installer gap (the redirection and `open(` checks and the snapshot tests remain) | **tracked-LOW** (new) | T938: extend the regex to `\b(rm\|rmdir\|unlink\|mv\|cp\|rsync\|mkdir\|tee\|touch\|truncate\|dd\|shred\|install\|chmod\|chown\|ln\|sed\|install_tree_into\|run)\b\|-delete\b`; add a mutation case injecting `unlink "$dir/x"` into a copy of a notice body | AC |

Plan-216 and plan-215's Outcome list `unlink`, `truncate`, `dd`, `install`, `find -delete` for SEC-T938-02; T938 § 2 also names `shred`. The review is the source; its list is used.

**Why AC, not I or X.** Both ids are residues of batch I fixes (SEC-T725-02, SEC-T780-03) on the installer surface, but I ends with this register and an ended letter is not reused (v12: "T and W are not reused"). X holds the CI pin tests and the git fetch environment, a different surface. A new letter keeps the installer residues together under the owner T938 names. **Scope**: installer, second round. **Trigger** (my suggestion): the next edit of `scripts/authoring-only-paths.py`, `scripts/install.sh`'s withholding or notice functions, or `tests/functional/test_install_removed_platform_v11.py`; at the latest the next change that adds a commands extension or a kept name able to collide (SEC-T938-01's reachability condition). Neither is a release condition.

## 4. Decisions since v39

### 4.1 The user's (words verbatim as recorded)

| Date | Words | What the source records | Source |
|---|---|---|---|
| 2026-12-06 | "X go, then v39" | The second round of batch X (plan-213) and register v39 (plan-214) | plan-213 § User decisions; plan-214 § User request |
| 2026-12-06 | "I go" | Batch I (plan-215: T936, T937, T938) | plan-215 § User request |
| 2026-12-07 | "Checv40 go" | This register (read by the orchestrator as "v40 go") | plan-216 § User request |

I did not verify the words beyond those records. **No risk was accepted in the range**, by the user or by an agent.

### 4.2 The orchestrator's rulings, and mine

| Item | Decision | By | Source |
|---|---|---|---|
| 24 batch I ids fixed | T936, T937; T938 CONDITIONAL_PASS, C1 closed | T938 v1 and addendum | plan-215 § Outcome |
| TL-T780-04, TL-T773-02, -03, TL-T780-05 fixed | Located by the addendum | the orchestrator; **I accept** | section 1.4 |
| TL-T753-06 "no reader" | Ruled by T936, accepted by T938 | T936, T938 | plan-215 § Outcome |
| TL-T753-06 status `obsolete` | Register precedent (v26, v39) | **mine** | section 1.4 |
| SEC-T722-02 stays fixed after `94a81fee` | The test accepts ELOOP from `fs.realpath`, never the hand-hop refusal | the orchestrator; **I agree** | plan-215 § Outcome |
| The 160-character comment at `sync.mjs:1247` | No id | the addendum; **I agree** (v37 § 1.4) | section 1.4 |
| SEC-T938-01, -02 tracked LOW | As the reviewer asks | T938 v1 | section 3 |
| Their batch: new letter AC | I ends; letters not reused | **mine** (suggestion) | section 3 |
| Batch I migration notes as one new item 53 | One number with six points (the item 52 form) | **mine** | section 6.2 |
| Merges, pipelines, suite counts, ledger, runtime proof | As plan-216 § Facts | the orchestrator's record | section 8 |

### 4.3 Differences on the record

- **Against the orchestrator's expected delta: none in ids or counts.** The delta (24 tracked-LOW to fixed, TL-T753-06 to obsolete or fixed, two new tracked-LOW) with TL-T753-06 ruled obsolete gives 815 ids, fixed 681, accepted 47, obsolete 16, open 1, tracked-LOW 70, section 5 of 71, from the v39 totals; I derive the same from v39 and the sources. Every id in the delta was `tracked-LOW` in I at v39 (section 2.2).
- **SEC-T722-04's v39 status**: plan-216 asks whether it "may already read partly fixed". It does not: no register records "partly fixed"; its v39 status is plain tracked-LOW (section 1.4). No count changes.
- **SEC-T938-02's command list**: plan-216 and plan-215 omit `shred`, which T938 § 2 names (section 3). No count changes.
- **Skipped-test counts.** Plan-215 § Outcome reports the clean-worktree suite at `684852bf` as "3051 OK, skipped=24 (three active rows)"; plan-216 § Facts reports the pinned `219ce854` as "3051 OK, skipped=25". Consistent with the active-row counts (three active rows at `684852bf`, as the Outcome says; none at the pinned closeout), assuming one test skips only on an empty queue; not re-run here.
- **Ledger.** Plan-216 § Facts: "0 active, 733 completed before T939". Read here: 733 `| T` rows in `docs/tasks/completed-tasks.md` and one in `active-tasks.md` (T939).

## 5. Open items by LOW batch

Carried from v39 § 5; **I ends**, **AC is new**; all other rows unchanged.

| Batch | Scope | Ids | Size | Owner | Trigger |
|---|---|---|---:|---|---|
| ~~I~~ | Installer and generator | **Ended.** Left (fixed, 24): SEC-T725-01 to -03, SEC-T762-05, SEC-T780-03, -04, -07, TL-T780-03 to -06, SEC-T722-01 to -05, TL-T819-04, TL-T773-02 to -04, SEC-T724-01, TD-T724-01, SEC-T835-03, TD-T888-01. Left (obsolete, 1): TL-T753-06 | 0 | - | - |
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
| **AC** | **Installer, second round (batch I residues)** | **new:** SEC-T938-01, SEC-T938-02 | **2** | devops-engineer | section 3 |

Total 8 + 5 + 12 + 10 + 2 + 5 + 7 + 3 + 4 + 2 + 2 + 6 + 3 + 2 = **71** = 70 tracked-LOW + 1 open (K-20). Against v39's 94: I minus 25 (24 fixed, 1 obsolete), AC plus 2 = 94 - 25 + 2 = 71. The fixed and obsolete ids are in no batch. **No open item carries a grade above LOW** on any scale; K-20 and TD-T808-01 have no reviewer's grade. No MEDIUM or higher finding arose in the range.

**Rows changed against v39: I (ended), AC (new).**

## 6. Accepted risks, next release and dates

### 6.1 Accepted risks

Carried from v39 § 6.1, unchanged: **SEC-T660-01 and SEC-T665-01 are accepted by the user for v12.0.0 only** ("Accept for v12.0.0 (Recommended)", 2026-11-19), after T871 (ADR-016); review **2027-01-28** (ADR-015); each returns at the next release that ships it, to be fixed or accepted again (item 43). TD-T697-07 stays accepted, not release-shipped, ending **2027-01-29**. **SEC-T922-03** stays accepted LOW residue with v37's reopen condition; no source in the range meets it. TL-T753-06 is not an accepted risk: it is obsolete with a reopen condition (section 1.4). No risk was accepted in the range.

### 6.2 Next release checklist (the release after v12.0.0)

v39 § 6.2 stands with its numbers and text (36 numbers; item 8 open; item 17 as amended in v29 and v31; item 52 with 17 points, point 17 as extended in v39). Changes:

- **Item 53 (new): the batch I migration notes** (T938 § 4; the next release document must carry each, or say why not):
  1. **Installer, every mode including `--dry-run`:** the install stops with exit 1, writing nothing, when a selected platform's generated `.generated-manifest.json` in the source tree is missing, has no `authoringOnly` or `files` key, holds an entry outside the commands directory or not in `files`, or when `platforms/<p>.json` does not name the tree as its `outputDir`. Previously read as "withhold nothing". Affects forks and hand-built `implementation/` trees. Fix: `make sync`.
  2. **Installer:** a symlink at `implementation`, `implementation/registry` or `implementation/registry/index.json` in the target is refused in every mode, `--projections-only` included (previously followed or ignored).
  3. **Installer:** when the target tree or its commands directory is the source's own directory (a bind mount), withholding skips with a `note:` instead of deleting from the source mirror.
  4. **Generator (authoring and forks):** `sync.mjs` stops before the first write on an agent MCP token for a server `servers.yaml` does not define (letter case included); an object-form `tools` map with an `mcp__` key; `{{` or `}}` in any `servers.yaml` string other than a whole `{{platformDir}}` item of `args`; an MCP config or sidecar physically outside ROOT or its `outputDir`; a symbolic link whose text has `..` after a missing component.
  5. **context-retriever MCP server:** with no derivable index directory at startup (no or unusable `origin` remote) it exits with code 2 and one stderr line instead of a traceback.
  6. **`merge-mcp-json.py` notices (no change to what is written):** a retired server entry whose reference form is not the one the generator writes for that client now gets the "differs" note; an unedited generated literal (for example `GITLAB_PERMISSION_MODE: modify`) no longer does.
- **Item 52, point 17: unchanged** (as v39). The first `v*` tag pipeline stays the runtime proof of the tag-job lines: the hook on the `release-gate` runner, `main-develop-drift-gate`'s `check-git-ca-pin.sh` under `run-allowlisted.py`, the `release` job's literal `--expected-host gitlab.com`, and `refuse_url_specific_tls_keys` with `config --list -z` in `publish-release.py`. No tag pipeline ran in the range.
- **Runtime proof of the branch jobs (not a checklist item): done.** The T933 `GIT_SSL_*`/`sslVerify` check ran green on the first develop pipeline after !741, pipeline 3161076519 (plan-216 § Facts; job log not read here). v39's "pending" closes.
- **Item 8** stays open: no tag pipeline ran in the range. Items 43, 44, 46 to 51 and points 1 to 16 of item 52: as v39.
- The new batch AC debt is not a release condition.

Count: 36 numbers carried, 1 new (item 53, six points) = **37 numbers**; item 52 has 17 points.

### 6.3 Dates

As v39 § 6.3; today is 2026-12-07.

- **Passed**: as v39.
- **Future**: **2027-01-28** GitLab token renewal and the SEC-T660-01 / SEC-T665-01 review; **2027-01-29** end of TD-T697-07; **2027-03-20** `test_ci_hash_pins.py` fails (`ci_images_reviewed_on: 2026-11-19` at `.gitlab-ci.yml` line 25, read here; `.gitlab-ci.yml` unchanged by the range), 2027-03-19 the last passing day; **2027-11-30** the `WIKI_TOKEN` expires (renew before then with the same role, Planner, as `docs/wiki/README.md` documents).

## 7. User actions

v39 § 7 stands, with these changes:

- **Done**: the user's "I go" for batch I (2026-12-06) and "Checv40 go" for this register (section 4.1). Nothing else was asked of the user in the range.
- **SEC-T881-02 on hold** (the user, 2026-11-21: "Keep the lock (Recommended)").
- **Optional: the scratch-project test job** (A-21), **K-20 / A-7** (the one-time live client checks, open), **the CI/CD variable check** (SEC-T751-05; item 52 point 7), the runner patching rule (item 44) and removing `/tmp/evidence-run`: as v39.

**Questions the user may rule on (not decided here):**

1. **SEC-T932-03's route** (carried from v39): record as residue (T932 option a), or a pinned third hook line after observing the clone's CA file on all three runners (option b, needs a runtime proof on each).
2. **SEC-T702-09's record** (carried from v37 § 7): the register records it fixed at v22; plan-204 and the v11.0.0 release document record it as the open shipped MEDIUM. Not decided here; no count depends on it.

## 8. Method, limits and validation

- **Carried statuses**: v39's rows and lists, plus the sources in Based on. Plan-216 § Facts and the plan-215 Outcome are the only sources for the merges (!742, !743), the pinned sha, the suite counts, the pipelines and the runtime proof. No network call was made; no job log was read.
- **The search for changes**: every id-like token was extracted from the 1823 lines added in `7d5e53a3..57f76788` and set against the text of registers v1 to v39 (word match); the result is section 1.2 (102 distinct tokens; 2 in no register, the two new ids; 85 debt ids and 15 other tokens in earlier registers).
- **Status reads**: v12, v14, v17 to v20, v22, v23, v28 § 5 for batch I's membership; the last register naming each changed id for its v39 status; T938 § 1 and the addendum for the rulings; `tests/functional/test_merge_mcp_json_guards.py:138` and `git show --stat 69b26878` for two of the nits; `.gitlab-ci.yml` line 25 for the image review date; the ledgers for the counts.
- **Counting**: 2 ids new (both by T938); no duplicate; both tracked-LOW; 24 status changes into `fixed` and 1 into `obsolete` from tracked-LOW. Section 5 has 71 ids; the sizes of unchanged batches are v39's, not recounted id by id.
- **Still unverified**:
  - Carried from v39 § 8, less the develop result of the `GIT_SSL_*`/`sslVerify` check (now recorded done by the orchestrator).
  - The suite and the mutation results (agent-reported: T936, T937); T938 ran no test or mutation (its § Method).
  - musl's link limit behind the `94a81fee` test change.
  - The runtime behaviour of the tag jobs (item 52, points 1 to 17); no tag pipeline ran in the range.
  - The batch membership behind "as v37 § 5" for the unchanged batches.
- **Not run here**: the suite, the pipelines, the mutations.
- **Validators run before commit**: `python3 docs/tasks/validate-tasks.py`, `timeout 300 python3 -m unittest tests.functional.test_link_integrity`, `python3 -m unittest discover -s tests -p 'test_team_health*.py'` (exit codes in the T939 report).

## 9. Review mode and references

- Read-only review; no source modified. Reviewed by: Tech Lead.
- Inputs:
  - `tracked-debt-register-v39.md`; registers v1 to v39 (the token search, by grep); `-v12.md`, `-v14.md`, `-v17.md` to `-v20.md`, `-v22.md`, `-v23.md`, `-v28.md` (batch I history); `-v26.md`, `-v37.md`, `-v39.md` (precedents); `plan-216-tracked-debt-register-v40.md`; `plan-215-batch-i.md` (User request, The 25 ids, Outcome); `security-review-t938-batch-i-v1.md` (§ 1 to § 4, verdict, addendum); the T935 to T938 rows of `completed-tasks.md`;
  - `git diff --shortstat`, `--name-only` and `-U0` of `7d5e53a3..57f76788`; `git show --stat 69b26878`; `.gitlab-ci.yml` line 25; `tests/functional/test_merge_mcp_json_guards.py:138` (read here).
- Decision IDs: ADR-011, ADR-014, ADR-015, ADR-016.
