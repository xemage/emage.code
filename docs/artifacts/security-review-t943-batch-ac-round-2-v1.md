# Security Review: T943, batch AC round 2 (T942: SEC-T941-01, SEC-T941-02, SEC-T941-03)

**Based on:** `docs/plans/plan-218-batch-ac-round-2.md`; `docs/tasks/task-T943.md`; `docs/artifacts/security-review-t941-batch-ac-v1.md` (§ 2: SEC-T941-01, -02, -03).
**Reviewed:** branch `agent/devops-engineer/T942` in the worktree `agent-devops-engineer-T942`. Base `df7a3962`; T942 commit `b6efe697`. One file changed: `tests/functional/test_install_removed_platform_v11.py` (+169/-27). `scripts/install.sh` is unchanged.
**Method:** read-only. I read the changed test file in the worktree (`:560-844`). For the old version I read the same file in the main checkout on `develop` (`b4e3fa76`, identical to the base for this file, as the brief states; I had no `git diff`). For context I read `scripts/install.sh:280-284` and `:1300-1394`. I had no shell. I ran no test, no mutation and no bash probe. The developer's numbers (89 failing subtests against the old logic, 12 mutated `install.sh` copies, full suite 3060 OK skipped=24) are not independently verified. The bash behaviour described in § 2 comes from bash semantics, not from a run. User instruction: "second batch AC round".

## Summary
- **Risk Level:** LOW
- **Findings:** 0 CRITICAL, 0 HIGH, 0 MEDIUM, 5 LOW (new: SEC-T943-01 to SEC-T943-05)
- **Status:** CONDITIONAL_PASS

SEC-T941-01, -02 and -03 are fixed. SEC-T941-03 is fixed to the remediation it recommended; the Python check is still a denylist (SEC-T943-04). No earlier check is lost or weakened. Every old assertion is still there, in the same or a stricter form. The new LOW findings are about how strong a source-scan heuristic is. They are ways a deliberate future edit could get past the scan; none is a defect in today's `install.sh`. The runtime snapshot and FIFO tests (`:530-579`, `:819-839`) are unchanged.

## 1. Ruling per id

| Id / check | Ruling | Evidence |
|---|---|---|
| SEC-T941-01 (echo exemption covered the whole line) | **Fixed** | `:683-684`: a line that starts with `echo` passes only on `ECHO_MESSAGE.fullmatch` (`:634-635`). Otherwise it is flagged "echo line is not a plain message to >&2". The prefix is now `echo` (it was `echo `), so `echo"…"` and `echo_x` also have to match the full form (stricter). The message may hold only literal characters other than `"`, `\`, `` ` `` and `$`; `\`-escapes; `$(printable "$var")` or `$(printable "${var}")`; and plain `$var` or `${var}`. The match must end with `" >&2`. The mutation test (`:774-780`) has 8 cases, including the four from T941, `; rm` after `>&2`, `${dir:-$(touch …)}`, a nested `$(printable "$(rm …)")` and `> "$dir/f"`. Each is asserted to be the only flagged line in each of the 3 notice bodies (`_assert_flagged`, `:753-761`). |
| `ECHO_MESSAGE` with a message that runs a command | **Not satisfiable on one line** | `$(printable "$(…)")`: the inner part must be exactly `"` + `_VAR` + `"` + `)`, so `$(` is refused. `${var:-$(…)}`: `${` must be followed by `\w+}` and nothing else; `:` and `$` are outside the character class. Backtick: refused. Escaped quotes: `\\.` follows bash's double-quote rules. For `echo "a\" >&2; rm x; echo \"" >&2` the regex and bash agree that the whole line is one string, so nothing runs. `\\$(`: `\\.` consumes the `\\`, then `$` is refused. `\$(…)` is the literal text `$(…)` in bash. A trailing `\` fails the `" >&2` end anchor. Limit: the regex assumes that each line starts outside any quote (SEC-T943-02). `printable` → `ascii_printable` (`install.sh:282-284`) is not in the scan. |
| Changed assertion `:770-772` (old `:666-667`) | **Not a weakening** | Old: `echo "  run: unlink "$dir/x"" >&2` was asserted to be unflagged. In bash that line closes the quote and leaves `$dir/x` unquoted; the old whole-line exemption hid that. New: inner `"` are removed (`command.replace(chr(34), "")`), so the sample is a well-formed single string, for example `echo "  run: unlink $dir/x" >&2`. That form is accepted through the `_VAR` alternative. The assertion still proves its point: the words inside a message do not trigger the check (no false positive). The detection half (`_assert_flagged(injected, "write or delete command")`, `:769`) is unchanged, and it now also checks that the flagged line is the only one. The old sample form is refused by the new regex: it hits `"` and then needs ` >&2`. |
| SEC-T941-02 (Gemini scan used its own short list) | **Fixed** | `:587` calls `_gemini_line_violations` (`:641-653`). It uses the shared `WRITE_OR_DELETE` (`:649`), so the two lists cannot drift apart. The mutation test (`:589-599`) appends 6 lines (`unlink`, `find -delete`, `shred`, `rmdir`, `truncate`, `cat x > …/.gemini/x`) outside any function. It asserts that exactly the appended line number is flagged, which also checks that the real file is clean. |
| `>\s*\S*\.gemini` survives | **Yes** | `:651`, as an `elif`: one reason per line. A line with both a command and a redirection is still flagged, under the first reason. The `cat x >` mutation (`:594`) exercises it. |
| SEC-T941-03, Python reader | **Fixed to the remediation in T941** | `_reader_violations` (`:720-728`) requires the full string `os.O_RDONLY \| os.O_NONBLOCK \| os.O_NOFOLLOW` (it contains the old `:673` string). It also requires no `O_(WRONLY\|RDWR\|CREAT\|TRUNC\|APPEND)`, exactly one `fdopen(` and it must be `os.fdopen(fd, "rb")`, no `PYTHON_WRITE` match, and exactly one `os.open(`. `PYTHON_WRITE` (`:637-638`) carries the old `(?<![\w.])open\(` check. The per-line Python window (`:704-717`) checks heredoc lines with `WRITE_OR_DELETE` and `PYTHON_WRITE`. The mutation test (`:797-816`) has 18 forms, each asserted to change the body and to be flagged. What remains is SEC-T943-04. |
| `os.open` count and `S_ISREG` survive | **Yes** | `:726` (`len(re.findall(r"os\.open\(", body)) == 1`) and `:727` (`"stat.S_ISREG(os.fstat(" in body`). They are reached from `:793-795`. |
| SEC-T941-03, shell allowlist | **Fixed, with gaps** | `SHELL_COMMANDS` (`:627-628`), `SHELL_KEYWORDS` (`:629`) and `_command_words` (`:662-673`). The denylist runs first (`:685`). Literal `$(`, backtick and `<(` are refused (`:687-688`), and so is any `>` (`:689-690`). The exact `READER_LAUNCH` line is the only exemption (`:691-692`). The mutation test (`:782-791`) has 11 commands off the allowlist and 3 substitution forms. Gaps: SEC-T943-01 and SEC-T943-03. |
| `_command_words` bypass attempts | **Fail closed, except `&`** | A leading assignment `X=1 perl …`: the token `X=1` is not on the allowlist, so it is flagged. With `rm`, the denylist hits first. `eval`, `exec`, `command`, `builtin`, `source`, `.`, `do`, `{` and `(perl` are not on the allowlist, so they are flagged, also after `;`, `&&`, `\|\|`, `\|`, `then` or `!`. `$IFS`: `perl${IFS}-e` is one token that is not on the allowlist, so it is flagged; `rm${IFS}x` hits `\brm\b`. A here-string `<<<` is counted as a heredoc by the guard regex (`:749`), so the guard fails (stricter). A trailing `\` is removed (`:665`) and the next line is scanned on its own; I found no way to hide a command word across a line join. **A single `&` is not a separator in `:667`** (SEC-T943-01). |
| Python window open and close | **Bash and the scanner agree** | The window opens only on a line exactly equal to `READER_LAUNCH` (`:713`). The guard (`:744-751`) asserts that this line occurs exactly once in `manifest_declares_platform` and never in the other four bodies, and that the heredoc count is 1 and 0. It closes only on a line exactly equal to `PY_MANIFEST` (`:710`). Because the delimiter is `<<'PY_MANIFEST'` (not `<<-`), bash ends the heredoc on exactly that line too. A heredoc injected inside the window ends both of them at the same line, and the lines after it are scanned as shell. Because the delimiter is quoted, the shell expands nothing inside the window, so applying only the Python check there is correct. A heredoc that the guard regex does not count (`<<\EOF`) makes the scanner treat data as shell, which is stricter. |
| Notice bodies today | **Clean against the new checks, by reading the source** | `install.sh:1302-1386`: messages are `echo "…" >&2` with only `$(printable "$dir")`. The shell commands are `local`, `if`/`then`/`fi`, `[[ … ]]`, `return`, `test` and `manifest_declares_platform`. `:1331` ends in `\` and `:1332` starts with `&&`. Confirmed by reading the source only; I did not run the test. |

## 2. New findings

### SEC-T943-01: `_command_words` does not split on a single `&`, so a background command is not on the allowlist check
- **Severity:** SECURITY:LOW
- **Category:** OWASP A08 (Data Integrity: verification strength)
- **Location:** `tests/functional/test_install_removed_platform_v11.py:667` (`re.split(r";|&&|\|\||\|", line)`).
- **Description:** `test -d "$dir" & perl -pi -e 's/a/b/' "$dir/x"` has no denylisted word, no substitution and no `>`. Its only segment has the command word `test`, which is on the allowlist, so the line passes. Bash runs `perl` in the background. The same works after `[[ … ]]` (it collapses to `[[`) and after `return 0`. `|&` is not affected: the remaining `&` becomes the command word and is flagged.
- **Remediation:** also split on a single `&` (after `&&`), and add the line to the mutation case:
  ```python
  # Before
  for segment in re.split(r";|&&|\|\||\|", line):
  # After
  for segment in re.split(r";|&&|\|\||\||&", line):
  ```
  Simpler and stricter: refuse any `&` on a non-echo body line that is not part of `&&`, because no notice body uses one.
- **Owner:** devops-engineer. **Deadline:** tracked-LOW, register v41.

### SEC-T943-02: the scan is line by line and assumes each line starts outside any quote
- **Severity:** SECURITY:LOW
- **Category:** OWASP A08 (Data Integrity: verification strength)
- **Location:** `:704-717` (`_body_violations`) together with `:683-684` (echo exemption) and `:693` (allowlist).
- **Description:** A line on the allowlist can leave a quote open, and the shell then reads the next line in a different quoting state. Example of three injected lines:
  - `local m='`
  - `echo "x' ; perl -pi -e 1 "$dir/x" ; echo '" >&2`
  - `local n='`

  Each line passes on its own. The second line fully matches `ECHO_MESSAGE` (`'`, `;` and spaces are in the character class), and echo lines skip both the denylist and the allowlist. Bash, however, closes the single quote at `x'` and runs `perl`. With `rm` in place of `perl`, the denylist is not applied either, because the line starts with `echo`.
- **Remediation:** refuse a non-echo body line whose quotes are not balanced: an odd number of `'` outside `"…"`, or an odd number of unescaped `"`. Alternatively, tokenize the whole body once with `shlex.shlex(body, posix=True, punctuation_chars=";&|<>()")` and refuse the body if that fails or if any token lies across a newline. Add the three lines to the mutation case.
- **Owner:** devops-engineer. **Deadline:** tracked-LOW, register v41.

### SEC-T943-03: substitution is refused only as literal text, and bash can run code at expansion time without writing `$(`
- **Severity:** SECURITY:LOW
- **Category:** OWASP A08 (Data Integrity: verification strength)
- **Location:** `:687-688` (the `\$\(|`|<\(` refusal) and `:665` (the `[[ … ]]` collapse).
- **Description:** These two-line forms pass every check and run code (bash semantics, not run):
  - `local x=$'\x24(perl -e 1)'` followed by `local y="${x@P}"`. ANSI-C quoting makes the text `$(…)` without writing it, and `@P` prompt expansion then runs the command substitution in the value.
  - `local x=$'a[\x24(perl -e 1)]'` followed by `if [[ $x -eq 0 ]]; then return 0; fi`. The arithmetic context evaluates the array subscript in the value, which runs the command substitution. The `[[ … ]]` collapse also removes the content from view.

  An echo line cannot do this, because `ECHO_MESSAGE` refuses `${x@P}`. Non-echo lines can.
- **Remediation:** on non-echo body lines, refuse `$'`, any `${…}` that is not exactly `\$\{\w+\}`, and `-eq`, `-ne`, `-lt`, `-le`, `-gt` and `-ge` inside `[[`. Alternatively, refuse every `$` form except `"$name"`, `"${name}"` and `"$N"`. Add the two pairs to the mutation case.
- **Owner:** devops-engineer. **Deadline:** tracked-LOW, register v41.

### SEC-T943-04: the Python reader check is still a denylist
- **Severity:** SECURITY:LOW
- **Category:** OWASP A08 (Data Integrity: verification strength)
- **Location:** `:637-638` (`PYTHON_WRITE`) and `:720-728` (`_reader_violations`); the scanned code is `install.sh:1303-1320`.
- **Description:** These forms pass both `_python_violation` and `_reader_violations`:
  - `io.open(path, "w")`, `codecs.open(…)` and `Path(path).open("w")`. `(?<![\w.])open\(` deliberately skips `.open(`, and the `os.open` count sees only `os.open`.
  - `os.renames` and `os.removedirs`. The `\b` after `rename` and `remove` does not match before `s` or `d`.
  - `os.symlink`, `os.link`, `os.makedirs`, `os.utime`, `os.system(…)`, `os.popen(…)` and `subprocess.Popen` or `subprocess.call`. Only `run` is on the list.
  - `exec(…)`, `eval(…)`, `__import__("shutil")` and `getattr(os, "remove")`. The reader already uses `getattr(os, "O_NOCTTY", 0)` at `install.sh:1311`, so such a line would not stand out.

  The fd's O_RDONLY limits writes through `handle`, but not these calls.
- **Remediation:** assert the reader's Python as an allowlist. The simplest form is equality with the expected text: the reader is 17 lines and changes rarely, so a change must update the test on purpose:
  ```python
  EXPECTED_READER = '''import os\nimport re\nimport stat\nimport sys\n...'''  # the current 17 lines
  self.assertEqual(body.split("<<'PY_MANIFEST'\n", 1)[1].split("\nPY_MANIFEST", 1)[0], EXPECTED_READER)
  ```
  Alternatively, `ast.parse` the body and allow only the calls and attributes it uses today (`os.open`, `os.fdopen`, `os.fstat`, `stat.S_ISREG`, `handle.read`, `handle.fileno`, `re.escape`, `re.search`, `sys.exit`, `getattr(os, "O_NOCTTY", 0)` and `platform.encode`).
- **Owner:** devops-engineer. **Deadline:** tracked-LOW, register v41.

### SEC-T943-05: the Gemini scan cuts each line at the first `#`, including a `#` inside a string or a `${#…}` (existed before T942)
- **Severity:** SECURITY:LOW
- **Category:** OWASP A08 (Data Integrity: verification strength)
- **Location:** `:648` (`code = line.split("#", 1)[0]`). The old code had the same cut at `:590`; T942 kept it.
- **Description:** `x="#"; rm -rf "$TARGET/.gemini"` names `.gemini`, but the scanned part is only `x="`, so the line is not flagged. `n=${#a}; unlink "$TARGET/.gemini/x"` passes the same way. Outside the five notice bodies, this is the only source scan for `.gemini` lines (ADR-014: never delete `.gemini`).
- **Remediation:** remove only a comment, that is a `#` at the start of the line or after whitespace that is outside quotes and not in `${#`. Or scan the full line and accept the false positives, because no `.gemini` line has a comment today. Add `x="#"; rm -rf "$TARGET/.gemini"` to the mutation case at `:592-594`.
- **Owner:** devops-engineer. **Deadline:** tracked-LOW, register v41.

## 3. Conditions
- **C1:** the orchestrator records SEC-T943-01 to SEC-T943-05 as tracked-LOW in register v41 (owner devops-engineer), and records SEC-T941-01, -02 and -03 as fixed by T942. The merge is not blocked.

## 4. Recommendations (priority order)
1. SEC-T943-01: one alternative added to the split, which closes a plain allowlist bypass.
2. SEC-T943-04: compare the reader's Python to its exact text; this turns the last denylist into an allowlist.
3. SEC-T943-02 and SEC-T943-03: require balanced quotes and only plain `$name` expansions on non-echo body lines.
4. SEC-T943-05: a narrower comment cut in `_gemini_line_violations`.

## 5. Verification limits
- I ran no test, no mutation and no bash. The developer's figures (89 failing subtests against the old logic, 12 mutated `install.sh` copies passing the old tests and failing the new ones, suite 3060 OK skipped=24) are unverified. The orchestrator should confirm them with a clean-worktree run at the merge commit.
- The bash behaviour in SEC-T943-01, -02 and -03 (`&` backgrounding, quote state across lines, `${x@P}`, arithmetic subscript evaluation in `[[ -eq ]]`) comes from bash semantics, not from a run.
- I had no `git diff`. The old file is the main checkout at `b4e3fa76`, which the brief states is identical to the base `df7a3962` for this file.
- `printable` and `ascii_printable` (`install.sh:282-284`) are called from every notice message and are not in `NOTICE_FUNCTIONS`. A write added there would be outside this scan. The runtime snapshot tests remain.
- Indirect paths, such as `.gem` + `ini` built from variables outside the notice bodies, are outside every name scan, as noted for SEC-T780-03. The runtime tests remain the control.

## Compliance Checklist
- [x] OWASP Top 10 reviewed (scope: the installer's read-only notice tests)
- [x] Authentication secure: not in scope
- [x] Authorization enforced: not in scope (no runtime change)
- [x] Input validation complete: not in scope (no runtime change)
- [x] Secrets management verified: no secret read; no secret in the change
- [x] Dependencies audited: not applicable, no dependency changed
- [x] Security headers configured: not applicable
- [x] Logging appropriate: unchanged

## VERDICT: CONDITIONAL_PASS

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 8 (3 carried: SEC-T941-01, -02, -03; 5 new) | 3 | 5 |

### Justification
SEC-T941-01, -02 and -03 are fixed (§ 1). The one changed assertion (`:770-772`) is not a weakening: its sample is now a well-formed message, and the old ill-formed form is refused. The `>\s*\S*\.gemini`, `open(`, `os.open` count and `S_ISREG` checks all survive, and some are stricter. No control or check is weakened, `install.sh` is unchanged, and no Immutable Security Constraint is touched. The five new LOW findings concern how strong a source-scan heuristic is against a deliberate future edit. None blocks the merge. The verdict is conditional only until they are tracked (C1).

### Conditions
- SEC-T943-01: owner=@devops-engineer, remediation=split on single `&` in `_command_words` and add a mutation case, deadline=register v41 (tracked-LOW)
- SEC-T943-02: owner=@devops-engineer, remediation=refuse unbalanced quotes on non-echo body lines (or tokenize the whole body) and add a mutation case, deadline=register v41 (tracked-LOW)
- SEC-T943-03: owner=@devops-engineer, remediation=refuse `$'…'`, non-plain `${…}` and arithmetic comparisons on non-echo body lines, deadline=register v41 (tracked-LOW)
- SEC-T943-04: owner=@devops-engineer, remediation=assert the reader's Python by exact text or an AST allowlist, deadline=register v41 (tracked-LOW)
- SEC-T943-05: owner=@devops-engineer, remediation=narrow the `#` comment cut in `_gemini_line_violations` and add a mutation case, deadline=register v41 (tracked-LOW)
- C1: owner=@orchestrator, remediation=record the five ids as tracked-LOW and SEC-T941-01/-02/-03 as fixed, deadline=register v41

### OWASP Coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes (not in scope, test-only change) | 0 |
| A02: Cryptographic Failures | Yes (not in scope) | 0 |
| A03: Injection | Yes (shell and Python forms within the scan heuristics) | 0 (covered under A08) |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 0 |
| A06: Vulnerable Components | Yes (no dependency change; no audit run) | 0 |
| A07: Auth Failures | Yes (not in scope) | 0 |
| A08: Data Integrity Failures | Yes | 5 (SEC-T943-01 to -05); SEC-T941-01, -02, -03 fixed |
| A09: Logging & Monitoring | Yes (unchanged) | 0 |
| A10: SSRF | Yes (not in scope) | 0 |

## Orchestrator addendum (2026-12-07)

- **Verification limits:** the orchestrator read the T942 diff (`df7a3962..b6efe697`): every removed assertion (the Gemini command and redirection checks, the `open(` check, the `os.open` count, `O_NONBLOCK | O_NOFOLLOW`, `S_ISREG`) has an equal or stricter replacement (`:637-653`, `:720-728`). The clean-worktree full suite at the closeout commit is recorded in plan-218's Outcome and MR !746.
- **C1:** SEC-T941-01, -02 and -03 are recorded as fixed, and SEC-T943-01 to -05 as tracked-LOW (owner devops-engineer, batch AC), in plan-218's Outcome for register v41.
