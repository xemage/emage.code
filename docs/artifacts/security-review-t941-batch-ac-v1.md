# Security Review: T941, batch AC (T940: SEC-T938-01, SEC-T938-02)

**Based on:** `docs/plans/plan-217-batch-ac.md`; `docs/tasks/task-T941.md`; `docs/artifacts/security-review-t938-batch-i-v1.md` (§ 2, SEC-T938-01 and SEC-T938-02).
**Reviewed:** branch `agent/devops-engineer/T940` in the worktree `agent-devops-engineer-T940`. Base `86a87f9a`; T940 commits `21def5ea` and `b33bbeba`.
**Method:** read-only. I read the changed files in the worktree, and `scripts/install.sh` (which T940 does not change) for context. For the old inline check, I read the same test file in the main checkout on `develop` (`92d0339b`); I used it as a stand-in for the base `86a87f9a`, because I had no `git diff`. I had no shell, so I ran no test or mutation; the developer's numbers (each new test failed on the old code, 24 failures from the old regex, full suite 3055 OK skipped=24) are not independently verified. User instruction: "AC go".

## Summary
- **Risk Level:** LOW
- **Findings:** 0 CRITICAL, 0 HIGH, 0 MEDIUM, 3 LOW (new: SEC-T941-01, SEC-T941-02, SEC-T941-03)
- **Status:** CONDITIONAL_PASS

Both T938 findings are fixed. No control is weakened: the kept-name check is stricter, the scan list is wider, and the extracted helper `_body_violation` gives the same result as the old inline assertions in every case. The three new LOW findings concern how strong a test heuristic is. One of them (SEC-T941-01) was already in the code before T940.

## 1. Ruling per id

| Id | Ruling | Evidence |
|---|---|---|
| SEC-T938-01 | **Fixed** | `scripts/authoring-only-paths.py:75-77`: `parts = rel.split("/")`; an entry is refused when it does not match `SAFE`, or has a `.` or `..` component. `SAFE` (`:29`) already refused empty components (`//` or a trailing `/`). `:83-86`: an entry is refused when any component is a kept name (`any(part in kept for part in parts)`), which matches rsync's `--exclude=<name>` at any depth (`install.sh:941`, `:991`, `:1186`). Tests: `tests/functional/test_install_command_audience.py:449-454` (`commands/copilot-instructions.md` with kept `copilot-instructions.md` is refused), `:456-461` (`commands/.` and `commands/./plan.md` are refused even when listed in `files`), `:463-478` (every shipped manifest passes with the installer's real kept names). |
| SEC-T938-01, does the test read the same kept list? | **Yes, by reading the source** | `:470` parses `^<TREE>_LOCAL_PATHS=\((.*?)\)` (with `re.S`/`re.M`, so the multi-line `GITHUB_LOCAL_PATHS` at `install.sh:1227-1237` is read) and splits it on whitespace. These are the same arrays that `tree_kept_names` (`install.sh:1611-1616`) feeds to the script at `:1637-1642`, and that `install_tree_into` receives at `:1729`, `:1737`, `:1743` and `:1756`. The test's tree-to-array map matches `tree_kept_names`. An unknown tree raises `KeyError` and a missing array fails `assertIsNotNone`, so neither passes silently. Limits: the test parses the source and does not run `tree_kept_names`. A later `+=` append, a quoted name or an inline comment in an array would not be seen. Today `install.sh` has none of these. The runtime control does not depend on this parse. |
| SEC-T938-02 | **Fixed at its stated location** | `tests/functional/test_install_removed_platform_v11.py:616-617`: `WRITE_OR_DELETE` adds `rmdir`, `unlink`, `truncate`, `dd`, `shred`, `install`, `chown` and a top-level alternative `-delete\b`. The mutation case `:653-667` injects 8 commands (`unlink`, `truncate`, `dd of=`, `shred`, `install`, `find -delete`, `rmdir`, `chown`) into a copy of each of the three notice bodies. It asserts that exactly the injected line is flagged, which also re-checks that the unmodified body is clean. It also asserts that the same words inside an `echo "…" >&2` message are not flagged. 8 × 3 = 24 subtests, which matches the developer's "24 failures" on the old regex. The Gemini test keeps its own copy of the old list (SEC-T941-02). |
| `_body_violation` is equivalent to the old inline check | **Equivalent, no weakening** | Old check (main checkout `:632-641`): skip blank lines and `#` lines. On a line that does not start with `echo `, `assertNotRegex(stripped, WRITE_OR_DELETE)`. On every line, `assertNotRegex(re.sub(r"\s>&2$", "", stripped), ">")`. New check (`:626-636`): the same skips, the same `echo ` test and the same substitution. It returns a reason instead of asserting, and `:651` asserts `None`. A line fails the new check exactly when it failed one of the two old assertions. The only change is which reason is reported when both apply. |
| `echo x > "$dir/f"` | **Still caught** | The line starts with `echo `, so the command-word check is skipped. The `\s>&2$` substitution does not apply, and the remaining `>` is flagged as "redirection other than >&2". `echo x > f >&2` (`>` left after the trailing `>&2` is removed) and `echo x >&2; …` (`>&2` not at the end of the line) are also flagged. The redirection check does not cover the cases in SEC-T941-01. |
| Regex word boundaries and `-delete` | **No false confidence found in what it covers** | The `-delete\b` alternative is top-level, outside the `\b(…)\b` group, so `find "$dir" -delete` matches. `\binstall\b` does not match `previous_install_detected` or "installer", because `_` and `e` are word characters. `\bunlink\b` also matches `os.unlink`. What the denylist does not cover is SEC-T941-03. |
| `TestInstallerSourceForGemini` inline old list (`:592`) | **It matters; LOW** | See SEC-T941-02. |

## 2. New findings

### SEC-T941-01: the echo exemption covers the whole line, so a compound command after `echo` is not scanned
- **Severity:** SECURITY:LOW
- **Category:** OWASP A08 (Data Integrity: verification strength)
- **Location:** `tests/functional/test_install_removed_platform_v11.py:632` (`if not stripped.startswith("echo ") and re.search(WRITE_OR_DELETE, stripped)`). The same exemption was in the old inline check, so T940 neither introduced nor fixed it.
- **Description:** Any line that starts with `echo ` skips the command-word check, and only `>` is checked on it. Each of these lines writes or deletes and passes the scan, because none has a `>` other than the final `>&2`:
  - `echo "…" | tee "$dir/f" >&2`
  - `echo "…" && rm -rf "$dir"`
  - `echo "$(rm -rf "$dir")" >&2`
  - `` echo "`unlink "$dir/x"`" >&2 ``

  The runtime snapshot tests would still catch such a write on the paths they exercise.
- **Impact:** a future edit of a notice could write or delete under `$TARGET/.pi`, `.gemini` or `.cursor` and pass the source scan.
- **Remediation:** exempt only the quoted message text, not the whole line. Remove the leading `echo`, the message string and the trailing `>&2`, refuse what is left if it is not empty, and scan each command substitution. The existing messages use `$(printable "$dir")`, so allow exactly that substitution.
  ```python
  # Before
  if not stripped.startswith("echo ") and re.search(WRITE_OR_DELETE, stripped):
      return "write or delete command"
  # After
  ECHO_MESSAGE = re.compile(r'echo "((?:[^"\\`$]|\\.|\$\(printable "[^"`$()]*\$?[\w{}/.-]*"\)|\$\{?\w+\}?)*)" >&2')
  if stripped.startswith("echo "):
      if not ECHO_MESSAGE.fullmatch(stripped):
          return "echo line is not a plain message to >&2"
      return None
  if re.search(WRITE_OR_DELETE, stripped):
      return "write or delete command"
  ```
  Add the four lines above to the mutation case as injected lines that must be flagged.
- **Owner:** devops-engineer. **Deadline:** tracked-LOW, next register.

### SEC-T941-02: the Gemini name scan keeps the old, shorter command list
- **Severity:** SECURITY:LOW
- **Category:** OWASP A08 (Data Integrity: verification strength)
- **Location:** `tests/functional/test_install_removed_platform_v11.py:592` (inline `\b(rm|mv|cp|rsync|mkdir|tee|touch|chmod|ln|sed|install_tree_into|run)\b`).
- **Description:** `TestNoticeBodiesNeverWrite` covers only the five functions in `NOTICE_FUNCTIONS`. The Gemini test is the only scan for lines that name `.gemini` anywhere else in the installer: today `install.sh:196`, `:1373-1384`, and any future line. With the old list, a line such as `unlink "$TARGET/.gemini/settings.json"`, or `find "$TARGET/.gemini" -delete`, placed outside the notice functions passes both tests. The second assertion (`>\s*\S*\.gemini`) catches only redirection.
- **Impact:** the SEC-T938-02 gap stays open for `.gemini` lines outside the notice bodies, which is the case this test exists for (ADR-014: never delete `.gemini`).
- **Remediation:** use the shared constant, so the two lists cannot drift apart.
  ```python
  # Before
  self.assertNotRegex(code, r"\b(rm|mv|cp|rsync|mkdir|tee|touch|chmod|ln|sed|install_tree_into|run)\b")
  # After
  self.assertNotRegex(code, WRITE_OR_DELETE)
  ```
  The constant is defined later in the module, which is fine at call time. The current `.gemini` lines contain "installer", "deleting", "written" and "touched", none of which matches the wider list. Run the test to confirm.
- **Owner:** devops-engineer. **Deadline:** tracked-LOW, next register.

### SEC-T941-03: the scan is a denylist, and Python-level and some shell writes are not on it
- **Severity:** SECURITY:LOW
- **Category:** OWASP A08 (Data Integrity: verification strength)
- **Location:** `tests/functional/test_install_removed_platform_v11.py:616-617` (`WRITE_OR_DELETE`) and `:669-674` (the manifest-reader assertions); the scanned code is `install.sh:1302-1321`.
- **Description:** The Python heredoc in `manifest_declares_platform` is scanned line by line with the shell command list. These pass the scan:
  - `os.remove`, `os.rename`, `os.replace` and `shutil.rmtree`;
  - `Path.write_text`;
  - `handle.write(...)`;
  - `os.fdopen(fd, "wb")`. The `open(` check uses `(?<![\w.])open\(`, which deliberately skips `fdopen(`.
  
  Changing `os.O_RDONLY` to `os.O_RDWR` also passes, because `:673` only requires `os.O_NONBLOCK | os.O_NOFOLLOW`. On the shell side, `perl -i`, `sort -o`, `curl -o`, `wget -O`, `tar -x`, `patch`, `ed` and `awk -i inplace` are not listed. T940 did not create this gap, and the runtime snapshot tests remain.
- **Remediation:** for the Python body, assert the read-only form explicitly; for the shell lines of the notice bodies, consider an allowlist of command words instead of the denylist.
  ```python
  self.assertIn("os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW", body)
  self.assertNotRegex(body, r"O_(WRONLY|RDWR|CREAT|TRUNC|APPEND)")
  self.assertIn('os.fdopen(fd, "rb")', body)
  self.assertNotRegex(body, r"\.write\w*\(|\bos\.(remove|rename|replace|rmdir|unlink|truncate)\b|\bshutil\.")
  ```
- **Owner:** devops-engineer. **Deadline:** tracked-LOW, next register.

## 3. Conditions
- **C1:** the orchestrator records SEC-T941-01, SEC-T941-02 and SEC-T941-03 as tracked-LOW in the next register (owner devops-engineer). The merge is not blocked.

## 4. Recommendations (priority order)
1. SEC-T941-02: a one-line change; it closes the remaining SEC-T938-02 gap for `.gemini` lines.
2. SEC-T941-01: narrow the echo exemption to a plain message to `>&2`.
3. SEC-T941-03: add the read-only assertions for the Python reader.

## Compliance Checklist
- [x] OWASP Top 10 reviewed (scope: installer withholding filter and its tests)
- [x] Authentication secure: not in scope
- [x] Authorization enforced: project-owned names are protected at any depth (SEC-T938-01)
- [x] Input validation complete: `.` and `..` components refused, kept names checked on every component
- [x] Secrets management verified: no secret read; no secret in the change
- [x] Dependencies audited: not applicable, no dependency changed
- [x] Security headers configured: not applicable
- [x] Logging appropriate: unchanged (one `error:` line, fail closed)

## VERDICT: CONDITIONAL_PASS

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 5 (2 carried: SEC-T938-01, -02; 3 new) | 2 | 3 |

### Justification
SEC-T938-01 and SEC-T938-02 are fixed (§ 1). The extracted `_body_violation` gives the same result as the old inline assertions in every case, and no control or check is weakened. The three new LOW findings concern how strong a test heuristic is. One existed before T940 (SEC-T941-01), and one is an incomplete copy of a list (SEC-T941-02). None blocks the merge. The verdict is conditional only until the three LOW findings are tracked (C1).

### Conditions
- SEC-T941-01: owner=@devops-engineer, remediation=limit the echo exemption to a plain message to `>&2` and extend the mutation case, deadline=next register (tracked-LOW)
- SEC-T941-02: owner=@devops-engineer, remediation=use `WRITE_OR_DELETE` in `test_installer_source_has_no_delete_or_write_path_for_gemini`, deadline=next register (tracked-LOW)
- SEC-T941-03: owner=@devops-engineer, remediation=add the read-only assertions for the Python manifest reader; consider a command allowlist, deadline=next register (tracked-LOW)
- C1: owner=@orchestrator, remediation=record the three ids as tracked-LOW in the next register, deadline=next register

### OWASP Coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes (project-owned names) | 0 |
| A02: Cryptographic Failures | Yes (not in scope) | 0 |
| A03: Injection | Yes (path components) | 0 |
| A04: Insecure Design | Yes | 0 (SEC-T938-01 fixed) |
| A05: Security Misconfiguration | Yes | 0 |
| A06: Vulnerable Components | Yes (no dependency change; no audit run) | 0 |
| A07: Auth Failures | Yes (not in scope) | 0 |
| A08: Data Integrity Failures | Yes | 3 (SEC-T941-01, -02, -03); SEC-T938-02 fixed |
| A09: Logging & Monitoring | Yes (unchanged) | 0 |
| A10: SSRF | Yes (not in scope) | 0 |

## Orchestrator addendum (2026-12-07)

- **Verification limits closed:** the orchestrator read the T940 diff (`86a87f9a..b33bbeba`) and confirmed that the old inline assertions and `_body_violation` fail on the same lines; the clean-worktree full suite at the closeout commit is recorded in plan-217's Outcome.
- **C1:** SEC-T941-01, SEC-T941-02 and SEC-T941-03 are recorded as tracked-LOW (owner devops-engineer) in plan-217's Outcome for register v41.
