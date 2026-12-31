# Artifact: independent-check-t1022-v1.md

> Immutable once produced; a revision is `independent-check-t1022-v2.md`.

# Independent check of the release files for v14.0.0 (T1022)

**Date:** 2026-12-31. **Checker:** tech-lead.

**Commit covered:** `4ee6a6a5740c9467c69a57d9601f6f40291e5d70`. It holds the document at `1389a549bc850aecf3fdc60ab55612988cdd0d7a` (`Issued at commit`) and the verdict sections.

**Based on:**
- `docs/releases/v14.0.0.md`, `README.md`, `docs/wiki/README.md`, `docs/wiki/home.md`, `docs/wiki/implementation-guide.md`, `implementation/README.md`, `CHANGELOG.md`
- `docs/tasks/task-T1022.md`; `docs/plans/plan-241-release-v14.md`, Addenda 3 to 5 and 9 to 12; `docs/tracked-debt.md`
- `docs/artifacts/qa-gate-release-v14-v2.md`; `docs/artifacts/tech-lead-release-v14-v1.md`; `docs/artifacts/tech-lead-t1026-t1027-v2.md`; `docs/artifacts/security-review-t1026-t1027-v1.md`; `docs/artifacts/security-review-t1021-release-v14-v1.md` and `-v2.md`; `docs/artifacts/security-confirmation-t1016-sec-t660-t665-v2.md`
- `.claude/agents/release-manager.md` § Release Gate Policy; skill `validation-gates` § Verdict Rules; `docs/artifacts/independent-check-t972-v1.md` (form)

## Result: PASS

The release files are right, and no text has to change before the tag. There is one finding, low, about the length of the document. This result is about the files. It says nothing about whether the user should accept the two findings.

## Finding

### TL-T1022-01. Low. The document is shorter than that of v13.0.0 only in bytes

- **Place:** `docs/tasks/task-T1022.md`, last acceptance criterion; `docs/tasks/task-T1018.md:25` names both measures ("287 lines, 54 KB").

| `docs/releases/` | Lines | Words | Bytes |
|---|---|---|---|
| v13.0.0, whole document | 287 | 7,609 | 54,344 |
| v14.0.0, whole document | 350 | 7,922 | 51,515 |
| v13.0.0, without Gate Verdicts and RELEASE VERDICT | 228 | 5,739 | 40,918 |
| v14.0.0, without these two sections | 292 | 6,590 | 42,439 |

- **What is wrong:** the criterion is met in bytes and not in lines or words. The part that users read is longer by all three measures. The comparison in Addendum 9 (41,226 bytes) was made before the verdict was written.
- **Why it does not hold back the release:** the criterion is a wish for an easier text, not a statement to users, and the document does not say that it is shorter. Most of what was added after the gates tells users which of their files are lost and how to keep them. Cutting text now would take that away and make the gates' results old.
- **Replacement text:** none for the release document. For the plan, where the orchestrator records this check:

  ```text
  The document of v14.0.0 has fewer bytes than that of v13.0.0 (51,515 instead of 54,344), but more lines (350 instead of 287) and more words (7,922 instead of 7,609). The criterion "shorter" of T1018 and T1022 is met in bytes only. The orchestrator accepts this, because the added text protects files of the user.
  ```

- The second half of the criterion is met: the Summary holds no internal id.

## The points of the task

| Point | Result |
|---|---|
| 1. Verdict, gate lines, Gate Inputs | Right. Every verdict, date and commit equals its artifact, and the last versions are named. The first versions of T1019, T1021 and the review of T1026 and T1027 were FAIL, as the document says. GitLab's public API shows pipeline 3268266890 as `success` on `55d2d595` (7 of 7 jobs), and 3268384655 as `failed` on the test tag at the same commit, with both gate jobs failed and `release` skipped. The newest published release is v13.0.0. "After QA's check only documents changed" is right (`git diff --stat 03e0f6b2 4ee6a6a5`) |
| 2. Conditions of the gates | All are met or carried, see the next table. The four security lines equal section 4 of the security gate, version 2, word for word. Only the date after "still ahead on" differs, in two lines |
| 3. SEC-T660-01 and SEC-T665-01 | Right, by my own reading, see below |
| 4. Counts | 4 features, 6 fixes and 7 breaking changes equal the entries (B-1 to B-7) |
| 5. Texts of `03ec9798` and all changes since `6c333609` | Right. I read the whole document. The texts equal those of QA and the security engineer. The one addition, `dependabot.yaml`, is right (`scripts/install.sh`, `GITHUB_LOCAL_PATHS`). My findings TL-T1020-01 to -13 are worked in. The sentence on Cline in the Rollback Plan now follows SEC-T1026-05 in place of mine, which is better |
| 6. Upgrade and rollback | Right, tried on this commit, see below |
| 7. Length and Summary | TL-T1022-01 |
| 8. Scripts | `check-version-consistency.py`: PASS. `verify-release-docs.py --tag v14.0.0` with markdown-it-py 4.2.0: exit 1, with one line only, the pending independent check |

**Version files.** The three markers say v14.0.0. `CHANGELOG.md` holds only `[Unreleased]`, as the document says; the release job writes the entry. The eight line numbers of MI-12 are right.

### The conditions of the gates

| Gate | Met | Carried under Conditions |
|---|---|---|
| QA, version 2 | C1 to C3: the texts are in the release document, the two setup guides, the Quick Start and the debt file | C4, C5 |
| Tech lead, T1020 | C-1 to C-4. For C-2 the security engineer graded the points; for C-4 K-32 and K-36 name the test tag | The points for the day of the tag |
| Tech lead, T1026 and T1027 | C-1 and C-2 | none |
| Security, version 2 | The texts of its section 3; the settings and the test tag (Addendum 12); the lines in the verdict | The comparison of the record, and the check on the day of the tag |

The remaining conditions of the release (items 44, 46 and 52.18 of the checklist, and the full suite) are carried too, each with owner and due point.

### The two accepted findings

I read both lines against the two questions in Addendum 3, the answers in Addendum 4, and T1016, version 2:

- **Same for each finding:** id, grade `SECURITY:MEDIUM`, release v14.0.0, the words "Accept for v14.0.0 (Recommended)", the question date 2026-12-23, both owners, the fix "none possible in the harness", who can close it, and the deadline 2027-01-28.
- **Commits:** `aa812aec` holds the questions. It is an ancestor of `9f765ab7`, which is the head of !776 on GitLab.
- **The review:** T1016, version 2, is dated 2026-12-23 and was made for v14.0.0 before the question.
- **Passed deadlines:** the statements agree with T1016, version 1, which version 2 is based on.
- **K-16** says the same as the two lines.

The status CONDITIONAL_PASS follows from the rules: no gate is FAIL, no finding graded CRITICAL or HIGH is open, and two accepted `SECURITY:MEDIUM` findings ship.

### Upgrade and rollback, tried

One sample project with GitHub Copilot and Claude Code from v13.0.0, with a task row, a server of its own, `readonly` and files of the user:

| Step | Result |
|---|---|
| Step 3 with the loop of MI-3 | Both assistants have the new servers. The task row, the own server, `readonly` and `workflows/` stay. An own command and `pull_request_template.md` are deleted, as step 1 says |
| MI-9 with the two printed commands | Exit 0. The own command, put back before, stays |
| Rollback Plan, step 1 | The four servers and the two old versions are back, `readonly` is `modify`, the task row stays |
| Point 2, then forward again | Every file is the same as before the rollback |
| New install with `all` | 91 files in `.agents/` and 38 in `.codex/`, as MI-3 says |

## What may be written now

After this check only the closed list of § Release Gate Policy item 5 may change. I tried these texts together in a copy: `verify-release-docs.py --tag v14.0.0` then exits 0.

- The field `Independent check`:

  ```text
  - **Independent check**: PASS at `4ee6a6a5`, by tech-lead
  ```

- The row in Gate Inputs:

  ```text
  | Release files, independent check (commit `4ee6a6a5`) | PASS | `docs/artifacts/independent-check-t1022-v1.md`; checker: tech-lead |
  ```

- In the opening paragraph of the verdict, in place of its last two sentences:

  ```text
  The independent check of the release files is recorded below.
  ```

- The line "- Independent check: owner the tech lead, ..." under Conditions is removed, because it is met.

## My independence

I have not written or edited a release file of v14.0.0. As a reviewer I proposed texts in T1020 and in the review of T1026 and T1027, and the document uses many of them. Somebody else has read them: the security engineer read the whole document at `75c2e187`, and QA checked MI-9 and followed the Migration Guide word for word. After that only the point on the test tag and the verdict sections changed, and neither is my text.

## What I did not check

- The full suite, the golden suite and any pipeline after `55d2d595`. C4 carries them.
- Job logs, and the versions and settings behind the security gate. I compared the document with the records in Addenda 11 and 12.
- The dialog in which the user answered. I compared with its record.
- Advisories, vendor pages and browser versions again. They carry their own dates in the document.
- A running assistant or MCP server, Cline's own configuration, the browser commands, macOS and Windows.
- `git checkout v14.0.0`, the clone command and the links to `blob/v14.0.0`, because the tag does not exist yet.
- Whether the test tag is deleted. It was still on GitLab at this check, as the document says; C5 carries it.

[VERDICT] gate=independent-check | result=PASS | reviewer=tech-lead | artifact_ref=independent-check-t1022-v1.md | target=release/v14.0.0@4ee6a6a5 | findings=TL-T1022-01 (low) | date=2026-12-31
