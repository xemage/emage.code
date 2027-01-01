# Artifact: security-review-t1032-v2.md

> Immutable once produced; a revision is `security-review-t1032-v3.md`.

# Security review of T1032, second look (plan-242, part C)

**Date:** 2027-01-01
**Reviewed:** commit `80fb3b79`, only what changed since `d1ec6cd2`
**Based on:** security-review-t1032-v1.md; ADR-020; `docs/tasks/task-T1034.md`

I read the code and ran nothing. Results of trials come from the orchestrator.

## Answer

**CONDITIONAL_PASS.** The three findings of v1 are resolved. One new finding is `SECURITY:LOW` and older than this change. The change may be merged when the row of section 5 is in the debt file, or the finding is fixed.

| Finding | State | Basis |
|---|---|---|
| SEC-T1032-01 | Resolved | `close_to_other_writers` and `keep_modes`; trial 1 as named with `rsync`. The way without `rsync` is read only |
| SEC-T1032-02 | Resolved | `PROJECT_LOCAL` and `_root_only_drift`, links included; trial 2 as named |
| SEC-T1032-03 | Resolved | Item 60 and "By due point" are in, word for word; trial 4 as named |
| SEC-T1032-04 | New, LOW | Section 3 |

## 1. `scripts/install.sh`

| Function | Result |
|---|---|
| `close_to_other_writers` | Sound, and better than my text T-1: only our paths are closed, and a user's extra file keeps its mode. It follows no link, leaves the excluded names alone and writes nothing in a dry run. If a mode cannot be changed, a warning says so |
| `keep_modes` | Sound. A closed file stays closed, and write access for group and others is taken away. Links, kept paths and paths of another type are left out |
| `copy_kept_path` | `cp -rp` is right: the file is the user's own, so its mode is not ours to change |
| `guard_write_access`, `refuse_closed_folders`, `folder_is_open` | Sound. They only read, and run before the first write, in a dry run too. This answers my remark in section 4 of v1. The gap that is left is tracked as TD-T1032-01 |
| `has_old_version` | Right. A project with an `AGENTS.md` of its own no longer gets the sentence about old versions |
| `check_task_docs` | Right. It runs the merge as a dry run, and a failure stops the run before the first write |

## 2. `scripts/install-owned-tree.py`

- `sync_folders` answers my first remark of v1. The folder of a copy is written to disk before the original is replaced. An error of the file system does not stop the run.
- `announce` is right. It speaks only of files that get no copy, so it promises nothing that is not there yet. The note about a saved copy still comes after the copy.

## 3. New finding

### SEC-T1032-04. Two paths above the program folders keep write access for others

- **Severity:** SECURITY:LOW
- **Category:** A01 (Broken Access Control)
- **Location:** `install_mcp_server_runtime` in `scripts/install.sh`
- **What is wrong:** the fix for SEC-T1032-01 starts at `memory`, `security` and `handoff`. An existing `implementation/__init__.py` and the existing folders `implementation/` and `implementation/runtime/` keep their mode, also when others can write there.
- **What can happen:** Python runs `implementation/__init__.py` when one of our Python servers starts. Another user of the computer who can write there can put code into it, or put another folder in the place of `security`.
- **Why LOW:** it needs several users and a mode that was opened by hand or by an old release. A new install does not create such modes. This change did not cause it, and my text T-1 did not cover it either.
- **Fix:** close these paths too, or print a warning. In a project that a group shares on purpose, a warning is the better choice. So this is a row for later (section 5) and not a change for this merge.

```bash
# Before: an existing file keeps 0666
if [[ ! -f "$TARGET/implementation/__init__.py" ]]; then
  run touch "$TARGET/implementation/__init__.py"
fi
# After, as the last lines of the function: name what others can change (read only)
if [[ -n "$(find "$TARGET/implementation" "$TARGET/implementation/__init__.py" "$TARGET/implementation/runtime" \
    -prune ! -type l \( -perm -020 -o -perm -002 \) -print 2>/dev/null)" ]]; then
  echo "warning: other users can change files or folders in $(printable "$TARGET/implementation"); check their modes." >&2
fi
```

The code is not tried.

## 4. Guides and debt file

**No statement in the parts that I read weakens a protection.** They name the limits that matter:

- a changed file of ours is replaced without a copy
- the three program folders are replaced as a whole
- an older installer still deletes own files
- a lost record must be restored
- the copies can hold private text
- nobody has tried Antigravity, and only the first steps were seen in Codex

**Two sentences in `docs/wiki/quick-start.md` are a little too strong.** Both are optional, without a grade:

| Place | Why | Better |
|---|---|---|
| "Nothing the installer creates is group- or world-writable, whatever the source modes or your umask." | Without `rsync`, `--update` copies a kept file of the user, such as `_index/`, with its own mode | "No new file of emage.code is group- or world-writable, whatever the source modes or your umask. Your own files keep their mode." |
| "The installer writes through a temporary file or sibling and replaces the original in one step, so an interrupt leaves the old file or the new one, never a half-written one." | An install without `--update` on a computer without `rsync` copies `docs/` and the program files with plain `cp` | Add: "Exception: without `rsync`, an install without `--update` copies `docs/` and `implementation/runtime/` directly. After an interrupt there, run the same command again." For a half-written file in `docs/`, delete it first, because a file that exists is not replaced |

**One remark on `implementation/PREREQUISITES.md`** ("Tool names and agents"). An own agent file with tools of `playwright-local` now stays after an update. Please add: "Do not give it `browser_run_code_unsafe`, and remove the file when you are done." Optional.

**Debt file.** TD-T1032-01 and TD-T1033-01 are right, and their due points are fine. Item 60 is complete.

## 5. Text

A new row in "Open items" of `docs/tracked-debt.md`:

```markdown
| SEC-T1032-04 | — | SECURITY:LOW. An existing `implementation/__init__.py` and the existing folders `implementation/` and `implementation/runtime/` keep write access for group and others; the installer closes only `memory`, `security` and `handoff` below them. Another user of the computer could change code that our Python servers run. Older than T1032. Fix: close these paths, or print a warning (`security-review-t1032-v2.md`, section 3). | devops-engineer | On trigger: the next change to `install_mcp_server_runtime` in `scripts/install.sh`. Not a release condition |
```

## 6. What I did not check

- I ran no installer and no test. Trial 3 and the full suite were still running.
- Trial 1 was reported with `rsync`. I did not read the new tests for the way without it.
- I did not read the eight closed rows again.
- In `docs/wiki/mcp-servers.md` I did not read lines 201 to 214 and 290 to 476. In the setup guides and `implementation/PREREQUISITES.md` I read only the parts on install, update and own files.
- I did not open `tests/golden/held-out/`, secrets, `.env` files or the user's settings files.

## Gate Verdict: Security

**Gate:** security
**Executor:** security-engineer
**Date:** 2027-01-01
**Target:** T1032, commit `80fb3b79`

### Verdict: CONDITIONAL_PASS

### Findings

| # | Severity | Category | Description | Recommendation |
|---|----------|----------|-------------|----------------|
| SEC-T1032-01 | SECURITY:LOW | security | Program files that others can write | Resolved |
| SEC-T1032-02 | SECURITY:LOW | security | Unknown files in our own assistant folders | Resolved |
| SEC-T1032-03 | SECURITY:LOW | security | Two duties without a due point | Resolved |
| SEC-T1032-04 | SECURITY:LOW | security | Two folders and one file above the program folders keep write access for others | The row of section 5 |

### Conditions (if CONDITIONAL_PASS)

- [ ] The row for SEC-T1032-04, or its fix. Owner: orchestrator. Due: before the merge of part C
- [ ] The merge request number in the eight closed rows (from v1). Owner: orchestrator. Due: before the merge of part C
- [ ] Trial 3 gives the result named in v1, and the full suite and the pipeline are green. Owner: orchestrator. Due: before the merge of part C

No third look is needed if these are met without a further change of the code.

### Summary

The two lost protections are back, and the write access check closes a gap that I had only remarked on. What is left is small and older than this change.

## VERDICT: CONDITIONAL_PASS

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 4 | 3 | 1 |

### Justification

No finding above LOW is open, no Immutable Security Constraint is breached, and this change weakens no required control. It is not a PASS yet, because SEC-T1032-04 is not in the debt file and two results are still missing.

### Conditions

- SEC-T1032-04: owner=@orchestrator, remediation=the row of section 5 (the later fix: @devops-engineer), deadline=before the merge of part C
- Closed rows: owner=@orchestrator, remediation=merge request number, deadline=before the merge of part C
- Trial 3, suite and pipeline: owner=@orchestrator, remediation=results in the plan, deadline=before the merge of part C

### Blockers

None.

### OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 2 (SEC-T1032-01 resolved, SEC-T1032-04 open) |
| A02: Cryptographic Failures | Yes | 0 |
| A03: Injection | Yes | 0 |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 1 (SEC-T1032-02, resolved) |
| A06: Vulnerable Components | No (v1 found no dependency change; not checked again) | 0 |
| A07: Auth Failures | Yes | 0 (not touched) |
| A08: Data Integrity Failures | Yes | 1 (SEC-T1032-03, resolved) |
| A09: Logging & Monitoring | Yes | 0 |
| A10: SSRF | Yes | 0 |

[VERDICT] gate=security | result=CONDITIONAL_PASS | reviewer=security-engineer | artifact_ref=docs/artifacts/security-review-t1032-v2.md | target=80fb3b79 | date=2027-01-01
