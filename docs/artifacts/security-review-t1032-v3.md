# Artifact: security-review-t1032-v3.md

> Immutable once produced; a revision is `security-review-t1032-v4.md`.

# Security review of T1032, file modes without rsync (plan-242, part C)

**Date:** 2027-01-01
**Reviewed:** commits `91ecf476` and `af929e58` on `fcb5568f`, only what changed since `80fb3b79`
**Based on:** security-review-t1032-v2.md

I read the code and ran nothing. What the pipeline showed comes from the orchestrator.

## Answer

**CONDITIONAL_PASS.** No new finding. What is left is the proof: the full suite, a green pipeline and trial 3.

| Condition of v2 | State |
|---|---|
| The row for SEC-T1032-04 | Met. It is in "Open items" |
| The merge request number in the eight closed rows | Met. All eight name !782 |
| Trial 3, full suite, pipeline | Open. I have no result of trial 3, and the suite was still running |

**Correction to v2.** I called SEC-T1032-01 resolved and said that I had only read the way without `rsync`. On Alpine it was not resolved: a closed program file (0600) became 0644, and the warning did not come. I did not see either defect when I read the code. The finding is now resolved in the code, and the pipeline has to confirm it.

## 1. The functions

All are in `scripts/install.sh`.

| Function | Result |
|---|---|
| `close_to_other_writers` | Sound. The second look at the modes decides on the warning, so it no longer depends on the exit code of `find` or `chmod`. A scan that fails gives the warning too |
| `copy_in_one_step` | Sound. The new file is 0600 until it is complete, and the old mode comes back without write access for group and others. If the old mode cannot be read, the file stays 0600, which is the safe side. For a new MCP configuration nothing changes: there is no old file, so the normal mode is used |
| `copy_over_existing` | Sound. No file that exists is given to `cp` any more, so it no longer matters how a `cp` treats modes. Excluded names stay out |
| `mode_of`, `keep_modes` | Sound. `mode_of` only takes the reading of the mode into one place |
| `copy_tree_into` | Right order: clear the way, copy, then close |

The other uses of `cp` copy to a place where no file is, so the same defect is not there.

## 2. The two questions

**Owner and group of a replaced file: acceptable, no finding.**

- The new file belongs to whoever runs the installer, as with `rsync` without `-o` and `-g`.
- Its group can be another one. That group then gets the read access that the old group had. These files are our public program text, so nothing private becomes readable. Write access is always taken away.
- If root runs the installer over a user's file with mode 0600, the user can no longer read it. The server then does not start. This is a fault that fails on the safe side, and the same happens with `rsync`.
- Files that can hold something private do not go this way: the helper keeps owner, group and access list, or closes the file.

**The two link checks in `copy_over_existing`: harmless, but they are no second protection.**

`make_way_for_source` has removed every link before, so no test can notice them. If someone puts a link there in the moment between, the check on `$dest/$rel` skips the path, and `cp` then gets it and can write through the link. This moment needs another user who can already write in the folder. It belongs to the accepted residue T636-L7, as in v1.

You can leave the checks as they are. This form would protect, because `copy_in_one_step` replaces a link and does not follow it (optional, not tried):

```bash
    if [[ -L "$p" || ! -f "$p" ]]; then continue; fi
    if [[ ! -L "$dest/$rel" && ! -f "$dest/$rel" ]]; then continue; fi
    skip+=("$rel")
    if [[ -L "$dest/$rel" ]] || ! cmp -s -- "$p" "$dest/$rel"; then run copy_in_one_step "$p" "$dest/$rel"; fi
```

## 3. One remark without a grade

`copy_in_one_step` and `keep_modes` first set the old mode and then take the write access away. If the old mode was 0666, the new file is open to others for a very short time. Someone who opens it in that moment can still write to it later. Only a user who could already write to the old file gains from this, so I give it no grade. One step avoids it (optional, not tried):

```bash
# copy_in_one_step
if [[ -n "$mode" ]]; then chmod "$(printf '%04o' $((8#$mode & ~8#022)))" "$tmp"; fi
# keep_modes
if [[ -n "$mode" ]]; then chmod "$(printf '%04o' $((8#$mode & ~8#022)))" "$new/$rel"; fi
```

## 4. Documents

- The row for SEC-T1032-04 and the three text corrections of v2 are in as proposed.
- The wording on the first install is right in `README.md`, `docs/wiki/quick-start.md` and `implementation/README.md`: a file in the way is saved and named, or the run stops.
- Optional: in the table of `docs/wiki/quick-start.md`, the name `<name>.emage-new.<random>` now also holds for a program file in `implementation/runtime/` that an install without `rsync` and without `--update` replaces.

## 5. What I did not check

- I ran nothing. That Alpine's `cp` makes a new file is inferred by the orchestrator. The fix does not depend on it.
- I did not read the new tests, plan-242 Addendum 3 or the 26 refreshed files of our root. For the root I rely on the parity test, which is part of the full suite.
- I did not open `tests/golden/held-out/`, secrets, `.env` files or the user's settings files.

## Gate Verdict: Security

**Gate:** security
**Executor:** security-engineer
**Date:** 2027-01-01
**Target:** T1032, commit `af929e58`

### Verdict: CONDITIONAL_PASS

### Findings

| # | Severity | Category | Description | Recommendation |
|---|----------|----------|-------------|----------------|
| SEC-T1032-01 | SECURITY:LOW | security | Modes of program files | Resolved in the code; the pipeline confirms it |
| SEC-T1032-02 | SECURITY:LOW | security | Unknown files in our own assistant folders | Resolved (v2) |
| SEC-T1032-03 | SECURITY:LOW | security | Two duties without a due point | Resolved (v2) |
| SEC-T1032-04 | SECURITY:LOW | security | Two folders and one file above the program folders keep write access for others | Tracked as debt, on trigger |

### Conditions (if CONDITIONAL_PASS)

- [ ] The full suite and the pipeline are green on the final commit, the job on Alpine without `rsync` included. Owner: orchestrator. Due: before the merge
- [ ] Trial 3 gives the result named in v1, and it stands in the plan. Owner: orchestrator. Due: before the merge

No further look is needed if these are met, also if the optional code of sections 2 and 3 is taken over as written.

### Summary

The pipeline found what my reading did not. The fix no longer depends on how `cp` or `find` behave on a system, and that is the right way.

## VERDICT: CONDITIONAL_PASS

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 4 | 3 | 1 (tracked) |

### Justification

No finding above LOW is open, and the one that remains is tracked. No Immutable Security Constraint is breached, and no required control is weakened. It is not a PASS yet, because the last proof for SEC-T1032-01 is the pipeline, and its result is missing.

### Conditions

- SEC-T1032-01: owner=@orchestrator, remediation=green suite and pipeline on the final commit, deadline=before the merge
- Trial 3: owner=@orchestrator, remediation=result in the plan, deadline=before the merge

### Blockers

None.

### OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 2 (SEC-T1032-01 resolved, SEC-T1032-04 tracked) |
| A02: Cryptographic Failures | No (not touched) | 0 |
| A03: Injection | Yes | 0 |
| A04: Insecure Design | Yes | 0 |
| A05: Security Misconfiguration | Yes | 1 (SEC-T1032-02, resolved in v2) |
| A06: Vulnerable Components | No (not touched) | 0 |
| A07: Auth Failures | No (not touched) | 0 |
| A08: Data Integrity Failures | Yes | 1 (SEC-T1032-03, resolved in v2) |
| A09: Logging & Monitoring | Yes | 0 |
| A10: SSRF | No (not touched) | 0 |

[VERDICT] gate=security | result=CONDITIONAL_PASS | reviewer=security-engineer | artifact_ref=docs/artifacts/security-review-t1032-v3.md | target=af929e58 | date=2027-01-01
