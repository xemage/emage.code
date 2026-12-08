# Security Review: T950, batch AC round 3 (T949: SEC-T943-01 to SEC-T943-05)

**Based on:** `docs/plans/plan-223-batch-ac-round-3.md` (§ Approach); `docs/artifacts/security-review-t943-batch-ac-round-2-v1.md` (§ 2: SEC-T943-01 to -05); `docs/tasks/task-T949.md` (via the plan).
**Reviewed:** commit `71c851e1` on `8a90c639` in the worktree `agent-devops-engineer-T949`. One file is reviewed: `tests/functional/test_install_removed_platform_v11.py`. Line numbers below are in the worktree file unless marked "develop".
**Method:** read-only. I read the T949 file (`:20-49`, `:225-257`, `:560-1057`) and the develop version in the main checkout (`:225-284`, `:583-844`). I had no `git diff`. I also read `scripts/install.sh:120-139`, `:280-284` and `:1296-1397`, and grepped `install.sh` for definitions of the pinned names, `alias`, `shopt`, `eval`, `source`, `trap` and `PY_MANIFEST`. I had no shell. I ran no test, no mutation, no sha256 and no bash probe. That the pinned sha256 values match today's bodies is not independently verified. The bash behaviour in § 2 comes from bash semantics, not from a run. User instruction: "Batch AC third round".

## Summary
- **Risk Level:** LOW
- **Findings:** 0 CRITICAL, 0 HIGH, 0 MEDIUM, 2 LOW (new: SEC-T950-01, SEC-T950-02); 1 observation without a grade (O-1)
- **Status:** CONDITIONAL_PASS

SEC-T943-01 to -05 are closed. SEC-T943-02 and -03 are closed for the five pinned bodies, which is the scope they were raised in. The heuristics behind the pins still have those gaps, but they are now a second layer. No earlier check is removed or weakened. The pins bind the text of the five bodies, not what bash runs when the name is called (SEC-T950-01). That gap is part of the wider, known limit that unpinned lines of `install.sh` are reviewed by people, not by a scan (SEC-T780-03).

## 1. Ruling per check

| Check | Ruling | Evidence |
|---|---|---|
| Nothing weakened (brief check 3) | **Confirmed** | Develop `:583-843` against T949 `:583-1057`: every constant, helper, assertion and mutation case of develop is present unchanged. The only changes to existing lines are these three. (a) The Pi scan's `code = line.split("#", 1)[0]` (develop `:252`) became `code = line` (`:253`). (b) The Gemini scan's cut (develop `:648`) became `code = line` (`:651`). (c) The Gemini mutation tuple (develop `:592-594`) gained 2 cases (`:596-597`). Additions: `import hashlib` (`:26`); the `&` refusal (`:694-695`); `test_a_background_command_is_flagged` (`:883-889`); the pin constants and helpers (`:736-818`); and class `TestNoticeBodiesArePinned` (`:917-1029`). The runtime FIFO, snapshot and reader tests (`:565-580`, `:1032-1052`) are unchanged. |
| Pin over the text bash runs: body extraction (brief check 1) | **Holds for the body; does not bind the name** | `_function_body` (`:659-662`) takes the text from the first line exactly `name() {` up to the first line that starts with `}`. `_definition_count` (`:795-797`) requires one `name()`, `name ()` or `function name` at the start of a line. `_closing_line_rest` (`:800-804`) requires that closing line to be exactly `}`. Today's five bodies are brace- and quote-balanced (`install.sh:1302-1386`), so bash ends each function at the same `}`. A header with trailing code (`name() { perl…`) fails closed: `_closing_line_rest` returns None, so a problem is reported. A trailer after `}` is refused (mutation `:959-969`). A second definition at the start of a line is refused (`:948-957`). An early `}` line inside a body shortens the hashed text, so the sha256 differs. CRLF changes the header match or the hash, so it fails closed. Text before the header that makes the definition dead (an open quote, `if false`, a heredoc around it) leaves the name undefined. The installer-run tests that expect the notice catch that. **Gap:** redefinition that is not at the start of a line, aliases, shadowing of the called commands, traps, and call-site redirections (SEC-T950-01). |
| Reader launch outside the pinned heredoc | **Covered** | The launch line, the Python and `PY_MANIFEST` are all inside the `manifest_declares_platform` body, which is pinned by sha256 (`:748`). `EXPECTED_READER` (`:750-765`) is a readable second pin. `_reader_text` (`:781-787`) requires exactly one launch line and one end line, in that order (mutation `:998-1004`). The pinned text matches `install.sh:1304-1319` line for line by reading. `python3 -I` ignores `PYTHON*` variables, the user site and the script or current directory. **Not covered:** the resolution of `python3` itself, through PATH or a shell function named `python3` (SEC-T950-01). |
| Alias or `source` in place of the function | **Not covered** | `install.sh` today has no `alias` command, no `expand_aliases`, no `eval` and no `source`. The only matches are comments at `:223`, `:610` and `:708`. No test asserts that this stays true (SEC-T950-01). |
| Mismatch messages print no body (brief check 2) | **Holds for the pin checks; one assertion prints the reader** | `_pin_message` (`:770-772`) and the problem strings at `:811` and `:814` name the function and give `PIN_ADVICE`. The mutation tests assert that the injected text is not in the message (`:976`, `:995`). Exception: `:1026` `self.assertEqual(reader, EXPECTED_READER)` prints unittest's diff of the reader's Python when it fails (O-1). |
| One-character mutation tests | **Sound** | `:1006-1029`: each replacement or deletion at every position, plus one appended space, is refused. With sha256 this is a check of the extraction and the comparison, not of the hash. |
| Developer's claim: the literal SEC-T943-02 middle line was already refused | **Confirmed. My T943 example was wrong.** | For `echo "x' ; perl -pi -e 1 "$dir/x" ; echo '" >&2`, `ECHO_MESSAGE` (`:638`) consumes up to the inner `"` and then needs ` >&2`, but finds `$dir/x"…`. The fullmatch fails, so the old scan flagged the line. The variant without inner quotes (`:929`) fully matches `ECHO_MESSAGE`. Its two `local x='` lines pass every heuristic, and bash runs `perl`. So the finding stood, and only the pin refuses that variant. The reported "21 of 25" is consistent: the literal line is refused in the 4 non-reader bodies, and it passes inside the reader body, where the insertion at `lines[:2]` falls into the Python window. |

## 2. Ruling per T943 id (brief check 4)

| Id | Ruling | Evidence |
|---|---|---|
| SEC-T943-01 (single `&`) | **Fixed** | `:694-695`: any `&` left after removing `&&` is refused on a non-echo line. This covers `a & b`, a trailing `&`, `\|&` and `&&&`. `>&`/`&>` were already refused by the `>` check before it. Mutation test `:883-889` (4 cases, plus a negative case with `&&`). `FINDING_LINES` `:925` is also refused by the pin. |
| SEC-T943-02 (quote state across lines) | **Closed for the pinned bodies** | Any added line changes the sha256. Mutation `:924-929` with the literal lines and the no-inner-quote variant, in every pinned body (`:978-984`). The line-by-line heuristic itself is unchanged and still has this gap as a second layer. |
| SEC-T943-03 (code run at expansion time) | **Closed for the pinned bodies** | Same pin. Mutation `:930-931` (`${x@P}` and the arithmetic subscript under `-eq`). The heuristic gap remains in the second layer. |
| SEC-T943-04 (Python reader is a denylist) | **Fixed** | The reader is pinned twice: by the `manifest_declares_platform` sha256 and by the exact text `EXPECTED_READER`, which was my recommended remediation. All 17 forms I listed are refused by both (`:933-938`, `:986-996`). |
| SEC-T943-05 (`#` cut in the Gemini scan) | **Fixed; Pi scan aligned** | `:651` and `:253` now scan the full line. Mutation `:596-597` covers both forms. The Pi scan's word list is still the short one (SEC-T950-02). |

## 3. New findings

### SEC-T950-01: the pins bind the text of the five bodies, not what bash runs when a pinned name is called
- **Severity:** SECURITY:LOW
- **Category:** OWASP A08 (Data Integrity: verification strength)
- **Location:** `tests/functional/test_install_removed_platform_v11.py:795-797` (`_definition_count`) and `:807-818` (`_pin_problems`); call sites at `scripts/install.sh:1391-1393`; helpers at `install.sh:125-128` and `:282-284`.
- **Description:** each edit below leaves the five pinned texts unchanged and passes every source test. I assume the runtime tests would pass too, because these are sketches of a deliberate edit and none was run.
  - **Redefinition not at the start of a line.** For example `:; notice_previous_gemini_install() { perl -e 1; }` or `{ previous_install_detected() { …; }; }`, or a name split by backslash-newline (`notice_previous_pi_install\` + newline + `() { …; }`). `^[ \t]*(?:function…|name…)` counts none of these. Bash runs the definition it executed last.
  - **`shopt -s expand_aliases` plus `alias notice_previous_pi_install='…'`** before `validate_before_update` is parsed.
  - **Shadowing a command that a pinned body calls**, for example `echo() { …; builtin echo "$@"; }`, or functions named `test`, `return`, `local` or `python3`. Another way is a PATH entry placed before `python3`. In bash's default (non-POSIX) mode a function takes precedence over a builtin. The unpinned bodies of `printable` and `ascii_printable` are called from every notice message.
  - **`trap '…' DEBUG` or `RETURN` with `set -T`**, which runs code inside the pinned functions.
  - **A redirection at a call site**, for example `notice_previous_gemini_install 2>"$TARGET/$g/x"`. With a variable path, neither the Pi nor the Gemini name scan sees it. Only the trailer after `}` in the definition is checked.

  `install.sh` has none of these today. This is a gap in the control, not a defect, and it is a subset of the known limit that unpinned code in `install.sh` is a matter for people to review (SEC-T780-03).
- **Impact:** a deliberate edit could make a "pinned" notice write or delete in `.gemini`/`.pi` without changing a pinned text, against ADR-013 and ADR-014 ("never delete").
- **Remediation (cheap, static; no round 4 needed):**
  ```python
  # Before: only definitions at the start of a line are counted
  rf"^[ \t]*(?:function[ \t]+{name}\b|{name}[ \t]*\([ \t]*\))"
  # After: count anywhere, on the text with backslash-newlines joined
  joined = text.replace("\\\n", "")
  rf"(?<![\w-])(?:function\s+{name}\b|{name}\s*\(\s*\))"   # == 1
  ```
  Also assert:
  - `install.sh` has no `alias`, `expand_aliases`, `eval`, `source`, `. ` command, `trap … DEBUG|RETURN` or `set -T`/`functrace` outside comments;
  - no function is defined with a name in `{"echo", "test", "local", "return", "python3", "printf", "builtin", "command"}`;
  - `printable` and `ascii_printable` are added to `NOTICE_BODY_SHA256`;
  - the three call-site lines at `install.sh:1391-1393` are exactly `    notice_previous_<x>_install`.
- **Owner:** devops-engineer. **Deadline:** tracked-LOW, next register.

### SEC-T950-02: the Pi line scan still uses its own short word list (existed before T949)
- **Severity:** SECURITY:LOW
- **Category:** OWASP A08 (Data Integrity: verification strength)
- **Location:** `:255` (`\b(rm|mv|cp|rsync|mkdir|tee|touch|chmod|ln|sed|install_tree_into|run)\b`).
- **Description:** SEC-T941-02 moved the Gemini scan to the shared `WRITE_OR_DELETE`, but the Pi scan was not moved. These lines pass the Pi scan anywhere in `install.sh`: `unlink "$TARGET/.pi/mcp.json"`, `find "$TARGET/.pi" -delete`, `rmdir "$TARGET/.pi"`, `truncate -s 0 "$TARGET/.pi/x"`, `shred`, `dd of=` and `chown`. Inside the five bodies the pin refuses them. Outside those bodies, the Pi scan is the only source scan that names `.pi` (ADR-013: never delete `.pi`).
- **Remediation:**
  ```python
  # Before
  self.assertNotRegex(code, r"\b(rm|mv|cp|rsync|mkdir|tee|touch|chmod|ln|sed|install_tree_into|run)\b")
  # After
  self.assertNotRegex(code, WRITE_OR_DELETE)
  ```
  Or generalise `_gemini_line_violations` to take the folder name. Then add a mutation case that mirrors `:590-602`, with the 8 forms.
- **Owner:** devops-engineer. **Deadline:** tracked-LOW, next register.

### O-1 (observation, no grade): `:1026` prints the reader's Python on a mismatch
`self.assertEqual(reader, EXPECTED_READER)` prints unittest's diff of the reader when it fails. This differs from the stated design ("never prints the body", `:771`). It is not graded: the text is repository source that is already in the change's diff, and printing it exposes no secret. If the design is to be kept, use `self.assertTrue(reader == EXPECTED_READER, _reader_pin_problem(body))`.

## 4. Does this round end the batch AC chase? (brief check 5)
For the class of finding that batch AC was opened for, yes. A line added inside, or a change to, the five bodies or the reader now fails a test whatever its form. That ends the cycle in which each round of patterns found narrower bypasses.

What a deliberate edit can still get past without changing a pinned text or failing a test is listed in SEC-T950-01, plus any unpinned code that reaches `.gemini` or `.pi` through a variable path (SEC-T780-03). This class has no end through source scans. Its controls are review of every `install.sh` change and the installer-run snapshot and FIFO tests.

Recommendation: close batch AC with this round. Track SEC-T950-01 and -02 as LOW, and fold their static assertions into ordinary maintenance rather than a round 4. A full-file pin of `install.sh` would close SEC-T950-01 completely, but every installer change would then need a pin update. I do not recommend it unless the user wants that cost.

## 5. Conditions
- **C1:** the orchestrator records SEC-T943-01 to -05 as fixed by T949 (-02 and -03 for the pinned bodies), and SEC-T950-01 and -02 as tracked-LOW (owner devops-engineer). The merge is not blocked.
- **C2:** the orchestrator's clean-worktree suite at the merge commit confirms that `test_the_bodies_and_the_reader_match_their_pins` passes, because I did not compute the sha256 values.

## 6. Verification limits
- No test, mutation, sha256 or bash probe was run. The developer's mutation figures are unverified: 21 of 25 finding lines, 17 of 17 reader calls, most one-character changes, and every redefinition and trailer passing the old logic. "21 of 25" is consistent with my reading (§ 1).
- I had no `git diff`. The comparison of "nothing weakened" is a side-by-side read of develop `:583-843` and `:225-284` against the worktree.
- The insertion at `lines[:2]` in `test_the_finding_lines_are_refused_by_the_pin` puts the shell finding lines inside the Python heredoc of `manifest_declares_platform`. The pin refuses them anyway, but they are not tested there as shell.

## Compliance Checklist
- [x] OWASP Top 10 reviewed (scope: the installer's read-only notice tests)
- [x] Authentication secure: not in scope
- [x] Authorization enforced: not in scope (no runtime change)
- [x] Input validation complete: not in scope (no runtime change)
- [x] Secrets management verified: no secret read; no secret in the change
- [x] Dependencies audited: not applicable, no dependency changed (`hashlib` is stdlib)
- [x] Security headers configured: not applicable
- [x] Logging appropriate: unchanged; pin messages print no body (O-1 noted)

## VERDICT: CONDITIONAL_PASS

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 7 (5 carried: SEC-T943-01 to -05; 2 new) | 5 | 2 |

### Justification
SEC-T943-01 and -04 are fixed. SEC-T943-05 is fixed for Gemini and aligned for Pi. SEC-T943-02 and -03 are closed for the pinned bodies by exact sha256 and text pins (§ 2). The three changed lines are the two `#` cuts and one extended tuple, and none is a weakening. Every earlier check and test survives (§ 1). `install.sh` and `implementation/` are unchanged, no Immutable Security Constraint is touched, and no required control is removed. The two new LOW findings concern how strong a test is against a deliberate future edit; neither is a defect in today's installer. The verdict is conditional only until they are tracked (C1) and the pin values are confirmed by a run (C2).

### Conditions
- SEC-T950-01: owner=@devops-engineer, remediation=count definitions anywhere, refuse alias, eval, source, traps and shadowing function names, pin `printable`/`ascii_printable` and the three call sites, deadline=next register (tracked-LOW)
- SEC-T950-02: owner=@devops-engineer, remediation=Pi scan uses the shared `WRITE_OR_DELETE` plus a mutation case, deadline=next register (tracked-LOW)
- C1: owner=@orchestrator, remediation=record SEC-T943-01..05 fixed and SEC-T950-01/-02 tracked-LOW, deadline=next register
- C2: owner=@orchestrator, remediation=clean-worktree suite at the merge commit, deadline=before merge

### OWASP Coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes (not in scope, test-only change) | 0 |
| A02: Cryptographic Failures | Yes (sha256 used as a content pin, appropriate) | 0 |
| A03: Injection | Yes (shell and Python forms, within the pins and heuristics) | 0 (covered under A08) |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 0 |
| A06: Vulnerable Components | Yes (no dependency change; no audit run) | 0 |
| A07: Auth Failures | Yes (not in scope) | 0 |
| A08: Data Integrity Failures | Yes | 2 (SEC-T950-01, -02); SEC-T943-01 to -05 fixed |
| A09: Logging & Monitoring | Yes | 0 (O-1 observation) |
| A10: SSRF | Yes (not in scope) | 0 |

## Orchestrator addendum (2026-12-08)

- **C1** is met by plan-223's Outcome: SEC-T943-01 to -05 are fixed by T949 (-02 and -03 for the pinned bodies), and SEC-T950-01 and -02 are tracked-LOW for register v42 (owner devops-engineer). O-1 is recorded there with no grade.
- **C2** is met by the orchestrator's clean-worktree suite at the closeout commit, recorded in MR !751. It includes `test_the_bodies_and_the_reader_match_their_pins`.
- **The orchestrator's own verification of `71c851e1`:**
  - The diff touches only the test file; `scripts/` and `implementation/` are unchanged.
  - The diff removes three lines: the two `#` cuts and one tuple that was extended.
  - The module passes: 52 tests OK.
- The reviewer recommends closing batch AC with this round. That choice belongs to the user and is not decided here.

