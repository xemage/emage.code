# Security review of T1026, T1027 and the changed release document

**Date:** 2026-12-24
**Target:** `03e0f6b24caa2cc5300a02b3f54c0d255e3f684d` on `release/v14.0.0`, all changes since `6c333609`
**Based on:** `docs/tasks/task-T1021.md`; `docs/plans/plan-241-release-v14.md` (Addenda 7 to 9); `docs/artifacts/tech-lead-t1026-t1027-v1.md` and `-v2.md`; `docs/artifacts/tech-lead-release-v14-v1.md`; `docs/artifacts/qa-gate-release-v14-v1.md`; ADR-018

I read files and diffs and ran nothing. "Tried" means a trial of the orchestrator, the tech lead or QA. Paths are relative to the worktree.

## Gate Verdict: Security

**Gate:** security
**Executor:** security-engineer
**Date:** 2026-12-24
**Target:** T1026 (installer), T1027 (guides) and the changed release document, commit `03e0f6b2`

### Verdict: PASS

- **T1026 and T1027 may be merged from the security side.** The installer needs no change before the tag.
- **There are six new findings, all `SECURITY:LOW`.** Three of them are the tech lead's points S-1 to S-3. A LOW finding is not a condition, but it must be tracked. The rows for `docs/tracked-debt.md` are in section 6 and belong in the same merge request.
- **Three sentences should change before the tag,** because the release document is fixed once the tag is published. The texts are at SEC-T1026-01, -05 and -06.
- This review does not close the security gate of the release (T1021).

### Findings

| # | Severity | Category | Description | Recommendation |
|---|----------|----------|-------------|----------------|
| SEC-T1026-01 | SECURITY:LOW | security | S-1: a run with `rsync` opens a folder that the user closed to other users | one sentence in K-14 now, the installer later |
| SEC-T1026-02 | SECURITY:LOW | security | S-2: the name of the saved copy is checked first and written later | the installer later |
| SEC-T1026-03 | SECURITY:LOW | security | S-3: `rsync` takes a target such as `a:b` for another computer | the installer later |
| SEC-T1026-04 | SECURITY:LOW | security | A run can undo security settings of a project without naming them | the installer later |
| SEC-T1026-05 | SECURITY:LOW | security | The Rollback Plan sends users of Cline back to servers with known flaws | replace one sentence now |
| SEC-T1026-06 | SECURITY:LOW | security | Git does not ignore the saved copy of a file that it ignores | one sentence in the Quick Start now |

### Conditions

None.

## 1. T1026 and T1027

| Function in `scripts/install.sh` | Result |
|---|---|
| `guard_docs_types`, `refuse_other_type` | Right. They run before the first write, in a dry run too. A link in the place of `docs/` or one of its folders is refused before them. Names are printed without control characters. The temporary list is also deleted when the run stops |
| `merge_tree_preserve_existing` | Right. It overwrites nothing, and it leaves a link in the place of one of our files alone (tried). The check for links covers our whole `docs/`, because that has only one level of folders. A second level would need an addition to `docs_managed_paths` |
| `is_emage_instruction_file` | Right. In doubt the answer is no, also for a file that cannot be read. A wrong yes loses text (TL-T1026-03) but opens nothing |
| `save_own_instruction_file` | Right, except for SEC-T1026-02. The copy is never more readable than the original. If the copy fails, the run stops before the original is replaced |

**The guides** are right in what they say about Cline, the GitLab groups, a server entry of your own and the old servers. Adding an assistant without `--update` is the safer way, because `--update` deletes files. The secret scan shows no new hit.

## 2. The findings

### SEC-T1026-01. A run with `rsync` opens a closed folder (S-1)

- **Grade:** SECURITY:LOW, A01. Old: v13.0.0 does the same.
- **Place:** `scripts/install.sh:1258` for `docs/`; the same kind of call for the folders of the assistants at `:1013` and `:1063`.
- **Proof:** tried for `docs/` and the folders in it: mode 0700 before, 0755 after. With `--update` only `docs/` itself and `docs/tasks/` stay closed. For `.claude/`, `.github/`, `.opencode/`, `.cline/` and `.clinerules/` I read it in the code: `rsync -a` gives a folder the mode that it has in our clone.
- **What can happen:** other users of the computer can read files in it that are not closed themselves, for example a key in `.claude/settings.local.json`.
- **Why LOW:** four things must come together: a computer with several users, a project folder that they can enter, a folder in it that was closed by hand, and open files in that folder.
- **Fix later** (not tried): for `docs/`, `rsync -rl` in place of `-a`. For the folders of the assistants, put the old mode back after the copy, as `replace_tree_by_swap` does (`:1223`). Test both with mode 0700, with and without `rsync`.
- **Text now,** in the release document, directly before "(K-14)":

  ```text
  If you have closed a folder such as `docs/` to other users (mode 0700), check it after each run: with `rsync` the installer opens it again (SEC-T1026-01).
  ```

### SEC-T1026-02. The saved copy can be led through a link (S-2)

- **Grade:** SECURITY:LOW, A04. New with T1026, but of a known kind (T636-L7, K-14).
- **Place:** `scripts/install.sh:1716-1724`; without `rsync` also `:1277-1278`.
- **Proof:** read. The script looks for a free name, and `cp` writes a moment later. Someone who can write into the project can put a link there in between, and `cp` then writes to the place that the link names.
- **Why LOW:** this person can already change the files that your assistant starts. They gain more only if the installer runs as root, and the help text and K-14 say not to do that in such a folder.
- **Fix later:** make the copy as `_publish_new` in `scripts/merge-task-docs.py` does. It takes the name in one step, overwrites nothing and follows no link.

### SEC-T1026-03. A target such as `a:b` is taken for another computer (S-3)

- **Grade:** SECURITY:LOW, A03. Old: v13.0.0 does the same.
- **Place:** `scripts/install.sh:181`, and the calls of `rsync` at `:1021`, `:1072` and `:1266`.
- **Proof:** tried. `rsync` calls `ssh` for the computer `a`, and the run stops after `AGENTS.md` was replaced. `./a:b` works. A full path, as the guides show it, is not affected.
- **What can happen:** a connection to a computer that you did not mean. If it answers and has such a folder, our files are written there, and `--update` deletes files there (read, not tried). No file of your project is sent.
- **Why LOW:** only the person who runs the installer sets this value. The option is checked and only this form is missing, so I see no breach of the constraint on unchecked input.
- **Fix later** (not tried): refuse it, as the script already refuses a value that begins with `-`:

  ```bash
  case "${TARGET%%/*}" in
    *:*)
      echo "error: --target has a colon before the first '/', and rsync would take it for another computer." >&2
      echo "  For a folder with this name write ./<name>. Nothing was written." >&2
      exit 1 ;;
  esac
  ```

### SEC-T1026-04. A run can undo security settings of a project without naming them

- **Grade:** SECURITY:LOW, A01. Old. It is the security side of TL-T1026-02 and TL-T1026-09.
- **Place:** `scripts/install.sh:1021` and `:1311`.
- **Proof:** tried by the tech lead. A file at the path of one of ours is replaced without a message. `--update` deletes `.github/renovate.json` and `.github/SECURITY.md`, and its warning names only the folder.
- **What can happen:** a user has shortened the tool list of one of our agents in `.claude/agents/`. After the next run the agent has our longer list again. The new steps for adding an assistant end with such a run, and it prints nothing about this. Without `renovate.json` a project may get no automatic security updates.
- **Why LOW:** the guides say that a file at one of our paths is replaced, and Git shows the change. SEC-T1024-01, the same effect in Codex, is LOW too.
- **Fix later:** together with the two rows: name the file before it is replaced or deleted.

### SEC-T1026-05. The Rollback Plan sends users of Cline back to servers with known flaws

- **Grade:** SECURITY:LOW, A06. New.
- **Place:** `docs/releases/v14.0.0.md:299`, last sentence.
- **What is wrong:** it says "With Cline, also change the two versions of step 4 back by hand". The old versions have the flaws of MI-2 and MI-10, and the one in the old browser is used in attacks. With the other assistants the old installer brings these versions back by itself. In Cline nobody has to go back.
- **Why LOW:** it concerns only a rollback in Cline, and the plan names the flaws.
- **Text now,** in place of this sentence:

  ```text
  With Cline, keep the two new versions of step 4: the old ones have the flaws named in MI-2 and MI-10. Change one back only if it is the reason for your rollback (not tried).
  ```

### SEC-T1026-06. Git does not ignore the saved copy of a file that it ignores

- **Grade:** SECURITY:LOW, A05. New with T1026.
- **Place:** `docs/wiki/quick-start.md:67`; the name comes from `scripts/install.sh:1713`.
- **What can happen:** a user keeps private notes in a `CLAUDE.md` that `.gitignore` names. The copy is called `CLAUDE.md.before-emage-code`, so that entry does not cover it, and `git add -A` puts it into the next commit.
- **Why LOW:** the installer names the copy, and such a file seldom holds a secret.
- **Text now,** in the row of the Quick Start, after "even if you changed it":

  ```text
  . If Git ignores your own file, add the copy to `.gitignore` too, because it has another name
  ```

## 3. Grades for the points of the other gates

| Point | Grade | State | Why |
|---|---|---|---|
| S-1 | SECURITY:LOW | open, SEC-T1026-01 | section 2 |
| S-2 | SECURITY:LOW | open, SEC-T1026-02 | section 2 |
| S-3 | SECURITY:LOW | open, SEC-T1026-03 | section 2 |
| TL-T1020-01 with QA-T1019-02 | SECURITY:MEDIUM | closed: step 4, MI-2, MI-10, `docs/wiki/cline-setup.md:135` | The document said that the update installs the new servers. In Cline it does not, so a user kept a browser with a flaw that is used in attacks and believed it was gone. Not HIGH: the text adds no flaw, nobody is worse off than with v13.0.0, and the Cline guide already said that the entries are merged by hand |
| TL-T1020-02 | SECURITY:LOW | closed: MI-1, the point on Opencode | A limit looked tighter than it is. It concerns only a server that the user decides to keep |
| TL-T1020-03 | SECURITY:LOW | closed: MI-5, `docs/wiki/mcp-servers.md:48` | The same point as SEC-T1021-03, with the same grade |
| TL-T1020-04 | SECURITY:LOW | closed: MI-2, last point | "Stay allowed" sounded as if the three tools were old. The line that blocks them was already there |
| QA-T1019-03 | SECURITY:LOW | closed: MI-2, `implementation/PREREQUISITES.md:229` | The advice stopped the server, so it opened nothing. The old setting never limited anything in our entry, and the new text says so |

One thing is left of TL-T1020-01: the installer itself says nothing about Cline's own configuration. The next new server version would meet the same gap. Section 6 has a row for it.

## 4. SEC-T1021-02 and SEC-T1021-03

Both findings are from T1021, version 1.

- **SEC-T1021-03 is closed.** My text stands word for word in MI-5 and in `docs/wiki/mcp-servers.md:48-50`.
- **SEC-T1021-02 is closed.** The example with version 2.5.0 and the line "What comes back" stand word for word. Two sentences differ from mine: the numbers (section 5), and who can use a server that you keep. The second one is more exact than mine, because on Claude Code the built-in agents can use such a server too. Both are right.

## 5. The changed wording

It is right, and it is clear enough as a warning. No change is needed.

- **The numbers are right:** 25 for `mcp-server-git` 2026.10.10, five of them critical, and six for `filesystem` 2.4.0. "Apply to" means that the version is in the range that an advisory names. Three of the six also need an option that our entry did not set. The step is the same: change the version.
- **"A program that the repository names" is better than my "a program of its own".** The repository names the program in one of its files, for example `.git/config`.
- **The warning says what a reader needs:** what can happen, how serious it is, and which version helps. The link to the vendor's list is needed, because the two general databases did not have these advisories.

## 6. `docs/tracked-debt.md`

- Nothing was closed, narrowed, regraded or moved to a later date. The seven new rows are right. The changed sentence at `:20` is right and agrees with K-18.
- I agree that TL-T1026-02 and TL-T1026-03 are not security findings. The security side of -02 and -09 has its own id, SEC-T1026-04.
- My findings need no change of the installer before the tag, so the rows TL-T1026-02 to -05 and -09 do not become due.

**Missing: five rows**

```markdown
| SEC-T1026-01 | — | SECURITY:LOW. With `rsync`, a run of `scripts/install.sh` gives `docs/`, the folders in it and the folders of the assistants the mode that they have in the clone. A folder that the user closed (0700) is then open again (tried for `docs/`, read for the others; old). Wanted: `rsync -rl` in place of `-a` for `docs/`; for the others the old mode put back, as `replace_tree_by_swap` does. | devops-engineer | On trigger: the next change of `scripts/install.sh`. Not a release condition |
| SEC-T1026-02 | — | SECURITY:LOW. `save_own_instruction_file` looks for a free name and writes the copy a moment later, so someone who can write into the project can lead it through a link (same kind as T636-L7). Wanted: a copy made as `_publish_new` in `scripts/merge-task-docs.py` does it. | devops-engineer | On trigger: the next change of `scripts/install.sh`. Not a release condition |
| SEC-T1026-03 | — | SECURITY:LOW. `rsync` takes a relative `--target` with a colon before the first `/`, such as `a:b`, for another computer and calls `ssh`; the run stops after `AGENTS.md` was replaced (tried; old). Wanted: refuse it before the first write and name the form `./a:b`. | devops-engineer | On trigger: the next change of `scripts/install.sh`. Not a release condition |
| SEC-T1026-04 | — | SECURITY:LOW. The security side of TL-T1026-02 and TL-T1026-09. A run brings back the full tool list of an agent file that the user has shortened, and `--update` deletes `.github/renovate.json` and `.github/SECURITY.md`; no message names the file. Wanted: as in those two rows. An old `prepare-release` of our own must still be removed. | devops-engineer | On trigger: the next change of `scripts/install.sh`, with TL-T1026-02 and TL-T1026-09. Not a release condition |
| TL-T1020-01 | — | SECURITY:LOW, what is left. The installer does not say that Cline reads only its own configuration, so a new server version reaches Cline only by hand. The guides say it. Wanted: a note when `cline` is installed or updated. | devops-engineer | On trigger: the next change of `scripts/install.sh`. Not a release condition |
```

**Missing: a reason in SEC-T950-01 and SEC-T950-02.** Both are "Due now". By the file's own words they are then done in the next merge request that touches the script, and T1026 touches it. They can wait until after the release: T1026 changes none of the five texts that the tests pin, none of their calls, and no line for Pi or Gemini CLI. This is my ruling under rule 1 of the file. In both rows, after "the five pinned bodies did not change", add:

```text
; T1026 changed the script again before v14.0.0, but not the five bodies, their calls or the `.pi` and `.gemini` lines, so both items wait for the first change of the script after v14.0.0 (plan-241 Addendum 7, `security-review-t1026-t1027-v1.md`)
```

## 7. What I read and what I did not check

- **Read in full:** the diff of `scripts/install.sh` and the helper functions that it uses; the diff of the tests; the changed words of the guides and of the debt file; the release document and its diff; both reviews of the tech lead on T1026 and T1027; plan-241 Addenda 7 to 9.
- **Read in part:** the QA report (checks, QA-T1019-01 to -06) and the tech lead's review of the release (sections 1 to 9, TL-T1020-01 to -05).
- **Taken from others:** all trials and the secret scan.
- **Not checked:** no installer, test, server or assistant was run by me, and none of the fixes above was tried. The effect of SEC-T1026-01 on the folders of the assistants is read, not tried. I did not read the vendor's advisories again today.
- **Not opened:** `tests/golden/held-out/`, secrets, `.env` files and the user's settings files.

## VERDICT: PASS

### Findings Summary

| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 1 | 1 | 0 |
| LOW | 10 | 4 | 6 |

The table counts SEC-T1026-01 to -06 and the five closed points of section 3.

### Justification

No finding above LOW is open. No Immutable Security Constraint is breached, and the change removes or weakens no required control. The six LOW findings are tracked with the texts and rows above.

### OWASP Coverage

| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | Yes | 2 (SEC-T1026-01, -04) |
| A02: Cryptographic Failures | Yes | 0 |
| A03: Injection | Yes | 1 (SEC-T1026-03) |
| A04: Insecure Design | Yes | 1 (SEC-T1026-02) |
| A05: Security Misconfiguration | Yes | 1 (SEC-T1026-06) |
| A06: Vulnerable Components | Yes | 1 (SEC-T1026-05) |
| A07: Auth Failures | Yes | 0 |
| A08: Data Integrity Failures | Yes | 0 |
| A09: Logging & Monitoring | Yes | 0 |
| A10: SSRF | Yes | 0 |
