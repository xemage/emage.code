# Artifact: security-review-t1030-v1.md

> Immutable once produced; a revision is `security-review-t1030-v2.md`.

# Security review of T1030: the small installer fixes (plan-242, part B)

**Date:** 2027-01-01
**Reviewed:** commit `10a00572` on `develop` `314be3bd`
**Based on:** `docs/tasks/task-T1034.md`; `docs/plans/plan-242-installer-own-files.md` ("Part B in detail"); `docs/artifacts/security-review-t950-batch-ac-round-3-v1.md` (section 3); `docs/artifacts/security-review-t1026-t1027-v1.md`; ADR-018; ADR-020

I read the code and the diff and ran nothing. "Tried" means a trial of the developer.

## Answer

**PASS.** The change may be merged from the security side. No control becomes weaker. There is one new finding, `SECURITY:LOW`, and a text closes it.

| Question | Answer |
|---|---|
| 1. SEC-T950-01 and -02 | Both remediations are in. Both rows may be closed |
| 2. SEC-T1026-02 | The fix is right. The row may be closed with text R-1 |
| 3. SEC-T1026-03 | The refusal is complete. The row may be closed |
| 4. SEC-T1026-01 | `rsync -rl` is right, and no new file becomes more open than before. The narrowed row is right |
| 5. Other changes in `docs/tracked-debt.md` | Right. The eight closed rows still need the merge request number (R-2) |
| The developer's own decisions | All three are acceptable (section 5) |

## 1. SEC-T950-01 and SEC-T950-02

**SEC-T950-01 may be closed.** In `tests/functional/test_install_removed_platform_v11.py`:

- A definition counts anywhere in a line, and also when a backslash at the end of a line splits the name.
- `printable` and `ascii_printable` are pinned, because every message calls them.
- `alias`, `eval`, `source`, a change of `PATH`, `set -T`, `functrace` and `extdebug` are refused. So is every trap other than the six known lines.
- None of the eight commands that the pinned texts need may be defined as a function.
- Each of the three notices is called by exactly one plain line.

The rules for `PATH`, traps and `extdebug` are stricter than what I asked for.

**SEC-T950-02 may be closed.** The scan for `.pi` now uses `WRITE_OR_DELETE`, the same list as the scan for `.gemini`. That list holds every word of the old `.pi` list, so nothing that was refused before is allowed now.

**What stays with the reviewer, by design:** a text scan cannot find every way to change what bash runs. Examples are `hash -p`, `enable -f`, `printf -v PATH`, and a redirection on the block around a call. This needs no row. Each change of the script gets a code review.

## 2. SEC-T1026-02: the saved copy

`copy_to_new_name` in `scripts/install.sh:1739-1785` is right.

| Point | Result |
|---|---|
| Exclusive create | `O_CREAT` with `O_EXCL` takes the name in one step. A taken name gives exit 3, and the caller tries the next name |
| Links | `O_EXCL` and `O_NOFOLLOW` follow no link at the new name, also not a dangling one. The original is opened with `O_NOFOLLOW` and must be a regular file |
| Rights while it is written | 0600 until the content is complete |
| Rights at the end | The mode of the original without write access for group and others. If the group cannot be kept, or if one of the two files has a POSIX access list, only the owner can read the copy |
| The unlink after an error | It goes by name. Someone who can write into the folder could swap the file before it. The unlink then removes only that name and follows no link, so nothing is gained |
| Race between check and write | Closed for this copy. The check in `save_own_instruction_file` now only chooses a name; the create decides |
| Any other error | The run stops, and the original is not replaced |

### SEC-T1030-01. The closed row says more than the fix does

- **Severity:** SECURITY:LOW
- **Category:** A04 (Insecure Design)
- **Location:** `docs/tracked-debt.md:259`; `scripts/install.sh:1301-1302`
- **What is wrong:** my review of T1026 named a second place for this finding. When `rsync` is missing, `merge_tree_preserve_existing` looks for a free name in `docs/`, and `cp` writes a moment later. T1030 does not change this, and the closed row does not say so. The row also says that the copy is "never more readable than the original". The code looks only for POSIX access lists on Linux, not for those of macOS or NFSv4.
- **What can happen:** someone who can write into the project can put a link there in between, and our template is then written to the place that the link names. They gain something only if the installer runs as root in such a folder.
- **Why LOW:** it is the accepted residue T636-L7 (see also K-14): the time between the check for links and the write. The help text says not to run the installer with `sudo` in a shared folder. The access list part needs a closed list on an `AGENTS.md` or `CLAUDE.md` of your own.
- **Fix:** text R-1. My ruling under rule 1: the second place belongs to T636-L7. It needs no new row and no change of the script now.

## 3. SEC-T1026-03: a target with a colon

The refusal at `scripts/install.sh:233-239` is complete.

- **Refused:** `a:b`, `a::b`, `:b`, `user@a:b` and `rsync://a/b`. In the last one the part before the first `/` is `rsync:`.
- **Allowed, and right:** `/x/a:b`, `./a:b` and `x/a:b`. `rsync` takes these for local paths.
- **Not changed later:** `TARGET` gets no new value after the check. Every call of `rsync` uses `$TARGET/...` as the destination and a full path as the source.
- **In every mode:** the check runs before the first write, with and without `rsync`, and also in a dry run.

One remark without a grade: a Windows path such as `C:/x` is refused too. `rsync` would also take it for another computer. The hint `./C:/x` does not help there; `/c/x` does in Git Bash.

## 4. SEC-T1026-01: `docs/` with `rsync -rl`

**No new file becomes more open than before.**

| | `-a` (before) | `-rl` (now) |
|---|---|---|
| A new file or folder | the mode in the clone, without write access for group and others | the same, and also less what the umask takes away |
| A folder that exists | got the mode in the clone | keeps its mode |
| A file that exists | not touched | not touched |
| Owner, when run as root | the owner in the clone | the user who runs the installer |

With a umask of 077 a new file is now closed, where it was open before. That is stricter. If a folder has a default access list, that list decides for new files in it, as for every other program; the user has set it.

This table rests on what I know of `rsync`. Trial 1 checks it.

**The narrowed row is right.** It names what is left: the folders of the assistants, and `memory/`, `security/` and `handoff/` in `implementation/runtime/`. These three go through `install_tree_into`, so `rsync -a` sets their mode too.

**For part C:** ADR-020 keeps the modes of the seven folders (D6). For the three folders in `implementation/runtime/` it says only that they are still replaced. T1032 must keep their modes too and test it, or the row stays open for them.

## 5. The developer's own decisions

| Decision | Ruling |
|---|---|
| After a power loss a partial copy can remain | Acceptable. It is 0600, the original is still there, and the next run takes the next name |
| Access lists on macOS are not checked | Acceptable. It is part of SEC-T1030-01, and R-1 says it |
| The test refuses a change of `PATH`, `extdebug` and new traps | Good. Someone who needs one must change the test, and that is seen in the review |

## 6. `docs/tracked-debt.md`

- **Closed, eight rows:** SEC-T950-01, SEC-T950-02, SEC-T1026-02, SEC-T1026-03, TD-T1027-01, TL-T1020-01, TL-T1026-04 and TL-T1026-05. I agree with all eight, for SEC-T1026-02 with R-1.
- **TL-T1020-01** carried a security grade. The note on Cline is printed in every mode that writes the file, and it names `gitlab` and `playwright`. That is what was asked for.
- **TD-T1027-01:** the shorter warning hides nothing. It names every folder that the run replaces, `.clinerules/` too, and the other folders are not touched.
- **"Due now", five rows:** TL-T1026-02, -03 and -09, SEC-T1026-01 and -04. This follows rule 4. Part C is the next change of the same place, and the last limit is that change. I see no extension.
- The list "By due point" and the sentence at `:20` are right.

**R-1.** Replace the whole row at `:259`, and fill in the number as in R-2:

```markdown
| SEC-T1026-02 | 2027-01-01 | plan-242 part B, T1030 | `copy_to_new_name` creates the copy with `O_EXCL`, in one step that follows no link, and a taken name leads to the next one. By mode, group and POSIX access list the copy is never more readable than the original; access lists of macOS and NFSv4 are not checked. `test_a_name_taken_after_the_check_is_not_written_through` fails with `cp -p` and without `O_EXCL`. Not changed: without `rsync`, `merge_tree_preserve_existing` still looks for a free name in `docs/` first and writes a moment later; that is part of the accepted residue T636-L7 (`security-review-t1030-v1.md`, SEC-T1030-01) |
```

**R-2.** Rule 2 asks for the merge request. In the eight rows `:253-260`, in the third column, replace

```text
plan-242 part B, T1030
```

with the following, where `<number>` is the number of the merge request, as soon as it exists and before the merge:

```text
!<number> (plan-242 part B, T1030)
```

## 7. Trials before the merge

1. Install into a new folder with `rsync`, with umask 022 and with umask 077, once with the old and once with the new script. Compare the modes under `docs/`. Expected: the same with 022; with 077 no access for group and others with the new script.
2. `--target a::b` and `--target rsync://a/b`, with and without `rsync`, with and without `--dry-run`. Expected: exit 1, nothing written, no call of `ssh`.
3. A closed `docs/` (0700) with a closed folder in it, in every mode that writes `docs/`. Expected: both stay 0700.
4. The full test suite in a clean worktree on the exact commit, and a green pipeline.

If trial 1 or 3 shows a more open file or folder, answer 4 does not hold and this review must be repeated.

## 8. What I did not check

- I ran no installer, test or `rsync`.
- I did not check macOS, NFSv4 and Git Bash, except by reading.
- I did not audit dependencies, because the change adds none.
- I did not open `tests/golden/held-out/`, secrets, `.env` files or the user's settings files.

## Compliance checklist

- [x] OWASP Top 10 reviewed for the change
- [x] Authentication: not touched
- [x] Authorization: file modes, owner and group reviewed
- [x] Input validation: `--target` is checked before the first write
- [x] Secrets management: no secret in the change
- [x] Dependencies: none added
- [x] Security headers: not applicable
- [x] Logging: names are printed without control characters

## Gate Verdict: Security

**Gate:** security
**Executor:** security-engineer
**Date:** 2027-01-01
**Target:** T1030, commit `10a00572`

### Verdict: PASS

### Findings

| # | Severity | Category | Description | Recommendation |
|---|----------|----------|-------------|----------------|
| SEC-T1030-01 | SECURITY:LOW | security | The closed row of SEC-T1026-02 says more than the fix does | text R-1, in the same merge request |

### Conditions

None. The rows may be closed with the texts R-1 and R-2.

### Summary

The fixes do what the earlier reviews asked for, and no control becomes weaker. SEC-T1026-01 and SEC-T1026-04 stay open as LOW and are due in part C.

## VERDICT: PASS

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 1 | 0 | 1 |

The table counts new findings only. R-1 closes the one that remains.

### Justification

No finding above LOW is open. No Immutable Security Constraint is breached, and no required control is removed or weakened. The one LOW finding has its text, and its residue is already tracked as T636-L7.

### Conditions

None.

### Blockers

None.

### OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 0 new (SEC-T1026-01 and -04 stay open) |
| A02: Cryptographic Failures | Yes | 0 |
| A03: Injection | Yes | 0 |
| A04: Insecure Design | Yes | 1 (SEC-T1030-01) |
| A05: Security Misconfiguration | Yes | 0 |
| A06: Vulnerable Components | Yes | 0 (no dependency changed) |
| A07: Auth Failures | Yes | 0 (not touched) |
| A08: Data Integrity Failures | Yes | 0 |
| A09: Logging & Monitoring | Yes | 0 |
| A10: SSRF | Yes | 0 (the call of `ssh` in SEC-T1026-03 is closed) |

[VERDICT] gate=security | result=PASS | reviewer=security-engineer | artifact_ref=docs/artifacts/security-review-t1030-v1.md | target=10a00572 | date=2027-01-01
