# plan-232 — Next release after v12.0.0: audit, prepare, gate, publish

**Created:** 2026-12-09
**Based on:**
- `docs/artifacts/tracked-debt-register-v45.md` (§ 5 batch Q and R, § 6.1, § 6.2 including items 43, 49, 52, 53 and 54, § 6.3, § 7);
- `docs/plans/plan-182-next-release.md` (the v12.0.0 release, whose shape this follows);
- `docs/checkpoints/checkpoint-044-release-v12.0.0.md`;
- `CONTRIBUTING.md` § Cutting a release, and skill `release-workflow`;
- ADR-011 (with its amendments), ADR-015, ADR-016, ADR-017.

**Scopes:** `T962` to `T972`.

## User decision (2026-12-09, verbatim)

> release preparation go

This is the word to write this plan and ask for its approval. It is not the approval itself, and nothing below runs before the user approves. Each publishing step needs the user's explicit approval at that moment.

**Approval:** given 2026-12-09; see Addendum 1.

## State at writing

- **Last release:** v12.0.0, tag on `514503b0` (2026-11-20). `develop` is at `3fbe4c0b`, 51 first-parent commits after the tag; `main` is at `ba17bda6`.
- The ledger has 0 active and 756 completed tasks. Root drift is `[".vscode/mcp.json"]` (the user's own uncommitted edit; it is not in the release). The full suite has 3100 tests, all OK (skipped=25).
- **What changed for users since v12.0.0** (to be confirmed by T962):
  - the Brave MCP pin 2.2.0 with `brave_answers` disabled (plan-209);
  - installer and generator hardening (`install.sh`, `merge-mcp-json.py`, `sync.mjs`; plans 215, 217);
  - the release tooling: `verify-release-docs.py`, `publish-release.py`, `dry-run-publish-release.py`, `audit-mcp-pins.py` (batches V and X);
  - CI: token-bearing calls trust only the runner CA file, git CA pins, wiki-sync pins (plans 210, 212, 213, 221);
  - the context-retriever runtime (plan-209 range, to confirm);
  - shipped knowledge text: `validation-gates`, `release-manager`, `release-workflow`, `verification-before-completion`, `orchestrator`, `prepare-release` (ADR-016, ADR-017, TL-T753-05).
- **Release conditions (register v45 § 5):**
  - **Batch Q** (5 ids: TD-T723-01, SEC-T735-08, SEC-T735-09, TL-T780-09, TL-T821-01): this release's document and its gate rulings.
  - **Item 54 point 2:** SEC-T959-01's interim comparison (id, grade and question date) in my verification.
  - Batch V's condition is met (plan-227).
- **Release checks:** batch P (Brave issue #377 and SEC-T925-01) and batch AB (item 49).
- **At the tag pipeline:** batch X's SEC-T932-03, SEC-T947-01 and -02. The pipeline reads the five observation words (item 52 point 18.1); a follow-up plan after the release replaces them with one silent check (point 18.2).
- **Before any probe tag:** QA-T818-04 (batch N). Until it is fixed, a probe tag is deleted on the remote and locally.
- **Accepted MEDIUMs that must be fixed or accepted again** (ADR-011: one release only): SEC-T660-01 and SEC-T665-01, the GitLab token. Since 2026-12-09 ADR-017 applies:
  1. the Security Engineer's dated statement comes before the question;
  2. the question is recorded verbatim in a section of this plan and committed before it is asked;
  3. the verdict cites that section with its commit and the question date;
  4. before the merge, I compare the record with the cited section, fail closed: the user's words, the version, the plan, each finding's id and grade, and the question date.
- **Dates that bound the tag:**
  - **2027-01-28:** the review of SEC-T660-01 and SEC-T665-01, and the GitLab token renewal. **The release must be tagged before then.**
  - 2027-01-29: TD-T697-07 ends.
  - 2027-03-20: the CI image review date fails (the last passing day is 2027-03-19).

## Goal

Publish the next release with one release document, `docs/releases/<version>.md`, after the full gate sequence, with the three tag jobs running on the dedicated runner.

## Version

**The orchestrator's recommendation: `v12.1.0` (MINOR).** No change in the range is known to remove a behaviour that a target relied on:
- the new Brave tool ships disabled;
- the installer and the gates refuse more input than before;
- the text changes make record duties stricter.

**The alternative: `v13.0.0` (MAJOR)**, if T962 finds a breaking change, for example an installer refusal that stops a working `--update`. T962 confirms or revises the version. If its finding differs from the user's choice, I return to the user before T966.

## Task Decomposition

### Wave 1, on `develop` through merge requests, before the release branch

1. **T962** (tech-lead, read-only): the release-level audit of `v12.0.0..develop`, written to `docs/artifacts/release-next-audit-v2.md`. It covers:
   - breaking and behaviour changes, and a version finding;
   - each migration item, with its source;
   - each item of the next-release checklist (register v45 § 6.2 and the registers it carries), with who handles it and in which task;
   - batch Q, with each id's route;
   - what the release document must not assume.
2. **T963** (devops-engineer): the dependency and image audit, written to `docs/artifacts/mcp-pin-audit-next-v2.md`. It runs:
   - `audit-mcp-pins.py audit --audit-level high --signatures` with no `--accept`;
   - `audit-mcp-pins.py age`;
   - `pip-audit` on the runtime locks and every `ci/requirements-*.txt`;
   - the manual advisory reads, including the Brave issue #377 status (batch P);
   - the image digests, read through the registry API with no Docker;
   - the CA jobs on the current images.

   A new HIGH, or an expired or void acceptance, goes to me at once: it blocks the release.
3. **T964** (security-engineer, read-only): the dated confirmation for SEC-T660-01 and SEC-T665-01 **for this release**, before the question (ADR-016, ADR-017 R2). It:
   - restates each finding's id, grade and current scope (item 49);
   - says who can close each finding outside the harness;
   - states plainly whether the harness has a fix;
   - proposes the review date.

   **Then I record the question verbatim in a section of this plan and commit it, and only then ask the user:** accept for `<version>`, or fix. The answer is recorded verbatim next to the question.

### Wave 2, on `release/<version>`

4. **T965 (optional, the user's choice at approval):** fix QA-T818-04 (batch N) before a probe tag, or skip it and follow the delete-on-remote-and-locally procedure (item 46).
5. **T966** (release-manager): open `release/<version>` from `develop` after wave 1. If the drift is not `[]`, a root refresh comes first, with the user's approval. Bump the version markers, and fix the stale references that `scripts/check-version-consistency.py` names.
6. **T967** (release-manager): write `docs/releases/<version>.md` from `_template.md` and T962. It carries:
   - the migration items;
   - the Conditions lines for SEC-T660-01 and SEC-T665-01, in the form ADR-011 and ADR-017 require;
   - the batch Q ids routed here, and item 54 point 3 (a changes-list note on the stricter record duties);
   - no leftover placeholders.

   `verify-release-docs.py --tag <version>` must pass.
7. **T968, optional, the user's choice at approval** (orchestrator, with approval at that moment): a probe tag `<version>-gate.1` on the release branch. It exercises the batch V and X gate changes on the tag jobs before the real tag. Afterwards the probe tag is deleted (the user, in the web UI), and locally.

### Wave 3, the gates, on the release branch

8. **T969** (qa-engineer): the QA gate.
   - The full suite, the golden suite and the scorecard.
   - `verify-release-docs.py`, `check-version-consistency.py` and `check-main-develop-drift.py`.
   - A fresh install and an `--update` from v12.0.0 on a throwaway target.
9. **T970** (tech-lead, read-only): review by area.
10. **T971** (security-engineer, read-only): the release-level security re-check of the delta since v12.0.0, T963 and T964, and of the release document's claims.
11. **T972** (release-manager): the release verdict, with `## Gate Verdicts`, `## RELEASE VERDICT`, `Issued at commit` and the Conditions block with ADR-017's record. The independent check is `@tech-lead`. Then my recorded verification (item 54 points 1 and 2), fail closed.

### Wave 4, publishing

12. **Publishing** (orchestrator; **each step needs the user's explicit approval at that moment**), following `CONTRIBUTING.md` § Cutting a release:
    1. Merge `release/<version>` to `develop`, then to `main`, with no squash.
    2. Tag the release branch's tip.
    3. Watch the tag pipeline. The three tag jobs must run on `gitlab-runner-16028`. Record the five observation words (item 52 point 18.1).
    4. Afterwards:
       - compare the Release body with the document;
       - run `check-main-develop-drift.py`;
       - run `/validate-tasks`, then write checkpoint-045.

    If a job fails, the tag is never moved or re-created without the user: fix forward, or use the manual fallback.

```mermaid
graph TD
  T962 --> T966
  T963 --> T966
  T964 --> Q[question to the user] --> T966
  T965 -.-> T968
  T966 --> T967
  T967 --> T968
  T967 --> T969
  T967 --> T970
  T967 --> T971
  T968 -.-> PUB[publishing]
  T969 --> T972
  T970 --> T972
  T971 --> T972
  T972 --> PUB
```

## User actions before the tag

- **The SEC-T660-01 and SEC-T665-01 decision**, after T964.
- **Deleting the probe tag** in the web UI, if T968 runs.
- Any ruling that T962 routes to the user.

## Risk Assessment

- **A new HIGH from T963** blocks the release. No acceptance can cover it (ADR-011).
- **The dates.** A slip past 2027-01-28 needs the user's new decision before the tag.
- **The release gate has changed since its last tag run** (batches V and X). Without a probe, a failure shows only on the real tag; no Release is created then, but a fix-forward needs a new tag.
- **ADR-017 is new.** This is its first use; a mismatch in the record fails closed, so the acceptance would have to be asked again.
- **Token use.** Recent agents ran over their budgets. Briefs stay narrow, and the checkpoint reports the counts.

## Not in scope

- The other tracked LOW batches, unless a gate finds one that blocks.
- Batch X's point 18.2 silent check: a separate plan after the tag pipeline.
- Any ADR change. If one is needed, it goes to the user first.

## Constraints

- Subagents never merge, push, tag or release. The top-level session merges after its own verification. Each publishing step takes the user's approval at that moment.
- `tests/golden/**` and `scripts/scorecard.py` stay protected. Never open `tests/golden/held-out/`.
- A root refresh needs the user's approval.
- No `docker` command in any brief.
- Every mutation run uses a full throwaway copy, a checked baseline, a timeout and a memory cap.
- A brief that changes a script in `SCRIPT_SHA256` names `tests/functional/test_ci_hash_pins.py` and the pin update.

## Addendum 1 (2026-12-09; the orchestrator's record): the user's answers at approval

The user's answers, asked in the session through a question dialog, with the option labels verbatim:
- **Plan:** "Approve (Recommended)"
- **Version:** "v12.1.0, MINOR (Recommended)"
- **Probe tag (T968):** "Yes, probe first (Recommended)". T965 is therefore not created: QA-T818-04 stays open in batch N, and the probe tag is deleted on the remote (by the user, in the web UI) and locally (item 46).

So `<version>` above is `v12.1.0`, and the release branch is `release/v12.1.0`. If T962's version finding differs, I return to the user before T966.

## Addendum 2 (2026-12-09; the orchestrator's record): T964, and the acceptance question for SEC-T660-01 and SEC-T665-01, recorded before it is asked

**T964** (security-engineer), `docs/artifacts/security-confirmation-t964-sec-t660-t665-v1.md`, dated 2026-12-09, made for v12.1.0: both findings stay `SECURITY:MEDIUM`; T871 (2026-11-19) still holds; no fix exists inside the harness for either; proposed review date 2027-01-28. The orchestrator's addendum in the artifact closes the history point the reviewer could not check (no change to the `gitlab` entry, `PREREQUISITES.md` or any Opencode permission map since v12.0.0).

**The question**, recorded here verbatim and committed before it is asked (ADR-017 R1). It is put to the user on 2026-12-09 through a question dialog with two questions, one per finding. Each question's text and option labels, verbatim:

### Question: SEC-T660-01

> SEC-T660-01 (SECURITY:MEDIUM; the agents' tool lists are not a credential boundary): accept it for v12.1.0? The security confirmation T964 (docs/artifacts/security-confirmation-t964-sec-t660-t665-v1.md, 2026-12-09, made for v12.1.0 before this question; it re-confirms T871 of 2026-11-19) finds no fix inside the harness: an agent shell runs as you and can read the GitLab token and call the API directly. Scope (register item 49, unchanged since v12.0.0): on Opencode the 15 agents with execute, the built-in agents and your own agent files, and the two orchestrators through their subagents still reach the token; the 13 agents without execute are covered only for the default gitlab-mcp directory. On Claude Code, GitHub Copilot and Cline every shell-holding agent and the session reach it. Plan: owner you (isolation) and devops-engineer (documentation); fix none possible in the harness; only you can close it, with an isolated OS user, container or VM that holds only the scoped token and no glab or git token; GitLab and the client vendors could only mitigate it. Deadline: the review on 2027-01-28, so v12.1.0 must be tagged before then.

Options (label: description), verbatim:
- "Accept for v12.1.0 (Recommended)": SEC-T660-01 ships in v12.1.0 with a Conditions line that cites T964 and T871, this question's plan-232 section with its commit and date, and the 2027-01-28 review. The acceptance covers v12.1.0 only.
- "Isolate first": You set up the isolation before the tag, and the release waits for it; then the security engineer re-checks SEC-T660-01.

### Question: SEC-T665-01

> SEC-T665-01 (SECURITY:MEDIUM; the in-memory GitLab token file stays readable by same-user processes and can reach swap or a hibernation image): accept it for v12.1.0? The security confirmation T964 (docs/artifacts/security-confirmation-t964-sec-t660-t665-v1.md, 2026-12-09, made for v12.1.0 before this question; it re-confirms T871 of 2026-11-19) finds no fix inside the harness: it can neither create the isolation nor control the host's swap and hibernation. Scope: the read residual has the same per-platform scope as SEC-T660-01 (register item 49); the swap and hibernation part is a host property, the same on every platform. Unchanged since v12.0.0. Plan: owner you (isolation) and devops-engineer (documentation); fix none possible in the harness; only you can close it, with an isolated OS user, container or VM that holds only the scoped token, together with encrypted or disabled swap and hibernation; GitLab and the client vendors could only mitigate it. Deadline: the review on 2027-01-28, so v12.1.0 must be tagged before then.

Options (label: description), verbatim:
- "Accept for v12.1.0 (Recommended)": SEC-T665-01 ships in v12.1.0 with a Conditions line that cites T964 and T871, this question's plan-232 section with its commit and date, and the 2027-01-28 review. The acceptance covers v12.1.0 only.
- "Isolate first": You set up the isolation and encrypted or disabled swap and hibernation before the tag, and the release waits for it; then the security engineer re-checks SEC-T665-01.

**The user's answers:** recorded in Addendum 3, verbatim, after they are given.

## Addendum 3 (2026-12-09; the orchestrator's record): the user's answers to the Addendum 2 question

The question recorded in Addendum 2 (commit `0f22c3cd5d903de1a7703badbb43151e599a70ff`, pushed on `agent/security-engineer/T964` before it was asked) was put to the user on 2026-12-09 through a question dialog, exactly as recorded there. The answers, option labels verbatim:

| Finding | Grade | Release | The user's answer, verbatim | Question date |
|---|---|---|---|---|
| SEC-T660-01 | `SECURITY:MEDIUM` | v12.1.0 | "Accept for v12.1.0 (Recommended)" | 2026-12-09 |
| SEC-T665-01 | `SECURITY:MEDIUM` | v12.1.0 | "Accept for v12.1.0 (Recommended)" | 2026-12-09 |

Both acceptances cover v12.1.0 only (ADR-011), rest on T964 (2026-12-09) and T871 (2026-11-19), and bind the deadline 2027-01-28: v12.1.0 must be tagged before then. The release verdict (T972) and the document (T967) cite Addendum 2 with commit `0f22c3cd` and the question date 2026-12-09 (ADR-017 R1, R3); the orchestrator's recorded verification before the first publishing step compares them, together with each finding's id and grade (item 54 points 1 and 2), and fails closed on a mismatch.

## Addendum 4 (2026-12-09; the orchestrator's record): wave 1 results, and a grading task before the release branch

- **T962** (tech-lead), `docs/artifacts/release-next-audit-v2.md` (`3bfddde7`): **v12.1.0 (MINOR) confirmed**; all 51 first-parent merges accounted for; migration items MI-1 to MI-9 (MI-1 new: unset `BRAVE_MCP_ENABLED_TOOLS`); all 38 checklist numbers routed; batch Q routes for T967, T970, T972; batch AB trigger not met. TL-T962-01 (LOW, route T967): the `BRAVE_MCP_ENABLED_TOOLS` refusal must be in the Migration Guide. TL-T962-02 (info): the five observation words (item 52 point 18.1) are read on both the probe and the real tag pipeline, and both are recorded (the orchestrator's ruling).
- **T963** (devops-engineer), `docs/artifacts/mcp-pin-audit-next-v2.md` (`c31d8888`): `audit --audit-level high --signatures` with no `--accept` exits 0; `age` exits 0; `pip-audit` clean on every lock; Brave #377 still open (PR #382 unmerged; batch P unchanged). Three findings for grading:
  - F-1: `@zereight/mcp-gitlab@2.2.5`, GHSA-5xhm-p3jx-2fmc (moderate), in the opt-in `gitlab_api_request` tool that no agent holds; proposed LOW.
  - **F-2: Node 24.22.3 in the CI default image and in `unit-tests`; Node 24.24.0 (2026-12-07) fixes four CVEs that Node rates high.** Proposed LOW by applicability. A HIGH would block the release (ADR-011), so it is graded before the release branch.
  - F-3: OpenSSL 3.5.9 in both pinned images (13 Low CVEs); proposed LOW.
- **T964:** Addendum 2; the user's acceptance: Addendum 3.

**New task (scope `T973`)**: security-engineer, read-only, grades F-1 to F-3 with the `SECURITY:*` scale against this repository's use. If any grade is HIGH or above, a fix task comes before T966 and goes to the user with the plan change; otherwise the three are tracked LOW for the next register and the release proceeds.

## Addendum 5 (2026-12-09; the orchestrator's record): T973, and wave 1 closed

**T973** (security-engineer), `docs/artifacts/security-review-t973-t963-findings-v1.md`: **CONDITIONAL_PASS**. All three findings are `SECURITY:LOW`: SEC-T973-01 (F-1, A01; the tool is unregistered in the shipped entry and held by no agent), SEC-T973-02 (F-2, A06; none of the four Node-high CVEs has its precondition in any CI job; the PREREQUISITES Node floors go with SEC-T784-01), SEC-T973-03 (F-3, A06; all vendor-Low). No HIGH, so ADR-011 does not block. The condition: the three go to the next register as tracked LOW (owner devops-engineer; first post-release plan, at the latest 2027-03-19 for -02 and -03). The orchestrator checked the Node imports and the drift gate's `openssl` line (addendum in the artifact).

**Wave 1 is closed:** T962, T963, T964 and T973. Next: merge wave 1 to `develop`, then open `release/v12.1.0` (T966).

## Addendum 6 (2026-12-09; the orchestrator's record): wave 1 merged; the cited commit; wave 2 started

- Wave 1 merged: MR !760, pinned `41b43189`, squashed into `develop` as `1cfdf154` (clean suite 3100 OK, skipped=25; both pipelines green). Ledger 0 active, 760 completed; root drift `[".vscode/mcp.json"]` (the user's own edit, not in the release).
- **The cited commit.** The question of Addendum 2 was committed as `0f22c3cd5d903de1a7703badbb43151e599a70ff` and pushed before it was asked. The squash merge does not put that commit on `develop`; it stays reachable through GitLab's `refs/merge-requests/760/head` (`41b43189`, of which it is an ancestor), and its text is in `develop` from `1cfdf154`. The release document and the verdict cite: "plan-232 Addendum 2, recorded in commit `0f22c3cd` (MR !760; squashed into `develop` as `1cfdf154`), question put on 2026-12-09"; the answers: Addendum 3, commit `b7f747e8` (same MR).
- `release/v12.1.0` is opened from `1cfdf154`. T966 (version markers) and T967 (the release document) go to release-manager in one dispatch, in that order.

## Addendum 7 (2026-12-10; the orchestrator's record): the version changes to v13.0.0

T966 (`41e461f2`) and T967 (`eea56868`) were written for v12.1.0. The document's Breaking changes section lists five changes that stop something that ran on v12.0.0 (A-01 to A-05, from T962 § 2 and § 3); A-01 (Brave 2.2.0 refuses to start when `BRAVE_MCP_ENABLED_TOOLS` is set) can stop a working setup on update. At approval the orchestrator had told the user that no removed behaviour was known, so the version went back to the user. The question (question dialog, 2026-12-10) set the five changes and the tech lead's hardening reading against a strict semver reading of A-01. The user's answer, option label verbatim:

> v13.0.0, MAJOR (Recommended)

Consequences:
- `<version>` in this plan is now **`v13.0.0`**; the release branch is `release/v13.0.0` (the unpushed local `release/v12.1.0` was renamed; its commits stay). The probe tag is `v13.0.0-gate.1`.
- **The acceptance of SEC-T660-01 and SEC-T665-01 in Addendum 3 named v12.1.0 and does not cover v13.0.0** (ADR-011: an acceptance covers only the release it was given for). T964 names v12.1.0, so it is not the dated statement for v13.0.0 (ADR-017 R2). New task **T974** (security-engineer, read-only): the dated statement for v13.0.0. Then the question is recorded verbatim in a section of this plan, committed and pushed before it is asked (ADR-017 R1), and the answers are recorded next to it.
- T966 and T967 are re-opened for v13.0.0 (the markers re-bumped, the document renamed to `docs/releases/v13.0.0.md`, its version finding and the Conditions lines rewritten on the new record) after the user's answer.
- Addenda 2 and 3 stay as the record of what was asked and answered for v12.1.0; they are not cited for v13.0.0.

## Addendum 8 (2026-12-10; the orchestrator's record): T974, and the acceptance question for SEC-T660-01 and SEC-T665-01 for v13.0.0, recorded before it is asked

**T974** (security-engineer), `docs/artifacts/security-confirmation-t974-sec-t660-t665-v1.md`, dated 2026-12-10, made for v13.0.0 before the question: both findings stay `SECURITY:MEDIUM`; T964 (2026-12-09) and through it T871 (2026-11-19) still hold; no fix exists inside the harness for either; proposed review date 2027-01-28. The orchestrator's addendum in the artifact closes the branch-diff point.

**The question**, recorded here verbatim and committed and pushed before it is asked (ADR-017 R1). It is put to the user on 2026-12-10 through a question dialog with two questions, one per finding. Each question's text and option labels, verbatim:

### Question for v13.0.0: SEC-T660-01

> SEC-T660-01 (SECURITY:MEDIUM; the agents' tool lists are not a credential boundary): accept it for v13.0.0? The security confirmation T974 (docs/artifacts/security-confirmation-t974-sec-t660-t665-v1.md, 2026-12-10, made for v13.0.0 before this question; it re-confirms T964 of 2026-12-09 and T871 of 2026-11-19) finds no fix inside the harness: an agent shell runs as you and can read the GitLab token and call the API directly. Scope (register item 49, unchanged since v12.0.0): on Opencode the 15 agents with execute, the built-in agents and your own agent files, and the two orchestrators through their subagents still reach the token; the 13 agents without execute are covered only for the default gitlab-mcp directory. On Claude Code, GitHub Copilot and Cline every shell-holding agent and the session reach it. Plan: owner you (isolation) and devops-engineer (documentation); fix none possible in the harness; only you can close it, with an isolated OS user, container or VM that holds only the scoped token and no glab or git token; GitLab and the client vendors could only mitigate it. Deadline: the review on 2027-01-28, so v13.0.0 must be tagged before then. Your acceptance for v12.1.0 does not cover v13.0.0.

Options (label: description), verbatim:
- "Accept for v13.0.0 (Recommended)": SEC-T660-01 ships in v13.0.0 with a Conditions line that cites T974, T964 and T871, this question's plan-232 section with its commit and date, and the 2027-01-28 review. The acceptance covers v13.0.0 only.
- "Isolate first": You set up the isolation before the tag, and the release waits for it; then the security engineer re-checks SEC-T660-01.

### Question for v13.0.0: SEC-T665-01

> SEC-T665-01 (SECURITY:MEDIUM; the in-memory GitLab token file stays readable by same-user processes and can reach swap or a hibernation image): accept it for v13.0.0? The security confirmation T974 (docs/artifacts/security-confirmation-t974-sec-t660-t665-v1.md, 2026-12-10, made for v13.0.0 before this question; it re-confirms T964 of 2026-12-09 and T871 of 2026-11-19) finds no fix inside the harness: it can neither create the isolation nor control the host's swap and hibernation. Scope: the read residual has the same per-platform scope as SEC-T660-01 (register item 49); the swap and hibernation part is a host property, the same on every platform. Unchanged since v12.0.0. Plan: owner you (isolation) and devops-engineer (documentation); fix none possible in the harness; only you can close it, with an isolated OS user, container or VM that holds only the scoped token, together with encrypted or disabled swap and hibernation; GitLab and the client vendors could only mitigate it. Deadline: the review on 2027-01-28, so v13.0.0 must be tagged before then. Your acceptance for v12.1.0 does not cover v13.0.0.

Options (label: description), verbatim:
- "Accept for v13.0.0 (Recommended)": SEC-T665-01 ships in v13.0.0 with a Conditions line that cites T974, T964 and T871, this question's plan-232 section with its commit and date, and the 2027-01-28 review. The acceptance covers v13.0.0 only.
- "Isolate first": You set up the isolation and encrypted or disabled swap and hibernation before the tag, and the release waits for it; then the security engineer re-checks SEC-T665-01.

**The user's answers:** recorded in Addendum 9, verbatim, after they are given.

## Addendum 9 (2026-12-10; the orchestrator's record): the user's answers to the Addendum 8 question; T966 and T967 re-opened for v13.0.0

The question recorded in Addendum 8 (commit `517af0168904530c2349919d0ca6094791805dfd`, pushed on `release/v13.0.0` before it was asked) was put to the user on 2026-12-10 through a question dialog, exactly as recorded there. The answers, option labels verbatim:

| Finding | Grade | Release | The user's answer, verbatim | Question date |
|---|---|---|---|---|
| SEC-T660-01 | `SECURITY:MEDIUM` | v13.0.0 | "Accept for v13.0.0 (Recommended)" | 2026-12-10 |
| SEC-T665-01 | `SECURITY:MEDIUM` | v13.0.0 | "Accept for v13.0.0 (Recommended)" | 2026-12-10 |

Both acceptances cover v13.0.0 only (ADR-011), rest on T974 (2026-12-10, the dated statement for v13.0.0), T964 (2026-12-09) and T871 (2026-11-19, the confirming review), and bind the deadline 2027-01-28: v13.0.0 must be tagged before then. The release document (T967) and the verdict (T972) cite: "plan-232 Addendum 8, recorded in commit `517af016` on `release/v13.0.0`, question put on 2026-12-10"; the answers: this Addendum 9. The orchestrator's recorded verification before the first publishing step compares the verdict's record with Addendum 8, together with each finding's id and grade and the question date (item 54 points 1 and 2), and fails closed on a mismatch. Addenda 2 and 3 are not cited.

**T966 and T967 re-opened** for v13.0.0: re-bump the version markers to v13.0.0 until `check-version-consistency.py` passes; rename the document to `docs/releases/v13.0.0.md` (`git mv`); rewrite its version finding (MAJOR, the user's words of Addendum 7; A-01 to A-05 are breaking changes), its Conditions lines on the Addendum 8 and 9 record, and every `v12.1.0` in it.

## Addendum 10 (2026-12-10; the orchestrator's record): wave 2 done; wave 3 started

- **T966** `52f26b0b` (markers v13.0.0; `check-version-consistency.py` PASS) and **T967** `42222296` (`docs/releases/v13.0.0.md`; `verify-release-docs.py --tag v13.0.0` prints only the 16 pending verdict lines). The orchestrator checked: the document cites Addendum 8 and `517af016`; it no longer cites `0f22c3cd` or `b7f747e8`; each remaining `v12.1.0` is history. Deviation accepted: the release manager's commits carry the Opus trailer (the model that did the work).
- **T974** closed (Addenda 8, 9).
- **Wave 3** dispatched on the head of this commit: T969 (qa-engineer), T970 (tech-lead), T971 (security-engineer). The probe tag (T968) is asked of the user separately; it adds no commit, so the gates and the probe see the same tree.

## Addendum 11 (2026-12-10; the orchestrator's record): the probe tag (T968)

The user's approval at that moment, through a question dialog, verbatim: "Yes, push the probe tag (Recommended)".
- The orchestrator pushed the annotated tag `v13.0.0-gate.1` (tag object `c9d8c259`) on `b9d3cdfc`.
- **Tag pipeline 3178398736** (failed, as expected; nothing published):
  - `release-docs-gate` (job 18828537098) and `main-develop-drift-gate` (job 18828537099) both ran on runner #59129270 ("… via gitlab-runner-16028").
  - The docs gate printed "release-docs-verify: missing required file: docs/releases/v13.0.0-gate.1.md".
  - The drift gate printed "MAIN-DEVELOP DRIFT: PASS", then "RELEASE TAG TREE: FAIL" (the tree differs from `origin/main` before the release merge).
  - `release` (job 18828537100) was skipped.
- **The five observation words (item 52 point 18.1; batch X, SEC-T932-03, SEC-T947-01/-02)**, identical in both jobs, on the release-gate runner: `ca-file-var=yes`, `ca-file-nonempty=yes`, `clone-ca-config=yes`, `clone-ca-is-ca-file=yes`, `git-ssl-cainfo-var=no`. So the clone on the release-gate runner trusts exactly the runner's CA file. The real tag pipeline reads them again (TL-T962-02); point 18.2 (one silent fail-closed check) is a plan after the release.
- The orchestrator read only these lines of the two job logs (output lines that consist of the word alone, not the echoed commands).
- The probe tag was deleted locally. **User action:** delete `v13.0.0-gate.1` in the web UI (Repository → Tags) before `v13.0.0` is pushed (QA-T818-04 open; K-32).

## Addendum 12 (2026-12-10; the orchestrator's record): the gates

- **T969** (qa-engineer), `qa-gate-release-v13-v1.md` (`6a521a8a`, cherry-picked): **CONDITIONAL_PASS**. Suite 3100 OK (skipped=24, one fewer than develop because the ledger has active rows), golden 173 OK, scorecard OK; fresh install, `--update` from v12.0.0, a second `--update` (0 changes) and a rollback; A-02 and A-03 refused in every mode with nothing written; MI-1 matches the generated `brave` entries. QA-T969-01 (Low): "shipped" text an `--update` does not deliver. Conditions C1 (wording, before T972), C2 (green pipeline on the release tip; pipeline 3178385178 on `b9d3cdfc` is green), C3 (probe tag deleted on origin and locally before the tag).
- **T970** (tech-lead), `tech-lead-release-v13-v1.md` (`368fa596`, cherry-picked): **CONDITIONAL_PASS**. C-1 = TL-T970-01 (the document must report the probe and T969 results before T972). TL-T970-02 (LOW; A-04's "40 link hops" was already refused in v12.0.0), TL-T970-03 (LOW; two maintainer-script functions over the size limits grew).
- **T971** (security-engineer), `security-review-t971-release-v13-v1.md`: **CONDITIONAL_PASS**; no CRITICAL, HIGH or new MEDIUM; the Conditions lines meet ADR-011, ADR-016 and ADR-017; SEC-T971-01 (LOW). The orchestrator checked the provenance points (artifact addendum).
- **T972** (release-manager) dispatched: the document updates for TL-T970-01, QA-T969-01 and TL-T970-02, then the verdict; independent check by tech-lead.

## Addendum 13 (2026-12-10; the orchestrator's record): the verdict, the independent check, and the recorded comparison (ADR-017 R1; item 54 points 1 and 2)

- **T972** (release-manager): `c1579384` updates the document (TL-T970-01, QA-T969-01 including X-08, TL-T970-02; the Rollback Plan now "tested" from T969's run); `96e480b1` issues the verdict, **CONDITIONAL_PASS**, issued at `c1579384`. `verify-release-docs.py --tag v13.0.0` exits 0; `check-version-consistency.py` PASS.
- **Independent check** (tech-lead, who authored and edited no release file): **PASS** at `c1579384`, `docs/artifacts/independent-check-t972-v1.md` (`1bf7db58`). Its note on Release Gate Policy item 5 (the counts, gate rows and intro in `96e480b1` were written before the check and checked by it, as at v12.0.0) is accepted. The orchestrator recorded the result in the four allowed places (`bdb40b95`).
- **The recorded comparison**, run by the orchestrator on 2026-12-10, before the merge to `develop`. Inputs: the verdict's Conditions lines at `96e480b1` (unchanged in `bdb40b95`), plan-232 Addendum 8 as committed in `517af016` (an ancestor of the release tip; its text is byte-identical at the tip), and Addendum 9. For each finding separately, the id, the grade, the version, the user's words (equal to the option label offered and to the answer the dialog returned), the question date, the cited section and commit, the plan's owner, fix and deadline, and the T974 citation:

```
SEC-T660-01 PASS id in question
SEC-T660-01 PASS grade in question = verdict
SEC-T660-01 PASS grade in answers row
SEC-T660-01 PASS release v13.0.0 in question
SEC-T660-01 PASS release in verdict
SEC-T660-01 PASS user's words in answers
SEC-T660-01 PASS user's words = offered label
SEC-T660-01 PASS user's words in verdict
SEC-T660-01 PASS question date 2026-12-10 (answers row)
SEC-T660-01 PASS question date in verdict
SEC-T660-01 PASS cited section+commit in verdict
SEC-T660-01 PASS plan owner
SEC-T660-01 PASS plan fix
SEC-T660-01 PASS plan deadline
SEC-T660-01 PASS T974 cited in question and verdict
SEC-T665-01 PASS id in question
SEC-T665-01 PASS grade in question = verdict
SEC-T665-01 PASS grade in answers row
SEC-T665-01 PASS release v13.0.0 in question
SEC-T665-01 PASS release in verdict
SEC-T665-01 PASS user's words in answers
SEC-T665-01 PASS user's words = offered label
SEC-T665-01 PASS user's words in verdict
SEC-T665-01 PASS question date 2026-12-10 (answers row)
SEC-T665-01 PASS question date in verdict
SEC-T665-01 PASS cited section+commit in verdict
SEC-T665-01 PASS plan owner
SEC-T665-01 PASS plan fix
SEC-T665-01 PASS plan deadline
SEC-T665-01 PASS T974 cited in question and verdict
OVERALL PASS
```

  **Result: PASS.** The acceptances of SEC-T660-01 and SEC-T665-01 for v13.0.0 hold. They stay valid only if v13.0.0 is tagged before 2027-01-28.
- **Open before the tag:** a green pipeline on the release tip; the user's merge approvals; the user's deletion of `v13.0.0-gate.1` on origin and no `gate` ref on origin before and after the tag push.

## Outcome (2026-12-10)

**v13.0.0 is published.** The Release (2026-12-10T07:12:02Z) is on `bcea3927`.

| Step | Record | The user's approval, verbatim |
|---|---|---|
| 1. Merge to `develop` | MR !761, merge commit `c7b48286` | "Yes, merge to develop (Recommended)" |
| 2. Merge to `main` | MR !762, merge commit `6de28ab2` | "Yes, merge to main (Recommended)" |
| 3. The tag | annotated `v13.0.0` (`eb5f6586`) on `bcea3927` | "Yes, push the tag (Recommended)". Before it, the user deleted the probe tag; origin showed no `gate` ref |
| 4. The tag pipeline | 3178841258 | — |

- **The tag pipeline:** all three jobs ran on runner #59129270 and succeeded, `release` included; "RELEASE TAG TREE: PASS". The five observation words equal the probe's (checkpoint-045).
- **The Release body** equals `docs/releases/v13.0.0.md` at the tag (byte comparison).
- **The drift check** afterwards: PASS.
- **The conditions at the tag:** the recorded comparison (met, Addendum 13); the probe tag deleted on origin (met); tagged before 2027-01-28 (met, 2026-12-10); green pipeline on the release tip (met, 3178444916 and the MR pipelines).
- **The checkpoint:** `docs/checkpoints/checkpoint-045-release-v13.0.0.md`. All plan-232 tasks are closed (T962 to T964, T966, T967, T969 to T974; T965 not created; the probe and publishing were the orchestrator's steps).
