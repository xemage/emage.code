# Artifact: security-review-t1032-v1.md

> Immutable once produced; a revision is `security-review-t1032-v2.md`.

# Security review of T1032: one method for all assistant folders (plan-242, part C)

**Date:** 2027-01-01
**Reviewed:** commit `d1ec6cd2` on `develop` `57824cd8`
**Based on:** ADR-020; `docs/artifacts/security-review-t1029-tracked-debt-v1.md` (section 4, R1 to R9); `docs/artifacts/security-review-t1030-v1.md` (section 4); `docs/tasks/task-T1034.md`; `docs/tasks/task-T1032.md`

I read the code and ran nothing. "Tried" means a trial of the orchestrator.

## Answer

**CONDITIONAL_PASS.** The change may be merged when the three texts of section 8 are in. All three findings are `SECURITY:LOW`.

| Question | Answer |
|---|---|
| 1. R1 to R9 | Met (section 1) |
| 2. `install-owned-tree.py` | Sound. No finding, two remarks (section 2) |
| 3. The list of checksums | A wrong entry can delete a user's file only in narrow limits. The full check does not run in CI (SEC-T1032-03) |
| 4. `install.sh` | The removed protections are replaced. One effect was lost: write access of others to existing program files (SEC-T1032-01) |
| 5. CI runs code of v8, v13 and v14 | Acceptable (section 5) |
| 6. The parity test | The control is still needed (SEC-T1032-02) |
| 7. The closed rows | May be closed, SEC-T1026-01 and -04 included, with the merge request number (section 7) |

## 1. R1 to R9

Places without a file name are in `scripts/install-owned-tree.py`.

| | Met | Place |
|---|---|---|
| R1. Content decides, not the manifest | Yes | `is_shipped`, `plan_replacement`, `plan_retired` (`:117`, `:365`, `:397`). The manifest in the project is never read. An own `prepare-release` stays (tried) |
| R2. The first update names files | Yes | `plan_replacement` and `save_copy` (`:376`, `:612`). The file is saved as well |
| R3. Old files of ours are noticed | Yes | `plan_retired` (`:397-411`). Removed if unchanged, otherwise named |
| R4. Record and manifest are untrusted | Yes | `may_own`, `record_problem`, `load_record` (`:215`, `:286`, `:305`). `.clinerules/` has its own rule (`:64`, `:219`). MCP files are taken out by name (`:155`, `:165`). A broken record stops the run |
| R5. The user's files are not touched or named | Yes | `OWNED_DIRS` (`:58`). Settings, workflows and `CODEOWNERS` are in none of these folders |
| R6. No write through a link, one step, checks first | Yes | `inspect`, `atomic_write` (`:237`, `:553`); `copy_in_one_step` and the block `CHECKING` in `scripts/install.sh`. One remark in section 4 |
| R7. Closed stays closed | Yes | `set_access`, `make_private_dirs` (`:531`, `:603`); `rsync -rl` and `keep_folder_modes` in `scripts/install.sh` |
| R8. Back and forward again | Yes | `is_shipped` also counts when a record exists (`:371`, `:406`). Tried with and without `--update` |
| R9. A stopped run is visible | Yes | `refuse_conflicts`, `main` (`:491`, `:718`, `:734`); the sentence in `swap_cleanup` of `scripts/install.sh` |

## 2. `scripts/install-owned-tree.py`

| Point | Result |
|---|---|
| The record as input | 1 MiB at most, no double keys, a fixed shape, and only paths that `may_own` allows. The path rule excludes `..`, hidden names and control characters |
| What a manipulated record can do | It can name a user's file in a folder such as `agents/`, with its checksum, and the next run removes that file. Whoever can write the record can also delete the file, so nothing is gained. Settings and workflows cannot be reached |
| Links | Every part of a path is looked at without following it, again just before each write. Files are opened with `O_NOFOLLOW`. The write replaces a link and does not follow it |
| Races | Between the last look and the write a small gap is left for folders on the way, and a change that the user makes in the same moment can be lost. This is the accepted residue T636-L7 and K-14 |
| Modes of replaced files | 0600 until complete. Then the mode of our source, less what the old file did not allow to group or others. If the group or the access list cannot be kept, others lose access |
| Saved copies | Never more readable than the original. New folders for them are 0700. A taken name is never used, a link included. Access lists of macOS and NFSv4 are not checked, as before |
| Names in messages | Only printable ASCII |
| Size of what it reads | The record is limited. A user's file at one of our paths is read whole. A very large one could only stop the user's own run |
| An interrupted run | All copies come before the first replacement, and the record comes last. Each file is old or new, and the next run adopts what is done |

**Two remarks without a grade:**

- The content of a saved copy is synced to disk, but its folder is not. After a power loss some file systems could keep the new file and lose the name of the copy. `_fsync_dir` in `scripts/merge-task-docs.py` shows how to avoid this. Optional.
- After a kill, a hidden file that ends in `.tmp` can remain. It is closed (0600), or already has the final mode, and does no harm.

## 3. The list `scripts/shipped-files-v5-v14.json`

**Can a wrong entry delete a user's file?** Yes, but only if all of this is true: the path is in one of our folders, the user's file is at exactly this path, its content has exactly this checksum, and we do not ship the path any more. If we still ship it, the file is replaced without a copy. The run prints each removed file. A replaced file is not named if there is no record.

**Who would notice?**

- The test with the pin fails if only the list changes. Someone who changes the list and the pin together is seen only in the review.
- The full comparison with the tags is in `test_it_equals_the_release_tags`. In CI it is skipped, because the job does not fetch all 35 tags.
- For this commit the comparison was run: equal to all 35 tags, 310 files, 1,136 versions.

The list lies in our repository beside the script. Whoever can change it can also change the script, so it opens no new way.

### SEC-T1032-03. Two duties have no place where they are due

- **Severity:** SECURITY:LOW
- **Category:** A08 (Data Integrity Failures)
- **Location:** `tests/functional/test_shipped_files.py:41-46`; `docs/tracked-debt.md`, closed row TL-T1034-03
- **What is wrong:** nothing says when the full comparison of the list must run again. Also, what the next release document must say stands only in a closed row and in ADR-020.
- **What can happen:** a changed list with a changed pin passes CI. Users who go back to an older version are not told that its installer deletes their own files.
- **Why LOW:** a review comes before every merge, and the list was correct on this commit.
- **Fix:** text T-3.

## 4. `scripts/install.sh`

**The checks before the first write** are in one block between `CHECKING=1` and `CHECKING=0`. They cover all selected assistants, the MCP files, both instruction files, `docs/`, the three program folders and the task ledgers.

One remark without a grade: a `docs/` or `implementation/` that the user may not write in is not found there. The run then stops after the assistant folders are done. Every file is complete, and the same command can be run again.

**The removed protections**

| Removed | Replaced by | Still needed? |
|---|---|---|
| The lists of kept names | `OWNED_DIRS`. The helper touches nothing outside these folders | No |
| `withhold_authoring_only` | The helper does not write these commands, and removes an old one only if its content is ours | No |
| Its protection of the source itself (SEC-T725-01) | `same_folder` and the check in `plan` (`:414`, `:465`) | No |
| The check of `authoringOnly` against kept names (SEC-T725-02) | `may_own` for every path of our manifests (`:177`) | No |
| `is_emage_instruction_file` | The record in the root folder. In doubt the file is saved | No |
| `rsync -a` in `implementation/runtime/` | `rsync -rl` | **One effect is lost,** see below |

**The three folders in `implementation/runtime/`** keep their modes now, with and without `rsync`. This was open in `security-review-t1030-v1.md`, section 4.

### SEC-T1032-01. Program files that others can write stay writable

- **Severity:** SECURITY:LOW
- **Category:** A01 (Broken Access Control)
- **Location:** `copy_tree_into` and `sync_tree_into` in `scripts/install.sh` (`rsync_args=(-rl --checksum --chmod=go-w ...)`)
- **What is wrong:** with `-a`, each run also took write access for group and others from files that were there already. Without `-p`, `rsync` uses `--chmod` only for new files. So a file in `memory/`, `security/` or `handoff/` with mode 0666 keeps it. I named `-rl` for `docs/` and did not think of this effect for programs.
- **What can happen:** another user of the computer changes a Python file that your assistant starts, and an update does not repair its mode.
- **Why LOW:** the installer itself never creates such a file now. It needs several users, a folder that they can enter, and a file that was opened earlier by hand or by an old release. In the assistant folders the helper still repairs our own files (`:357`, `:660`).
- **Fix:** text T-1. Read, not tried; trial 1 shows it.

Folders in the assistant trees that a group can write in also stay as they are. That is D6 of ADR-020, which the user accepted.

## 5. Old releases in the CI job with the Docker socket

Acceptable, no finding.

- The job already runs the code of every merge request branch. Old code from our own protected tags gives nobody a new power.
- It already ran v8.0.0 and v10.0.0 before this change.
- The new fetches use the same check of the CA file as the old ones.
- The archives are unpacked with the filter `data`, into a temporary folder, and the old installers write only there. They start no server and use no Docker.

The comment in `tests/functional/test_shipped_files.py:45` says "three tags only". The job fetches four. Please correct it when the file is next changed.

## 6. The parity test

### SEC-T1032-02. An unknown file in our own assistant folders is no longer reported

- **Severity:** SECURITY:LOW
- **Category:** A05 (Security Misconfiguration)
- **Location:** `tests/functional/test_root_install_parity.py:104-117`, `:201-203`
- **What is wrong:** until now every file in these folders of our root that we did not generate failed the test, unless it was declared. Now only an old file of ours fails.
- **What can happen:** an extra agent file with a wide tool list, a rule or an Opencode plugin in our root is loaded by every assistant that works on this repository. No generator and no other check that I know of looks at it.
- **Why LOW:** the file must come through a merge request, and a reviewer can see it there.
- **Why the control is still needed:** ADR-020 protects the files of users in **their** projects. Our root is no such project: `AGENTS.md` says that nothing in these folders is written by hand. The reason in the old test was "an update deletes it". The reason now is "an assistant loads it".
- **Fix:** text T-2.

## 7. The closed rows in `docs/tracked-debt.md`

| Row | Ruling |
|---|---|
| SEC-T1026-01 | May be closed. Existing folders keep their mode in all seven assistant folders and in the three program folders, with and without `rsync` (tried) |
| SEC-T1026-04 | May be closed. A shortened tool list is saved and named, and with a record named. `SECURITY.md` and `renovate.json` stay. An old `prepare-release` of ours is removed |
| TL-T1026-02, TL-T1026-09 | I agree |
| TL-T1026-03 | I agree. The place for own rules is part of T1033 |
| TL-T1034-01, TL-T1034-02 | I agree |
| TL-T1034-03 | I agree. Its duty for the release document moves to item 60 (T-3) |

The additions to the closed rows TL-T1026-05 and SEC-T1026-02 are right. The eight new rows need the merge request number in place of `!NNN` before the merge (rule 2).

## 8. Texts

**T-1. `scripts/install.sh`** (SEC-T1032-01). A new function before `copy_tree_into`:

```bash
# Takes write access for group and others from everything in $1, a folder of implementation/runtime/, except
# the names $2.. (SEC-005, SEC-T1032-01): without -p, rsync leaves it on a file that exists. Follows no link.
close_to_other_writers() {
  local dest="$1" e
  shift
  local skip=()
  for e in "$@"; do
    if [[ -n "$e" ]]; then skip+=(-name "$e" -prune -o); fi
  done
  run find "$dest" ${skip[@]+"${skip[@]}"} ! -type l \( -perm -020 -o -perm -002 \) -exec chmod go-w {} +
}
```

And as the last line of both `copy_tree_into` and `sync_tree_into`:

```bash
  close_to_other_writers "$dest" ${excludes[@]+"${excludes[@]}"}
```

With a test: a program file with mode 0666 has 0644 after a run, with and without `rsync` and `--update`; one with 0600 keeps 0600; a file in `_index/` keeps its mode.

**T-2. `tests/functional/test_root_install_parity.py`** (SEC-T1032-02). In place of `_root_only_drift`:

```python
# What may lie in our own root beside the files that we generate.
PROJECT_LOCAL = {
    ".claude": ("settings.json", "settings.local.json"),
    ".github": ("workflows", "ISSUE_TEMPLATE", "PULL_REQUEST_TEMPLATE.md", "PULL_REQUEST_TEMPLATE", "CODEOWNERS",
                "dependabot.yml", "dependabot.yaml", "FUNDING.yml", "copilot-instructions.md"),
}


def _root_only_drift(fresh: Path, root: Path) -> set[str]:
    """Files in the assistant folders of our root that a fresh install does not have. The installer leaves a
    file that it does not know (ADR-020), but every assistant that works on this repository would load an extra
    agent, rule or plugin, so it fails here until it is removed or declared (SEC-T1032-02)."""
    drift: set[str] = set()
    for tree in TREES:
        for rel in _files_under(root / tree) - _files_under(fresh / tree):
            if rel.split("/", 1)[0] not in PROJECT_LOCAL.get(tree, ()):
                drift.add(f"{tree}/{rel}")
    return drift
```

In `test_missing_and_retired_files_are_drift`, add `".clinerules/hand-written.md"` to the expected set. Remove imports that are no longer used. In the text at the top, in place of the point "a root-only file is drift when ...":

```text
* a root-only file in an assistant folder is drift unless ``PROJECT_LOCAL`` names it: a refresh may leave it, but
  an assistant would load it.
```

`compute_drift` then also covers `.agents/` and `.codex/`, which the old test did not. Its first line becomes:

```python
    """Root paths that a refresh would add, change or delete, and files there that emage.code did not generate."""
```

**T-3. `docs/tracked-debt.md`** (SEC-T1032-03). A new row after item 59:

```markdown
| 60 | ADR-020 in the next release. **(a)** The release document says: the assistant folders keep the user's own files; the first update saves what it cannot recognise below `.emage-code-saved/`; the records `.emage-code-files.json` belong under version control; some runs stop now that went through before; the installer of v14.0.0 and older still deletes own files when someone goes back; a `--target` with a colon before the first `/` is refused (TL-T1034-03). **(b)** On the release commit, in a clone with all release tags, `python3 scripts/build-shipped-files.py --check` reports the list as equal to the 35 tags; CI skips this comparison, because it does not have all tags. A release condition. Point (b) recurs while the list exists. | T1032, T1034 (SEC-T1032-03) |
```

And in "By due point", in place of ", and what TD-T1009-01 asks of the release document while it is open.":

```text
, what TD-T1009-01 asks of the release document while it is open, and item 60.
```

**For T1033 (guides), not a condition of this merge.** A saved copy can hold private text, and an entry in `.gitignore` for the original does not cover it (as SEC-T1026-06). One sentence in the Quick Start:

```text
Look at the copies in `.emage-code-saved/` before you commit. If Git ignores your original file, add its copy to `.gitignore` too, or delete the copy when you no longer need it.
```

## 9. Trials

1. Set a file in `implementation/runtime/security/` to 0666 and run with `rsync`, with and without `--update`. Expected before T-1: it stays 0666. After T-1: 0644. A file with 0600 stays 0600 in both.
2. Put an extra `.claude/agents/extra.md` and an extra `.opencode/plugin/x.js` into a copy of our root. Expected after T-2: the parity test names both. Without them it passes on our root, `.agents/` and `.codex/` included.
3. Kill a first update from v14.0.0 with SIGKILL while it writes, then run it again. Expected: the end state of a run without a break, and the saved copy is there.
4. Change one checksum in the list. Expected: the pin test fails.
5. The full suite in a clean worktree on the final commit, and a green pipeline.

If trial 1 shows that `rsync` already takes the write access away, T-1 is not needed and the finding is closed.

## 10. What I did not check

- I ran no installer, test or `rsync`, and my texts are not tried.
- I read only part of the 1,136 checksums. I rely on the comparison with the 35 tags.
- I read the helper, the changed parts of `scripts/install.sh`, `scripts/build-shipped-files.py`, the debt file, the CI change and four of the changed test files. I did not read every other changed test.
- macOS and NFSv4 are checked only by reading.
- I did not open `tests/golden/held-out/`, secrets, `.env` files or the user's settings files.

## Compliance checklist

- [x] OWASP Top 10 reviewed for the change
- [x] Authentication: not touched
- [x] Authorization: modes, owner, group and access lists reviewed
- [x] Input validation: the record and the project are treated as untrusted
- [x] Secrets management: no secret in the change
- [x] Dependencies: none added
- [x] Security headers: not applicable
- [x] Logging: messages hold names only, without control characters

## Gate Verdict: Security

**Gate:** security
**Executor:** security-engineer
**Date:** 2027-01-01
**Target:** T1032, commit `d1ec6cd2`

### Verdict: CONDITIONAL_PASS

### Findings

| # | Severity | Category | Description | Recommendation |
|---|----------|----------|-------------|----------------|
| SEC-T1032-01 | SECURITY:LOW | security | Existing program files that others can write stay writable with `rsync` | T-1 |
| SEC-T1032-02 | SECURITY:LOW | security | An unknown file in our own assistant folders is no longer reported | T-2 |
| SEC-T1032-03 | SECURITY:LOW | security | The full check of the list and the duties for the release document have no due point | T-3 |

### Conditions (if CONDITIONAL_PASS)

- [ ] T-1 with its test, and trial 1. Owner: devops-engineer. Due: before the merge of part C
- [ ] T-2, and trial 2. Owner: devops-engineer. Due: before the merge of part C
- [ ] T-3, and the merge request number in the eight rows. Owner: orchestrator. Due: before the merge of part C

If the texts are taken over and trials 1 and 2 give the named results, no second review is needed.

### Summary

The new method protects the files of users better than the old one, and it meets R1 to R9. Two smaller protections were lost on the way and come back with T-1 and T-2.

## VERDICT: CONDITIONAL_PASS

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 3 | 0 | 3 |

### Justification

No finding above LOW is open, and no Immutable Security Constraint is breached. The two lost protections (SEC-T1032-01, SEC-T1032-02) are not controls that the security guidelines require by name, so this is not a FAIL. It is not a PASS, because they should come back in the same merge request.

### Conditions

- SEC-T1032-01: owner=@devops-engineer, remediation=T-1 and trial 1, deadline=before the merge of part C
- SEC-T1032-02: owner=@devops-engineer, remediation=T-2 and trial 2, deadline=before the merge of part C
- SEC-T1032-03: owner=@orchestrator, remediation=T-3, deadline=before the merge of part C

### Blockers

None.

### OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 1 (SEC-T1032-01) |
| A02: Cryptographic Failures | Yes | 0 |
| A03: Injection | Yes | 0 |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 1 (SEC-T1032-02) |
| A06: Vulnerable Components | Yes | 0 (no dependency changed) |
| A07: Auth Failures | Yes | 0 (not touched) |
| A08: Data Integrity Failures | Yes | 1 (SEC-T1032-03) |
| A09: Logging & Monitoring | Yes | 0 |
| A10: SSRF | Yes | 0 |

[VERDICT] gate=security | result=CONDITIONAL_PASS | reviewer=security-engineer | artifact_ref=docs/artifacts/security-review-t1032-v1.md | target=d1ec6cd2 | date=2027-01-01
