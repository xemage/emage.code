"""T693/T721/T736/T801/T805/T958 -- text pins for the release self-review ruling, the batch D rulings, ADR-012,
ADR-015, ADR-016 and ADR-017.

T693 implemented `docs/artifacts/ruling-p112-p41-o1-release-self-review-v1.md` section 5.1, hunks E1 to E3.
T720 rewrote those three lines under `docs/artifacts/rulings-batch-d-v1.md` (R1 to R3); T721 re-pins them and
adds the pins SEC-T693-08 asked for (`docs/artifacts/security-review-t693-release-self-review-v1.md`):

- E1 (R1): `release-manager.md` Release Gate Policy item 5, verbatim, plus its decisive clauses one by one
  (the effect of a missing, stale or FAIL check row, the CONDITIONAL_PASS cap, the one name of the checker,
  "the release files", and the closed list of fields that may change after the check);
- E2 (R2): `release-manager.md` Gate Inputs row `Release files, independent check (commit: [sha])`;
- E3 (R3): `orchestrator.md` Release-gate pointer bullet;
- R4: `### Issued at commit` in the release-manager verdict block;
- R10: `Issued at commit` and `Independent check` in the `/prepare-release` verdict block and in
  `docs/releases/_template.md`;
- SEC-T693-08: the release-manager no-merge/no-tag constraint and the orchestrator tag preflight;
- T736 (plan-133): E1 and E3 after SEC-T720-04, SEC-T720-08 and SEC-T735-03; ADR-012's B1 (`validation-gates`
  § Verdict Rules) and B3 (`release-manager.md` Conditions line); the hotfix eligibility of SEC-T735-04
  (`release-workflow`); and the template's pointer sentence of SEC-T735-05. `PinsMatchRulings` shows that E1 and E3
  give the batch D ruling's text once the plan-133 edits are taken out, that plan-133 records those edits (the
  Changelog Preview wording in its § Changes after the first security review, and not in a ruling), and that B1
  and B3 are ADR-012's text;
- T801 (plan-156): ADR-015's C1 (two rules added to the B1 paragraph, after the owner-change sentence: a plan
  whose fix is "none possible in the harness", and a passed deadline) and C2 (one insertion in the `mitigation`
  slot and one in the `deadline` slot of the Conditions line), each clause by name. `PinsMatchRulings` shows
  that C1 and C2 are ADR-015's text and that B3 is ADR-012's line once the two C2 insertions are taken out;
- T805 (plan-157): ADR-016's D1 (the Security Engineer's confirming review as a fourth validity condition, "before
  the user is asked", the citing duty after the semicolon, and the consequence sentence), D2 (an earlier review at
  a later release), W1 (what the outcome record says), W2 ("An acceptance covers") and W3 (the plan's deadline in
  the Release gate inputs), each clause by name, with the user-only sentence of ADR-011 (SEC-T802-02).
  `PinsMatchRulings` compares D1, D2 and W1 to W3 with ADR-016, C1's second sentence (up to "tracked-debt
  register") and third sentence with ADR-015, and keeps ADR-015's own C1 text pinned as `C1_TEXT_ADR_015`;
- T958 (plan-229, the apply task of ADR-017): R1 (the verdict cites the plan or checkpoint section with its commit
  and the date the question was put; the top-level session compares and the acceptance fails closed), R2 (the dated
  statement is made before the user is asked; a review's reference point), R3 (two insertions in the `mitigation`
  slot), R4 (a Release gate input after W3) and R5 (the release manager's citing duty in item 2), each clause by name.
  The older texts stay pinned as `B1_RECORD_ADR_012`, `B1_TEXT_ADR_012`, `D2_TEXT_ADR_016` and
  `C2_MITIGATION_ADR_015`, and `PinsMatchRulings` compares R1 to R5 with ADR-017. T958 also pins SEC-T806-03 (the
  "An acceptance never covers" sentence) and the rest of SEC-T736-01: ADR-012 B2 in `security-engineer.md`,
  SEC-T720-05 in `orchestrator.md` Phase 5, the hotfix scope line of `release-workflow` § Guidelines, and the
  TD-T725-01 wording in `validate-tasks`, `validate-workflow`, `testing-strategy` and `release-workflow`.

Each pin is checked in the knowledge source and in every generated projection. The projection list is
checked against the `fileMap` of the platform manifests that `sync.mjs` reads. `MutationProof` restores the
old text (or breaks a clause) in a temporary copy and shows that the pins fail on it. Pure text tests: no
subprocess, no generator run.
"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tests._helpers.repo import docs_root, implementation_root, knowledge_root  # noqa: E402

AGENTS = knowledge_root() / "agents"
RM_PATH = AGENTS / "release-manager.md"
OR_PATH = AGENTS / "orchestrator.md"
PR_PATH = knowledge_root() / "commands" / "prepare-release.md"
TPL_PATH = docs_root() / "releases" / "_template.md"
VG_PATH = knowledge_root() / "skills" / "validation-gates" / "SKILL.md"
RW_PATH = knowledge_root() / "skills" / "release-workflow" / "SKILL.md"
SE_PATH = AGENTS / "security-engineer.md"
VT_PATH = knowledge_root() / "commands" / "validate-tasks.md"
VW_PATH = knowledge_root() / "commands" / "validate-workflow.md"
TS_PATH = knowledge_root() / "skills" / "testing-strategy" / "SKILL.md"
RULINGS_PATH = docs_root() / "artifacts" / "rulings-batch-d-v1.md"
ADR_012_PATH = docs_root() / "decisions" / "ADR-012-medium-acceptance-record.md"
ADR_015_PATH = docs_root() / "decisions" / "ADR-015-medium-plan-without-fix-and-passed-deadline.md"
ADR_011_PATH = docs_root() / "decisions" / "ADR-011-user-accepted-medium-at-release.md"
ADR_016_PATH = docs_root() / "decisions" / "ADR-016-security-engineer-confirmation-as-validity-condition.md"
ADR_017_PATH = docs_root() / "decisions" / "ADR-017-medium-acceptance-record-provenance.md"
PLAN_133_PATH = docs_root() / "plans" / "plan-133-batch-h-release-gate-text.md"
PLATFORMS = implementation_root() / "platforms"

# Confirmed against `implementation/platforms/*.json` `fileMap.agents` / `fileMap.commands` (T721, item c);
# `cline.json` maps neither, so no `.cline` projection exists. `codex.json` maps no commands and shares the skills
# of `antigravity.json`, which writes a command as the skill `emage-<command>` (ADR-019). `ProjectionList` keeps
# this in step.
RM_MIRRORS = (
    ".claude/agents/release-manager.md",
    ".github/agents/release-manager.agent.md",
    ".opencode/agents/release-manager.md",
    ".agents/agents/release-manager.md",
    ".codex/agents/release-manager.toml",
)
OR_MIRRORS = tuple(p.replace("release-manager", "orchestrator") for p in RM_MIRRORS)
PR_MIRRORS = (
    ".claude/commands/prepare-release.md",
    ".github/prompts/prepare-release.prompt.md",
    ".opencode/commands/prepare-release.md",
    ".agents/skills/emage-prepare-release/SKILL.md",
)
VG_MIRRORS = tuple(
    f".{platform}/skills/validation-gates/SKILL.md"
    for platform in ("agents", "claude", "cline", "github", "opencode")
)
RW_MIRRORS = tuple(p.replace("validation-gates", "release-workflow") for p in VG_MIRRORS)
SE_MIRRORS = tuple(p.replace("release-manager", "security-engineer") for p in RM_MIRRORS)
VT_MIRRORS = tuple(p.replace("prepare-release", "validate-tasks") for p in PR_MIRRORS)
VW_MIRRORS = tuple(p.replace("prepare-release", "validate-workflow") for p in PR_MIRRORS)
TS_MIRRORS = tuple(p.replace("validation-gates", "testing-strategy") for p in VG_MIRRORS)

# --- E1 (R1) ---------------------------------------------------------------------------------------------
E1_BEFORE = "4. Track blocker metadata in release notes: blocker ID, owner, ETA, mitigation."
E1_SCOPE = (
    "the release files you prepare (the version files, the changelog, and `docs/releases/vX.Y.Z.md` with its "
    "release notes and rollback plan) are your own work"
)
E1_CHECKER = (
    "(the `tech-lead` review by area, the orchestrator's recorded verification, or the top-level session's "
    "recorded verification; name which one)"
)
E1_FAIL = "If that row is missing or stale, or its status is FAIL, your verdict is FAIL;"
E1_CAP = (
    "if its status is CONDITIONAL_PASS, your verdict is at most CONDITIONAL_PASS and the check's conditions "
    "are conditions of your verdict (item 2)."
)
E1_COVERS = "The check covers the release files at the recorded commit."
E1_ROW_MISSING = "if the checker has, the row counts as missing."  # SEC-T735-03
# SEC-T720-08, as SEC-T735-03 changed it.
E1_INDEPENDENT = "The checker has not authored or edited the release files for this release; " + E1_ROW_MISSING
E1_CLOSED_TEXT = "No other text may be added after the check."  # SEC-T720-04
# The `###` sections of the agent's verdict block that may follow the check; `_text_section_errors` compares them.
E1_TEXT_SECTIONS = ("Gate Inputs", "Justification", "Conditions", "Blockers", "Changelog Preview")
E1_PREVIEW_NOTE = " (a summary of the checked changelog, nothing new)"  # SEC-T736-02: plan-133 records it.
E1_FIELDS = (
    "Status", "Open blockers", "Quality gates passed", "Quality gates failed", "Blocker IDs", "Timestamp",
    "Issued at commit", "Independent check",
)
E1_MAY_CHANGE = (
    "After it, only these may change: the `Release:` line under `## Gate Verdicts`; in `## RELEASE VERDICT`, "
    "the values of " + ", ".join(E1_FIELDS[:-1]) + " and " + E1_FIELDS[-1] + "; and the verdict text of that "
    "section, which is its opening paragraph and, below the field list, only " + ", ".join(E1_TEXT_SECTIONS)
    + E1_PREVIEW_NOTE + ", and the user's decisions as recorded. " + E1_CLOSED_TEXT
)
E1_OTHER_CHECKER = ", or another eligible checker if that party edited the files"  # SEC-T735-03
E1_STALE = (
    "Any other change, including Version or the Features, Fixes or Breaking changes counts, makes the check "
    "stale: report a blocker and have the same independent party re-run it on the new commit" + E1_OTHER_CHECKER
    + "; never re-run it yourself."
)
E1_LINE = (
    "5. Independent check of what you authored. This verdict aggregates the verdicts of other executors; "
    + E1_SCOPE + ", and `validation-gates` § Guidelines says gate executors should not review their own "
    "work. Do not issue a PASS or CONDITIONAL_PASS on those files alone: record in the Gate Inputs table who "
    "checked them independently " + E1_CHECKER + " and the commit that check covered. " + E1_INDEPENDENT + " "
    + E1_FAIL + " " + E1_CAP + " " + E1_COVERS + " " + E1_MAY_CHANGE + " " + E1_STALE + " Your verdict is an input to the "
    "top-level session's verification before the merge and to the user's approval of the tag, not a "
    "substitute for either. A check made by the top-level session does not replace its own verification "
    "before the merge."
)
E1_CLAUSES = {
    "scope (the release files)": E1_SCOPE, "checker name": E1_CHECKER, "FAIL effect": E1_FAIL,
    "CONDITIONAL_PASS cap": E1_CAP, "coverage": E1_COVERS, "closed field list": E1_MAY_CHANGE,
    "stale rule": E1_STALE, "independent checker": E1_INDEPENDENT, "no other text": E1_CLOSED_TEXT,
    "row counts as missing": E1_ROW_MISSING, "changelog preview note": E1_PREVIEW_NOTE,
}
# Fields of the `/prepare-release` verdict block that the check freezes (R1: "Any other change ...").
FROZEN_FIELDS = ("Version", "Features included", "Fixes included", "Breaking changes", "Release manager")

# --- E2 (R2), E3 (R3), R4, R10 ----------------------------------------------------------------------------
E2_BEFORE = "| Performance Check | PASS/FAIL | `perf-report-vN.md` |"
E2_LINE = (
    "| Release files, independent check (commit: [sha]) | PASS/CONDITIONAL_PASS/FAIL | "
    "[artifact; checker: tech-lead, orchestrator or top-level session] |"
)
E3_BEFORE = '- Delegate to `@release-manager`: "Verify release readiness. Produce VERDICT."'
E3_CHECKER = (
    "(a `@tech-lead` review by area, or your own recorded verification, named as the orchestrator's, or as "
    "the top-level session's when you run as the top-level session)"
)
# SEC-T720-08, as SEC-T735-03 changed it.
E3_INDEPENDENT = ", by a checker who has not authored or edited those files for this release,"
E3_LINE = (
    "- The release manager prepares the release files (Core Workflow, Phase 5, step 2): the version files, "
    "the changelog and `docs/releases/vX.Y.Z.md`. Obtain the independent check of those files first "
    + E3_CHECKER + E3_INDEPENDENT + " and give the release manager its artifact and commit; `release-manager` § Release Gate "
    "Policy item 5 requires it. That check does not replace the top-level session's own verification before "
    "the merge."
)
R4_BEFORE = "### Version: [vX.Y.Z]"
R4_LINE = "### Issued at commit: [sha the release files were at when you issued this verdict, before you wrote it]"
R4_BLOCK_START = "## RELEASE VERDICT: [PASS | CONDITIONAL_PASS | FAIL]"
R10_BEFORE = "- **Timestamp**: <ISO-8601>"
R10_LINES = (
    "- **Issued at commit**: <sha the release files were at when the verdict was issued>",
    "- **Independent check**: <PASS | CONDITIONAL_PASS | FAIL> at <sha>, by "
    "<tech-lead | orchestrator | top-level session>",
)

# --- SEC-T693-08 ------------------------------------------------------------------------------------------
NO_MERGE_LINE = (
    "- DO NOT merge a merge request, create or push a tag, or create a GitLab release: the top-level session "
    "does these with the user's approval, whatever the shell and the token would allow."
)
PREFLIGHT_HEADING = "## Release Workflow Preflights"
PREFLIGHT_LINE = "**MANDATORY** before a release tag is cut (the top-level session cuts it, with the user's approval):"

# --- ADR-012 B1 (`validation-gates` § Verdict Rules) and B3 (`release-manager.md` Conditions line) ---------
VG_RULES_HEADING = "### Verdict Rules"
B1_OPENING = "**Security findings never qualify for CONDITIONAL_PASS, except one graded medium as stated below.**"
B1_RELEASE = "the release version the user was asked about"
B1_PLAN_SHOWN = "its remediation plan (owner, fix, deadline) as shown to the user"
# ADR-012 row B1's first sentence as that record gives it; ADR-017 row R1 extends it in the live text.
B1_RECORD_ADR_012 = (
    "The acceptance holds only if the release verdict records the user's words verbatim with the date, the "
    "finding's id and grade, " + B1_RELEASE + ", and " + B1_PLAN_SHOWN + "."
)
# --- ADR-017 R1 (T958): the cited section and the top-level session's comparison (SEC-T735-06) --------------
R1_CITES = "and cites the plan or checkpoint section that records the question verbatim"
R1_COMMIT = ", with the commit that recorded it"
R1_DATE_PUT = "and the date the question was put"
R1_SOURCE = ", " + R1_CITES + R1_COMMIT + " " + R1_DATE_PUT
B1_RECORD = B1_RECORD_ADR_012[:-1] + R1_SOURCE + "."
R1_COMPARES = (
    "Before the release is merged, the top-level session's recorded verification compares the verdict's record of "
    "the user's words, the release version and the plan with that section"
)
R1_MISMATCH = "if the section is missing or does not match"
R1_VOID = R1_MISMATCH + ", the acceptance does not hold."
R1_COMPARE = R1_COMPARES + "; " + R1_VOID
B1_NEW_ACCEPTANCE = "Moving the deadline later or changing the fix needs the user's new acceptance"
B1_LAPSED = "a deadline that passes before the release ships counts as moved later"  # SEC-T735-02
B1_OWNER = (  # SEC-T735-01
    "A change of the plan's owner needs no new acceptance, but the verdict records both the owner shown to the "
    "user and the current owner."
)
B1_TEXT_ADR_012 = B1_RECORD_ADR_012 + " " + B1_NEW_ACCEPTANCE + ", and " + B1_LAPSED + ". " + B1_OWNER
B1_TEXT = B1_RECORD + " " + R1_COMPARE + " " + B1_NEW_ACCEPTANCE + ", and " + B1_LAPSED + ". " + B1_OWNER
B1_CLAUSES = {
    "release version": B1_RELEASE, "plan as shown to the user": B1_PLAN_SHOWN,
    "new acceptance": B1_NEW_ACCEPTANCE, "lapsed deadline": B1_LAPSED, "owner change": B1_OWNER, "whole text": B1_TEXT,
}
# --- ADR-015 C1: two rules after B1's owner sentence, in the same paragraph (T801) ---------------------------
C1_NO_FIX = 'The plan\'s fix may be "none possible in the harness" only when the plan'
C1_CLOSER = "names who could close the finding outside the harness"
C1_CLOSER_USER = "(it may be the user)"  # O7
C1_PLAIN = "states plainly that no harness fix exists"
C1_REVIEW_DATE = "sets a review date"
# ADR-015's wording of the confirmation (O4); ADR-016 row D1 replaced it in the live text.
C1_CONFIRMED_ADR_015 = "the Security Engineer's review of the finding confirms that no harness fix exists"
C1_CITED_ADR_015 = "the question to the user cites it"
C1_IS_DEADLINE = "The review date is then the plan's deadline"  # O1
C1_NO_LIMIT = "with no limit other than being still ahead when the release ships"  # O2
C1_OUTCOME = "on it the plan's owner records the outcome in the tracked-debt register"  # O3
C1_PASSED = "When the deadline of an accepted finding's plan has passed"
C1_WHEREVER = "after an earlier release or before this one ships"  # O6
C1_CURE = "the user's new, dated acceptance with a new plan and a deadline still ahead replaces the old one"
C1_STATEMENT = (  # O5
    "the verdict's Conditions line says that the old deadline passed and names its date and the release the old "
    "acceptance was given for"
)
C1_PLAN_DOES = C1_NO_FIX + " " + C1_CLOSER + " " + C1_CLOSER_USER + ", " + C1_PLAIN + ", and " + C1_REVIEW_DATE
C1_SENTENCE_1_ADR_015 = C1_PLAN_DOES + "; " + C1_CONFIRMED_ADR_015 + ", and " + C1_CITED_ADR_015 + "."
C1_SENTENCE_2_ADR_015 = C1_IS_DEADLINE + ", " + C1_NO_LIMIT + ", and " + C1_OUTCOME + "."
C1_RULE_2 = C1_PASSED + ", " + C1_WHEREVER + ", " + C1_CURE + ", and " + C1_STATEMENT + "."
# ADR-015 row C1 as that record gives it. The live text differs in its first sentence (D1, D2) and by W1.
C1_TEXT_ADR_015 = C1_SENTENCE_1_ADR_015 + " " + C1_SENTENCE_2_ADR_015 + " " + C1_RULE_2
# --- ADR-016 D1, D2 and W1 to W3 (T805) ----------------------------------------------------------------------
D1_ONLY_WHEN = "and only when the Security Engineer's review of the finding confirms"
D1_BEFORE_ASKED = "before the user is asked"  # O-B
C1_CONFIRMED = D1_ONLY_WHEN + ", " + D1_BEFORE_ASKED + ", that no harness fix exists"
C1_CITED = "the question to the user cites that review"
D1_CITING_DUTY = " that no harness fix exists; " + C1_CITED + ". "  # O-A: after the semicolon, outside "only when"
D1_FOUR = "any one of these four"
D1_NOT_VALID = "is not a valid plan"
D1_VOID = "the acceptance does not hold"
D1_CONSEQUENCE = "A plan that lacks " + D1_FOUR + " " + D1_NOT_VALID + ", and " + D1_VOID + "."
D1_TEXT = C1_PLAN_DOES + ", " + C1_CONFIRMED + "; " + C1_CITED + ". " + D1_CONSEQUENCE
D2_LATER = "At a later release that ships the finding"  # O-C
D2_DATED = "the Security Engineer's dated statement"
D2_FOR_RELEASE_ADR_016 = ", for that release, that it still holds."
D2_TEXT_ADR_016 = D2_LATER + ", an earlier review confirms only with " + D2_DATED + D2_FOR_RELEASE_ADR_016
# ADR-017 R2 (T958, SEC-T806-01): the statement is made before the user is asked, and its reference point.
R2_BEFORE_ASKED = "made for that release before the user is asked"
D2_FOR_RELEASE = ", " + R2_BEFORE_ASKED + ", that it still holds."
D2_TEXT = D2_LATER + ", an earlier review confirms only with " + D2_DATED + D2_FOR_RELEASE
R2_REFERENCE = (
    "A review is made for the release it names, or, if it names none, for the first release the user is asked about "
    'after its date; "earlier" and "later" count from that release.'
)
W1_PAREN = (  # SEC-T802-01
    "(whether a harness fix now exists and whether the outside closer is still right; a fix that now exists is a "
    "changed fix)"
)
W1_TEXT = "and " + C1_OUTCOME + " " + W1_PAREN + "."
C1_SENTENCE_2 = C1_SENTENCE_2_ADR_015[:-1] + " " + W1_PAREN + "."
C1_RULE_1 = D1_TEXT + " " + D2_TEXT + " " + R2_REFERENCE + " " + C1_SENTENCE_2
C1_TEXT = C1_RULE_1 + " " + C1_RULE_2
W2_TEXT = "An acceptance covers only the release it was given for:"  # SEC-T802-02
W2_TEXT_ADR_011 = "It covers only the release it was given for:"
W2_SENTENCE = (
    W2_TEXT + " at the next release that ships the finding, the finding blocks again until it is fixed or the user "
    "accepts it again for that release."
)
USER_ONLY = "Only the user can accept it; no agent grants, extends or infers an acceptance."  # ADR-011
W3_DEADLINE = "and its plan's deadline"  # SEC-T802-04
W3_TEXT = "with the release each acceptance was given for " + W3_DEADLINE + " (\u00a7 Verdict Rules:"
W3_HEADING = "### Release Gate"
W3_LINE = (
    "- Every security finding graded medium that an earlier release shipped under the user's acceptance and that is "
    "not yet fixed, " + W3_TEXT + " each blocks this release until it is fixed or the user accepts it for this "
    "release)"
)
# --- ADR-017 R4 (Release gate input after W3) and R5 (release-manager item 2) (T958) ------------------------
R4_INPUT_DATE = "the Security Engineer's confirming review with its date"
R4_INPUT_LINE = (
    "- For every security finding graded medium that the user accepted for this release: the plan or checkpoint "
    "section that records the question verbatim, with its commit and the date the question was put, and, if the "
    "plan's fix is \"none possible in the harness\", " + R4_INPUT_DATE + " and, at a later release, the Security "
    "Engineer's dated statement for this release (\u00a7 Verdict Rules)"
)
RM_ITEM_2 = "2. Require explicit risk acceptance for any `conditional_pass` prior to production deployment."
RM_RECORDS = (
    "You record the user's acceptance in the verdict; you never grant, extend or infer one, and an acceptance given "
    "for an earlier release does not cover this one."
)
R5_NO_SELF_COMPARE = "you do not compare your record with that source yourself"
R5_DUTY = (
    "In the `mitigation` slot you cite where the question was put on record; " + R5_NO_SELF_COMPARE + ", because "
    "the top-level session's verification before the merge does (skill `validation-gates` \u00a7 Verdict Rules)."
)
ADR_016_CLAUSES = {
    # T958: with their commas, since ADR-017 R1 and R2 also say "the acceptance does not hold" and "before the user
    # is asked".
    "and only when": D1_ONLY_WHEN, "before the user is asked": ", " + D1_BEFORE_ASKED + ",",
    "citing duty after the semicolon": D1_CITING_DUTY, "consequence sentence": D1_CONSEQUENCE,
    "any one of these four": D1_FOUR, "not a valid plan": D1_NOT_VALID, "the acceptance does not hold": ", and " + D1_VOID + ".",
    "D1 whole text": D1_TEXT, "D2 whole text": D2_TEXT, "D2 later release": D2_LATER,
    "D2 dated statement": D2_DATED, "D2 for that release": D2_FOR_RELEASE,
    "D2 directly after D1": D1_TEXT + " " + D2_TEXT + " " + R2_REFERENCE + " " + C1_IS_DEADLINE,
    "W1 parenthesis": W1_PAREN, "W1 whole text": W1_TEXT, "W2 an acceptance covers": W2_TEXT,
    "W2 sentence directly after C1": C1_TEXT + " " + W2_SENTENCE,
    "user-only acceptance": USER_ONLY + " " + B1_RECORD,
}
# The wording ADR-016 replaced; it must not return to the paragraph.
ADR_016_OLD = (C1_CONFIRMED_ADR_015, C1_CITED_ADR_015, W2_TEXT_ADR_011, C1_OUTCOME + ".")
# The wording ADR-017 replaced; it must not return to the paragraph. ADR-017 names D2; B1's old first sentence is
# added because the R1 mutation that drops the citation restores it exactly.
ADR_017_OLD = (D2_TEXT_ADR_016, B1_RECORD_ADR_012)
ADR_017_CLAUSES = {
    "verdict cites the section": R1_CITES, "commit that recorded it": R1_CITES + R1_COMMIT,
    "date the question was put": R1_COMMIT + " " + R1_DATE_PUT, "top-level session compares": R1_COMPARES,
    "missing or does not match": R1_MISMATCH, "acceptance does not hold (R1)": R1_VOID,
    "R1 whole text": B1_RECORD + " " + R1_COMPARE,
    "made for that release before the user is asked": D2_FOR_RELEASE, "reference point": R2_REFERENCE,
}
# SEC-T806-03: the limit of the whole acceptance route, directly after W2's sentence.
NEVER_COVERS = (
    "An acceptance never covers a security finding graded critical or high, a breach of an Immutable Security "
    "Constraint, or a required security control that is omitted, removed, disabled or weakened."
)
NEVER_COVERS_CLAUSES = {"acceptance never covers": NEVER_COVERS, "never covers after W2": W2_SENTENCE + " " + NEVER_COVERS}
C1_CLAUSES = {
    "fix none possible, only when": C1_NO_FIX, "outside closer": C1_CLOSER, "closer may be the user": C1_CLOSER_USER,
    "plain statement": C1_PLAIN, "review date": C1_REVIEW_DATE, "security review confirms": C1_CONFIRMED,
    "question cites the review": C1_CITED, "review date is the deadline": C1_IS_DEADLINE,
    "no other limit": C1_NO_LIMIT, "owner records the outcome": C1_OUTCOME, "passed deadline": C1_PASSED,
    "after a release or before this one": C1_WHEREVER, "new acceptance cures": C1_CURE,
    "conditions line statement": C1_STATEMENT, "whole text": C1_TEXT,
    "directly after the owner sentence": B1_OWNER + " " + C1_TEXT,
}
B3_BEFORE = "### Conditions (if CONDITIONAL_PASS)"
B3_WORDS = "for a security finding, the user, with the words verbatim and the date"
B3_GRADE = "grade=[for a security finding, its grade]"
B3_RELEASE = "release=[for a security finding, " + B1_RELEASE + "]"
B3_OWNER_FIX = "the remediation plan as shown to the user, with its owner and fix"
B3_CURRENT_OWNER = ", and the current owner if it has changed"  # SEC-T735-01
B3_PLAN = "for a security finding, " + B3_OWNER_FIX + B3_CURRENT_OWNER
B3_LAPSED = " or passes before the release ships,"  # SEC-T735-02
B3_DEADLINE = "or sooner if the deadline moves later" + B3_LAPSED + " or the fix changes"
# ADR-015 C2 (T801): one insertion in the `mitigation` slot, one in the `deadline` slot.
C2_NO_FIX = '; if the fix is "none possible in the harness"'
C2_CLOSER = "who could close it outside the harness"
C2_PLAIN = "the plain statement that no harness fix exists"
C2_CONFIRMED = "with the Security Engineer review that confirms it"
C2_REVIEW_DATE = "and the review date, which is the plan's deadline"
C2_MITIGATION_ADR_015 = C2_NO_FIX + ", " + C2_CLOSER + ", " + C2_PLAIN + " " + C2_CONFIRMED + ", " + C2_REVIEW_DATE
# ADR-017 R3 (T958, SEC-T806-02 and SEC-T735-06): two insertions in the `mitigation` slot.
R3_SOURCE = (
    ", and the plan or checkpoint section that records the question verbatim, with the commit that recorded it and "
    "the date the question was put"
)
R3_REVIEW_DATE = "that review's artifact and date"
R3_STATEMENT = "at a later release, the Security Engineer's dated statement for this release with its date"
R3_DATES = ", " + R3_REVIEW_DATE + " and, " + R3_STATEMENT
C2_MITIGATION = C2_NO_FIX + ", " + C2_CLOSER + ", " + C2_PLAIN + " " + C2_CONFIRMED + R3_DATES + ", " + C2_REVIEW_DATE
C2_PASSED = "; if an earlier plan's deadline for this finding has passed"
C2_STATEMENT = "the statement that it passed"
C2_OLD_DATE = ", its date,"
C2_OLD_RELEASE = "and the release the old acceptance was given for"
C2_DEADLINE = C2_PASSED + ", " + C2_STATEMENT + C2_OLD_DATE + " " + C2_OLD_RELEASE
B3_LINE = (
    "- [Gate/Finding \u2014 never a security finding, except a `SECURITY:MEDIUM` the user accepted for this release "
    "(item 2)]: risk_accepted_by=@[who; " + B3_WORDS + "], " + B3_GRADE + ", " + B3_RELEASE + ", mitigation=[what; "
    + B3_PLAN + R3_SOURCE + C2_MITIGATION + "], deadline=[next release cycle or earlier; for a security finding, the remediation "
    "plan's deadline, and a new acceptance by the user at the next release that ships it, " + B3_DEADLINE + C2_DEADLINE + "]"
)
B3_LINE_ADR_012 = B3_LINE.replace(R3_SOURCE, "").replace(C2_MITIGATION, "").replace(C2_DEADLINE, "")
R3_SLOT = "mitigation=[what; " + B3_PLAN + R3_SOURCE + C2_MITIGATION + "]"  # ADR-017 R3's slot "for reference"
B3_CLAUSES = {
    "the user's words and date": B3_WORDS, "grade": B3_GRADE, "release": B3_RELEASE,
    "the plan's owner and fix": B3_OWNER_FIX, "current owner": B3_CURRENT_OWNER, "lapsed deadline": B3_LAPSED,
    "deadline move": B3_DEADLINE, "R3 cited section": R3_SOURCE, "R3 dates": R3_DATES,
    "R3 review's artifact and date": R3_REVIEW_DATE, "R3 dated statement": R3_STATEMENT,
    "R3 source after the current owner": B3_CURRENT_OWNER + R3_SOURCE + C2_NO_FIX,
    "R3 dates after the confirming review": C2_CONFIRMED + R3_DATES + ", " + C2_REVIEW_DATE,
}
C2_CLAUSES = {
    "fix none possible": C2_NO_FIX, "outside closer": C2_CLOSER, "plain statement": C2_PLAIN,
    "security review confirms": C2_CONFIRMED, "review date is the deadline": C2_REVIEW_DATE,
    "mitigation slot": B3_CURRENT_OWNER + R3_SOURCE + C2_MITIGATION + "], deadline=[",
    "passed deadline": C2_PASSED, "statement that it passed": C2_STATEMENT, "old deadline's date": C2_OLD_DATE,
    "release of the old acceptance": C2_OLD_RELEASE, "deadline slot": " or the fix changes" + C2_DEADLINE + "]",
}

# --- SEC-T735-04 (`release-workflow` § 5) and SEC-T735-05 (`docs/releases/_template.md`) ---------------------
RW_CLAUSES = {
    "present in the released version": "Confirm the issue is present in the released version and eligible:",
    "security engineer confirms": "(`security-guidelines.md`), which `@security-engineer` confirms",
    "design impact": "a fix with design impact does not take this fast track",
    "security gate": (
        "- Security gate: **REQUIRED if security-related**, and always for an issue eligible as a breach or a "
        "weakened control;"
    ),
}
# SEC-T736-01 (rest), T958: `release-workflow` § Guidelines hotfix scope (SEC-T720-06, plan-133 "Line 233").
RW_HOTFIX_LINE = (
    "- Hotfixes are for issues graded critical or high on their own scale (\u00a7 5, step 1), and for a breach of an "
    "Immutable Security Constraint or a required security control omitted, removed, disabled or weakened, whatever "
    "its grade. Other medium or low issues wait for the next regular release."
)
RW_HOTFIX_OLD = (
    "- Hotfixes are for issues graded critical or high on their own scale (\u00a7 5, step 1) only. Medium/low issues "
    "wait for the next regular release."
)
RW_CLAUSES["hotfix scope line"] = RW_HOTFIX_LINE

# --- SEC-T736-01 (rest), T958: ADR-012 B2, SEC-T720-05 and TD-T725-01 -------------------------------------
B2_OLD = "is due by its remediation plan's deadline and needs a new acceptance at the next release that ships it;"
B2_SOONER = ", or sooner if the deadline moves later or passes before the release ships, or the fix changes;"
B2_TEXT = B2_OLD[:-1] + B2_SOONER
SE_SLA_START = "Each SLA is the latest point by which the fix is due."
OR_DEPLOY_OLD = "after the Release Gate verdict is PASS or CONDITIONAL_PASS"
OR_DEPLOY_ACCEPTANCE = (
    "after the Release Gate verdict is PASS, or CONDITIONAL_PASS with the explicit risk acceptance `release-manager` "
    "\u00a7 Release Gate Policy item 2 requires recorded in the verdict"
)
OR_DEPLOY_LINE = "4. Delegate to **@devops-engineer** for production deployment, " + OR_DEPLOY_ACCEPTANCE
VT_LINE = "2. Before a release"
VT_OLD = "2. Before `/prepare-release`"
AUTHORING_ONLY = "`prepare-release` (authoring repository only)"
RW_AUTHORING = "the release notes document into which the authoring repository's `/prepare-release` step 7 writes"

TPL_POINTER = (
    "If the Status is CONDITIONAL_PASS, list the conditions below the fields, in the Conditions format of the "
    "`release-manager` verdict block. A `SECURITY:MEDIUM` the user accepted for this release fills every slot of "
    "that format."
)
# R10b put the two fields last before `## Rollback Plan`. SEC-T735-05 adds one sentence, not a field, between them.
TPL_TAIL = ["", TPL_POINTER, "", "## Rollback Plan"]

# --- Old text that must not return ------------------------------------------------------------------------
# SEC-T693-01 (user decision "fix 01", 2026-10-31).
E1_OLD_SENTENCE = "If the document changed after that commit, the check is stale: report it as a blocker or re-run it."
# The T693 wording that R1 to R3 replaced (as pinned by this file before T721).
OLD_E1_LINE = (
    "5. Independent check of what you authored. This verdict aggregates the verdicts of other executors; the "
    "release document you prepare (version markers, changelog, release notes, rollback plan) is your own work, "
    "and `validation-gates` § Guidelines says gate executors should not review their own work. Do not issue a "
    "PASS or CONDITIONAL_PASS on that document alone: record in the Gate Inputs table who checked it "
    "independently (the `tech-lead` review by area, or the top-level session's own verification) and the "
    "commit that check covered. The check covers the document at the recorded commit; after it, only the "
    "`## RELEASE VERDICT` section and the `Release:` line under `## Gate Verdicts` may change. Any other "
    "change makes the check stale: report a blocker and have the same independent party re-run it on the new "
    "commit; never re-run it yourself. Your verdict is an input to the top-level session's verification before "
    "the merge and to the user's approval of the tag, not a substitute for either."
)
OLD_E2_LINE = (
    "| Release document, independent check (commit: [sha]) | PASS/CONDITIONAL_PASS/FAIL | "
    "[reviewer artifact, or the top-level session's recorded verification] |"
)
OLD_E3_LINE = (
    "- The release manager prepares `docs/releases/vX.Y.Z.md` (Core Workflow, Phase 5, step 2), so obtain the "
    "independent check of that document first (a `@tech-lead` review by area, or your own verification) and "
    "give the release manager its artifact and commit; `release-manager` § Release Gate Policy item 5 "
    "requires it."
)
# The batch D wording of R1 and R3: the pins without plan-133's edits. `PinsMatchRulings` checks them against
# `rulings-batch-d-v1.md`, which is immutable, so a stray change to a pin cannot pass as a plan-133 edit.
RULED_R1_TEXT = (
    "which is its opening paragraph and what you add below the field list (Gate Inputs, Justification, Conditions, "
    "Blockers, and the user's decisions as recorded)."
)
RULED_R1 = E1_LINE.replace(E1_INDEPENDENT + " ", "").replace(E1_OTHER_CHECKER, "").replace(
    E1_MAY_CHANGE[E1_MAY_CHANGE.index("which is its opening paragraph"):], RULED_R1_TEXT)
RULED_R3 = E3_LINE.replace(E3_INDEPENDENT, "")
CORE_P5_STEP2 = "2. Delegate to **@release-manager** for versioning, changelog, release preparation"


def _lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()


def _section(lines: list[str], heading: str) -> list[str]:
    """Lines under `heading` up to the next heading of the same or a higher level."""
    level = len(heading) - len(heading.lstrip("#"))
    start = lines.index(heading)
    out = []
    for line in lines[start + 1:]:
        stripped = line.lstrip("#")
        if line.startswith("#") and stripped.startswith(" ") and len(line) - len(stripped) <= level:
            break
        out.append(line)
    return out


def _files(knowledge: Path, mirrors: tuple[str, ...]) -> list[tuple[str, Path]]:
    files = [(str(knowledge.relative_to(knowledge_root().parent)), knowledge)]
    return files + [(rel, implementation_root() / rel) for rel in mirrors]


def _hunk_errors(lines: list[str], before: str, added: str, gap: int = 0) -> list[str]:
    """`added` occurs once, `gap` blank lines after the one `before` line."""
    errors = []
    if lines.count(before) != 1:
        errors.append(f"Before line must occur exactly once: {before[:60]!r}")
    if lines.count(added) != 1:
        errors.append(f"added line must occur exactly once: {added[:60]!r}")
    if errors:
        return errors
    i = lines.index(before)
    if lines[i + 1:i + 1 + gap] != [""] * gap or lines[i + 1 + gap] != added:
        errors.append(f"added line must follow its Before line ({gap} blank between): {added[:60]!r}")
    return errors


def _absent_errors(lines: list[str], *old: str) -> list[str]:
    text = "\n".join(lines)
    return [f"old text came back: {o[:60]!r}" for o in old if o in text]


def _e1_errors(lines: list[str]) -> list[str]:
    errors = _hunk_errors(lines, E1_BEFORE, E1_LINE)
    errors += _absent_errors(lines, E1_OLD_SENTENCE, OLD_E1_LINE, RULED_R1)
    item5 = next((ln for ln in lines if ln.startswith("5. Independent check of what you authored.")), "")
    errors += [f"E1 clause missing: {name}" for name, clause in E1_CLAUSES.items() if clause not in item5]
    if "### Release Gate Policy" not in lines:
        return errors + ["§ Release Gate Policy is missing"]
    policy = _section(lines, "### Release Gate Policy")
    if E1_LINE not in policy:
        errors.append("item 5 must sit in § Release Gate Policy")
    items = [ln[:2] for ln in policy if ln[:2] in {f"{n}." for n in range(1, 10)}]
    if items != ["1.", "2.", "3.", "4.", "5."]:
        errors.append("Release Gate Policy must be items 1 to 5")
    return errors


def _e2_errors(lines: list[str]) -> list[str]:
    errors = _hunk_errors(lines, E2_BEFORE, E2_LINE) + _absent_errors(lines, OLD_E2_LINE)
    if "### Gate Inputs" in lines and E2_LINE not in _section(lines, "### Gate Inputs"):
        errors.append("the row must sit in the Gate Inputs table")
    return errors


def _e3_errors(lines: list[str]) -> list[str]:
    errors = _hunk_errors(lines, E3_BEFORE, E3_LINE) + _absent_errors(lines, OLD_E3_LINE, RULED_R3)
    for name, clause in (("checker name", E3_CHECKER), ("scope", "prepares the release files"),
                         ("independent checker", E3_INDEPENDENT)):
        if not any(clause in ln for ln in lines):
            errors.append(f"E3 clause missing: {name}")
    if not errors and lines[lines.index(E3_BEFORE) - 1] != "**RELEASE GATE** (before deployment):":
        errors.append("the pointer must sit under the Release gate")
    return errors


def _r4_errors(lines: list[str]) -> list[str]:
    errors = _hunk_errors(lines, R4_BEFORE, R4_LINE, gap=1)
    if errors:
        return errors
    if lines.count(R4_BLOCK_START) != 1 or lines.index(R4_BLOCK_START) > lines.index(R4_BEFORE):
        errors.append("Issued at commit must sit in the agent's RELEASE VERDICT block")
    return errors


def _r10_errors(lines: list[str]) -> list[str]:
    errors = _hunk_errors(lines, R10_BEFORE, R10_LINES[0]) + _hunk_errors(lines, R10_LINES[0], R10_LINES[1])
    if not errors and "## RELEASE VERDICT" not in lines[:lines.index(R10_BEFORE)]:
        errors.append("the R10 fields must sit in the ## RELEASE VERDICT block")
    return errors


def _b1_errors(lines: list[str]) -> list[str]:
    """ADR-012 B1, ADR-015 C1, ADR-016 D1, D2, W1, W2, ADR-017 R1, R2 and SEC-T806-03, clause by clause, in the one
    paragraph of § Verdict Rules that opens with the rule."""
    if VG_RULES_HEADING not in lines:
        return ["§ Verdict Rules is missing"]
    paragraphs = [ln for ln in _section(lines, VG_RULES_HEADING) if ln.startswith(B1_OPENING)]
    if len(paragraphs) != 1:
        return ["B1 paragraph must open with the rule, once, in § Verdict Rules"]
    errors = [f"B1 clause missing: {name}" for name, clause in B1_CLAUSES.items() if clause not in paragraphs[0]]
    errors += [f"C1 clause missing: {name}" for name, clause in C1_CLAUSES.items() if clause not in paragraphs[0]]
    errors += [f"ADR-016 clause missing: {name}" for name, clause in ADR_016_CLAUSES.items()
               if clause not in paragraphs[0]]
    errors += [f"ADR-017 clause missing: {name}" for name, clause in ADR_017_CLAUSES.items()
               if clause not in paragraphs[0]]
    errors += [f"SEC-T806-03 clause missing: {name}" for name, clause in NEVER_COVERS_CLAUSES.items()
               if clause not in paragraphs[0]]
    return errors + _absent_errors(paragraphs, *ADR_016_OLD, *ADR_017_OLD)


def _w3_errors(lines: list[str]) -> list[str]:
    """ADR-016 W3: the accepted-MEDIUM input line of the Release gate, verbatim, once, with the plan's deadline."""
    if lines.count(W3_HEADING) != 1:
        return ["the Release Gate input list is missing"]
    inputs = _section(lines, W3_HEADING)
    line = next((ln for ln in inputs if ln.startswith("- Every security finding graded medium")), "")
    errors = [] if W3_DEADLINE in line else ["W3 clause missing: and its plan's deadline"]
    if lines.count(W3_LINE) != 1 or W3_LINE not in inputs:
        errors.append("W3 line must occur exactly once, verbatim, in the Release Gate inputs")
    return errors


def _b3_errors(lines: list[str]) -> list[str]:
    """ADR-012 B3 with ADR-015 C2: the Conditions line, verbatim and clause by clause, directly under its heading."""
    errors = _hunk_errors(lines, B3_BEFORE, B3_LINE)
    line = next((ln for ln in lines if ln.startswith("- [Gate/Finding")), "")
    errors += [f"B3 clause missing: {name}" for name, clause in B3_CLAUSES.items() if clause not in line]
    return errors + [f"C2 clause missing: {name}" for name, clause in C2_CLAUSES.items() if clause not in line]


def _rw_errors(lines: list[str]) -> list[str]:
    """SEC-T735-04: each hotfix eligibility clause, once."""
    text = "\n".join(lines)
    return [f"RW clause must occur once: {name}" for name, clause in RW_CLAUSES.items() if text.count(clause) != 1]


def _r4_input_errors(lines: list[str]) -> list[str]:
    """ADR-017 R4: the cited-section input line, verbatim, once, in the Release Gate inputs, directly after W3."""
    if lines.count(W3_HEADING) != 1:
        return ["the Release Gate input list is missing"]
    line = next((ln for ln in lines if ln.startswith("- For every security finding graded medium")), "")
    errors = [] if R4_INPUT_DATE in line else ["R4 clause missing: confirming review with its date"]
    errors += _hunk_errors(lines, W3_LINE, R4_INPUT_LINE)
    if R4_INPUT_LINE not in _section(lines, W3_HEADING):
        errors.append("R4 line must sit in the Release Gate inputs")
    return errors


def _r5_errors(lines: list[str]) -> list[str]:
    """ADR-017 R5: the release manager's citing duty, once, in item 2, directly after the record sentence."""
    item2 = [ln for ln in lines if ln.startswith(RM_ITEM_2)]
    if len(item2) != 1:
        return ["Release Gate Policy item 2 must occur once"]
    errors = [] if R5_NO_SELF_COMPARE in item2[0] else ["R5 clause missing: no self-compare"]
    if "\n".join(lines).count(R5_DUTY) != 1:
        errors.append("R5 sentence must occur exactly once, verbatim")
    if RM_RECORDS + " " + R5_DUTY not in item2[0]:
        errors.append("R5 sentence must sit in item 2, directly after the record sentence")
    return errors


def _b2_errors(lines: list[str]) -> list[str]:
    """ADR-012 B2 (SEC-T736-01): the accepted-MEDIUM due point in the Security Engineer's SLA paragraph."""
    sla = [ln for ln in lines if ln.startswith(SE_SLA_START)]
    if len(sla) != 1:
        return ["the SLA paragraph must occur once"]
    errors = [] if B2_SOONER in sla[0] else ["B2 clause missing: or sooner"]
    if "\n".join(lines).count(B2_TEXT) != 1:
        errors.append("B2 text must occur exactly once, verbatim")
    return errors + _absent_errors(lines, B2_OLD)


def _or_deploy_errors(lines: list[str]) -> list[str]:
    """SEC-T720-05 (SEC-T736-01): Phase 5 step 4 repeats that item 2's risk acceptance is recorded."""
    errors = [] if lines.count(OR_DEPLOY_LINE) == 1 else ["SEC-T720-05 line must occur exactly once, verbatim"]
    errors += _absent_errors(lines, OR_DEPLOY_OLD)
    core = _section(lines, "## Core Workflow") if "## Core Workflow" in lines else []
    phase5 = next((ln for ln in core if ln.startswith("### Phase 5:")), None)
    if phase5 is None or OR_DEPLOY_LINE not in _section(core, phase5):
        errors.append("SEC-T720-05 line must sit in Core Workflow, Phase 5")
    return errors


def _authoring_only_errors(lines: list[str]) -> list[str]:
    """TD-T725-01 (SEC-T736-01): `prepare-release` is named as the authoring repository's only."""
    text = "\n".join(lines)
    errors = [] if text.count(AUTHORING_ONLY) == 1 else ["TD-T725-01: the authoring-only marker must occur once"]
    if "`prepare-release`," in text:
        errors.append("TD-T725-01: unmarked prepare-release came back")
    return errors


def _vt_errors(lines: list[str]) -> list[str]:
    """TD-T725-01 (SEC-T736-01): `/validate-tasks` names a release, not the authoring-only command."""
    errors = [] if lines.count(VT_LINE) == 1 else ["TD-T725-01: 'Before a release' must occur once"]
    return errors + _absent_errors(lines, VT_OLD)


def _rw_authoring_errors(lines: list[str]) -> list[str]:
    """TD-T725-01 (SEC-T736-01): `release-workflow` § 4 names the command as the authoring repository's."""
    # On Codex and Antigravity a command is the skill `emage-<command>` (ADR-019 D2, TL-T1010-04).
    if "\n".join(lines).replace("`emage-prepare-release`", "`/prepare-release`").count(RW_AUTHORING) != 1:
        return ["TD-T725-01: release-workflow must name /prepare-release as the authoring repository's, once"]
    return []


def _template_tail_errors(lines: list[str]) -> list[str]:
    """SEC-T735-05: after the last R10 field comes the pointer sentence, then `## Rollback Plan`, and nothing else."""
    if lines.count(R10_LINES[1]) != 1:
        return ["the template's Independent check field must occur once"]
    i = lines.index(R10_LINES[1])
    if lines[i + 1:i + 1 + len(TPL_TAIL)] != TPL_TAIL:
        return ["the template's verdict block must end with the pointer sentence, then ## Rollback Plan"]
    return []


def _no_merge_errors(lines: list[str]) -> list[str]:
    if lines.count(NO_MERGE_LINE) != 1:
        return ["the no-merge/no-tag/no-release constraint must occur exactly once, verbatim"]
    if "## Constraints" not in lines or NO_MERGE_LINE not in _section(lines, "## Constraints"):
        return ["the no-merge/no-tag/no-release constraint must sit in § Constraints"]
    return []


def _preflight_errors(lines: list[str]) -> list[str]:
    if lines.count(PREFLIGHT_LINE) != 1:
        return ["the tag preflight line must occur exactly once, verbatim"]
    i = lines.index(PREFLIGHT_LINE)
    if lines[i - 2:i] != [PREFLIGHT_HEADING, ""]:
        return ["the tag preflight line must open § Release Workflow Preflights"]
    return []


def _verdict_block_fields(lines: list[str]) -> list[str]:
    """Field names of the `## RELEASE VERDICT` block, up to its closing fence or the next heading."""
    start = lines.index("## RELEASE VERDICT")
    fields = []
    for line in lines[start + 1:]:
        if line.startswith("```") or line.startswith("## "):
            break
        if line.startswith("- **") and "**:" in line:
            fields.append(line[4:line.index("**:")])
    return fields


def _field_list_errors(rm_lines: list[str], pr_lines: list[str]) -> list[str]:
    """R1's closed list and the frozen fields partition the published verdict block's fields."""
    block = _verdict_block_fields(pr_lines)
    errors = [f"R1 lists a field the verdict block lacks: {f}" for f in E1_FIELDS if f not in block]
    unlisted = sorted(f for f in block if f not in E1_FIELDS)
    if unlisted != sorted(FROZEN_FIELDS):
        errors.append(f"fields outside R1's list must be the frozen ones, got {unlisted}")
    if not any(E1_MAY_CHANGE in ln for ln in rm_lines):
        errors.append("R1's closed field list is missing from release-manager.md")
    return errors


def _verdict_block_headings(lines: list[str]) -> list[str]:
    """`###` names of the agent's `## RELEASE VERDICT` block, up to its closing fence."""
    names = []
    for line in lines[lines.index(R4_BLOCK_START) + 1:]:
        if line.startswith("```"):
            break
        if line.startswith("### "):
            names.append(line[4:].split(":")[0].split(" (")[0])
    return names


def _text_section_errors(lines: list[str]) -> list[str]:
    """R1's closed list of verdict text names every text section of the agent's block, and no other."""
    sections = [n for n in _verdict_block_headings(lines) if n not in E1_FIELDS and n not in FROZEN_FIELDS]
    if sections != list(E1_TEXT_SECTIONS):
        return [f"the closed list names {list(E1_TEXT_SECTIONS)}, the verdict block has {sections}"]
    return []


class _PinMixin:
    def assert_pins(self, files: list[tuple[str, Path]], *checkers) -> None:
        for where, path in files:
            with self.subTest(file=where):
                lines = _lines(path)
                errors = [e for check in checkers for e in check(lines)]
                self.assertEqual(errors, [], where)


class ReleaseManagerPins(_PinMixin, unittest.TestCase):
    def test_e1_policy_item_5(self):
        self.assert_pins(_files(RM_PATH, RM_MIRRORS), _e1_errors)

    def test_e2_gate_inputs_row(self):
        self.assert_pins(_files(RM_PATH, RM_MIRRORS), _e2_errors)

    def test_r4_issued_at_commit_in_verdict_block(self):
        self.assert_pins(_files(RM_PATH, RM_MIRRORS), _r4_errors)

    def test_adr_012_b3_conditions_line(self):
        self.assert_pins(_files(RM_PATH, RM_MIRRORS), _b3_errors)

    def test_r1_closed_list_names_the_verdict_text_sections(self):
        self.assert_pins(_files(RM_PATH, RM_MIRRORS), _text_section_errors)

    def test_sec_t693_08_no_merge_no_tag_constraint(self):
        self.assert_pins(_files(RM_PATH, RM_MIRRORS), _no_merge_errors)

    def test_adr_017_r5_citing_duty_in_item_2(self):
        self.assert_pins(_files(RM_PATH, RM_MIRRORS), _r5_errors)


class OrchestratorPins(_PinMixin, unittest.TestCase):
    def test_e3_release_gate_pointer(self):
        self.assert_pins(_files(OR_PATH, OR_MIRRORS), _e3_errors)

    def test_sec_t693_08_tag_preflight(self):
        self.assert_pins(_files(OR_PATH, OR_MIRRORS), _preflight_errors)

    def test_sec_t720_05_deployment_after_recorded_acceptance(self):
        self.assert_pins(_files(OR_PATH, OR_MIRRORS), _or_deploy_errors)


class SecurityEngineerPins(_PinMixin, unittest.TestCase):
    def test_adr_012_b2_accepted_medium_due_point(self):
        self.assert_pins(_files(SE_PATH, SE_MIRRORS), _b2_errors)


class AuthoringOnlyCommandPins(_PinMixin, unittest.TestCase):
    """TD-T725-01: knowledge that ships to targets does not send a target to `/prepare-release`."""

    def test_validate_tasks_names_a_release(self):
        self.assert_pins(_files(VT_PATH, VT_MIRRORS), _vt_errors)

    def test_validate_workflow_marks_prepare_release(self):
        self.assert_pins(_files(VW_PATH, VW_MIRRORS), _authoring_only_errors)

    def test_testing_strategy_marks_prepare_release(self):
        self.assert_pins(_files(TS_PATH, TS_MIRRORS), _authoring_only_errors)

    def test_release_workflow_names_the_authoring_command(self):
        self.assert_pins(_files(RW_PATH, RW_MIRRORS), _rw_authoring_errors)


class PrepareReleasePins(_PinMixin, unittest.TestCase):
    def test_r10_fields_in_command_verdict_block(self):
        self.assert_pins(_files(PR_PATH, PR_MIRRORS), _r10_errors)

    def test_r10_fields_in_release_template(self):
        self.assert_pins([("docs/releases/_template.md", TPL_PATH)], _r10_errors, _template_tail_errors)

    def test_r1_closed_field_list_matches_verdict_block(self):
        self.assertEqual(_field_list_errors(_lines(RM_PATH), _lines(PR_PATH)), [])
        self.assertEqual(_verdict_block_fields(_lines(TPL_PATH)), _verdict_block_fields(_lines(PR_PATH)),
                         "the template's verdict fields must match the command's")


class ValidationGatesPins(_PinMixin, unittest.TestCase):
    def test_adr_012_b1_acceptance_record(self):
        self.assert_pins(_files(VG_PATH, VG_MIRRORS), _b1_errors)

    def test_adr_016_w3_release_gate_input(self):
        self.assert_pins(_files(VG_PATH, VG_MIRRORS), _w3_errors)

    def test_adr_017_r4_release_gate_input(self):
        self.assert_pins(_files(VG_PATH, VG_MIRRORS), _r4_input_errors)


class ReleaseWorkflowPins(_PinMixin, unittest.TestCase):
    def test_sec_t735_04_hotfix_eligibility(self):
        self.assert_pins(_files(RW_PATH, RW_MIRRORS), _rw_errors)


class PinsMatchRulings(unittest.TestCase):
    def test_pinned_lines_are_the_ruled_text(self):
        ruled = RULINGS_PATH.read_text(encoding="utf-8").splitlines()
        for name, line in (("R1", RULED_R1), ("R2", E2_LINE), ("R3", RULED_R3), ("R4", R4_LINE),
                           ("R10a", R10_LINES[0]), ("R10b", R10_LINES[1])):
            with self.subTest(ruling=name):
                self.assertIn(line, ruled, f"{name}: pin differs from rulings-batch-d-v1.md")

    def test_plan_133_edits_are_the_planned_text(self):
        plan = _lines(PLAN_133_PATH)
        changes = "\n".join(_section(plan, "## Changes after the first security review"))
        item_2 = E1_MAY_CHANGE[E1_MAY_CHANGE.index("which is its opening paragraph"):].replace(
            E1_TEXT_SECTIONS[-1] + E1_PREVIEW_NOTE + ", ", "")
        self.assertIn(item_2, "\n".join(plan), "SEC-T720-04: the closed list, without Changelog Preview")
        for clause in (E1_INDEPENDENT, E3_INDEPENDENT, E1_OTHER_CHECKER[2:], E1_TEXT_SECTIONS[-1] + E1_PREVIEW_NOTE):
            with self.subTest(clause=clause[:40]):
                self.assertIn(clause, changes)

    def test_plan_133_records_the_sec_t736_01_texts(self):
        """SEC-T720-05, the hotfix line (plan-133 "Line 233") and TD-T725-01, as plan-133 § Task Decomposition gives them."""
        plan = PLAN_133_PATH.read_text(encoding="utf-8")
        for name, text in (("SEC-T720-05", '"' + OR_DEPLOY_ACCEPTANCE + '"'), ("line 233", '"' + RW_HOTFIX_LINE + '"'),
                           ("TD-T725-01 validate-tasks", '"Before a release"'),
                           ("TD-T725-01 marker", "`prepare-release` (authoring repository only)")):
            with self.subTest(text=name):
                self.assertIn(text, plan)

    def test_b1_and_b3_are_the_text_of_adr_012(self):
        adr = ADR_012_PATH.read_text(encoding="utf-8")
        for name, text in (("B1", B1_TEXT_ADR_012), ("B2", '"' + B2_TEXT + '"'), ("B3", B3_LINE_ADR_012)):
            with self.subTest(row=name):
                self.assertIn(text, adr, f"{name}: pin differs from ADR-012")

    def test_c1_and_c2_are_the_text_of_adr_015(self):
        adr = ADR_015_PATH.read_text(encoding="utf-8")
        self.assertNotEqual(B3_LINE_ADR_012, B3_LINE, "B3_LINE must carry both C2 insertions")
        for name, text in (("C1", C1_TEXT_ADR_015), ("C2 mitigation", C2_MITIGATION_ADR_015),
                           ("C2 deadline", C2_DEADLINE)):
            with self.subTest(row=name):
                self.assertEqual(adr.count('"' + text + '"'), 1, f"{name}: pin differs from ADR-015 § Files and lines")

    def test_live_c1_is_adr_015_but_for_the_rows_of_adr_016(self):
        """C1's second sentence up to "tracked-debt register" and its third sentence are still ADR-015's."""
        self.assertTrue(C1_TEXT_ADR_015.endswith(" " + C1_SENTENCE_2_ADR_015 + " " + C1_RULE_2))
        self.assertTrue(C1_TEXT.endswith(" " + C1_SENTENCE_2 + " " + C1_RULE_2))
        self.assertEqual(C1_SENTENCE_2.replace(" " + W1_PAREN, ""), C1_SENTENCE_2_ADR_015)
        self.assertTrue(C1_SENTENCE_2.endswith(" " + W1_TEXT), "W1 replaces the end of C1's second sentence")
        restored = C1_TEXT.replace(D1_TEXT + " " + D2_TEXT + " " + R2_REFERENCE, C1_SENTENCE_1_ADR_015).replace(
            " " + W1_PAREN, "")
        self.assertEqual(restored, C1_TEXT_ADR_015,
                         "the live C1 differs from ADR-015 outside rows D1, D2, W1 and ADR-017 R2")

    def test_d1_d2_and_w1_to_w3_are_the_text_of_adr_016(self):
        adr = ADR_016_PATH.read_text(encoding="utf-8")
        for name, text in (("D1", D1_TEXT), ("D2", D2_TEXT_ADR_016), ("W1", W1_TEXT), ("W2", W2_TEXT),
                           ("W3", W3_TEXT)):
            with self.subTest(row=name):
                self.assertEqual(adr.count('"' + text + '"'), 1, f"{name}: pin differs from ADR-016 § Files and lines")
        for name, text in (("D1", C1_SENTENCE_1_ADR_015), ("W2", W2_TEXT_ADR_011)):
            with self.subTest(replaced=name):
                self.assertIn('"' + text + '"', adr, f"{name}: ADR-016 must quote the text it replaces")

    def test_r1_to_r5_are_the_text_of_adr_017(self):
        adr = ADR_017_PATH.read_text(encoding="utf-8")
        for name, text in (("R1", B1_RECORD + " " + R1_COMPARE), ("R2", D2_TEXT + " " + R2_REFERENCE),
                           ("R3 insertion 1", R3_SOURCE), ("R3 insertion 2", R3_DATES), ("R4", R4_INPUT_LINE),
                           ("R5", R5_DUTY)):
            with self.subTest(row=name):
                self.assertEqual(adr.count('"' + text + '"'), 1, f"{name}: pin differs from ADR-017 § Files and lines")
        for name, text in (("R1 current", B1_RECORD_ADR_012), ("R2 current", D2_TEXT_ADR_016),
                           ("R3 slot for reference", R3_SLOT), ("R5 anchor", RM_RECORDS)):
            with self.subTest(quoted=name):
                self.assertIn(text, adr, f"{name}: ADR-017 must quote it")

    def test_w2_and_the_user_only_sentence_are_the_text_of_adr_011(self):
        adr = ADR_011_PATH.read_text(encoding="utf-8")
        self.assertEqual(W2_TEXT.replace("An acceptance covers", "It covers"), W2_TEXT_ADR_011)
        for name, text in (("W2 sentence", W2_SENTENCE.replace(W2_TEXT, W2_TEXT_ADR_011)), ("user only", USER_ONLY)):
            with self.subTest(row=name):
                self.assertIn(text, adr, f"{name}: pin differs from ADR-011")


def _manifest_skill_paths(skill: str) -> set[str]:
    """`<outputDir>/<fileMap.skills.dir>/<skill>/SKILL.md` for each platform manifest that maps skills."""
    paths = set()
    for manifest in sorted(PLATFORMS.glob("*.json")):
        if manifest.name.startswith("_"):
            continue
        data = json.loads(manifest.read_text(encoding="utf-8"))
        file_map = data.get("fileMap", {}).get("skills")
        if file_map and "sharedWith" not in file_map:  # Codex reads the skills of another platform
            paths.add(f"{data['outputDir']}/{file_map['dir']}/{skill}/SKILL.md")
    return paths


def _manifest_paths(kind: str, base_name: str) -> set[str]:
    """`<outputDir>/<fileMap[kind].dir>/<base_name><ext>` for each platform manifest that maps `kind`; a command
    that is generated as a skill is `<dir>/<skillPrefix><base_name>/SKILL.md`."""
    paths = set()
    for manifest in sorted(PLATFORMS.glob("*.json")):
        if manifest.name.startswith("_"):
            continue
        data = json.loads(manifest.read_text(encoding="utf-8"))
        file_map = data.get("fileMap", {}).get(kind)
        if file_map and "skillPrefix" in file_map:
            paths.add(f"{data['outputDir']}/{file_map['dir']}/{file_map['skillPrefix']}{base_name}/SKILL.md")
        elif file_map:
            paths.add(f"{data['outputDir']}/{file_map['dir']}/{base_name}{file_map['ext']}")
    return paths


class ProjectionList(unittest.TestCase):
    """SEC-T693-08 / T721 item c: the mirror lists are what `sync.mjs` generates (`fileMap`)."""

    def test_agent_mirrors_match_manifests(self):
        self.assertEqual(set(RM_MIRRORS), _manifest_paths("agents", "release-manager"))
        self.assertEqual(set(OR_MIRRORS), _manifest_paths("agents", "orchestrator"))
        self.assertEqual(set(SE_MIRRORS), _manifest_paths("agents", "security-engineer"))

    def test_command_mirrors_match_manifests(self):
        self.assertEqual(set(PR_MIRRORS), _manifest_paths("commands", "prepare-release"))
        self.assertEqual(set(VT_MIRRORS), _manifest_paths("commands", "validate-tasks"))
        self.assertEqual(set(VW_MIRRORS), _manifest_paths("commands", "validate-workflow"))

    def test_skill_mirrors_match_manifests(self):
        self.assertEqual(set(VG_MIRRORS), _manifest_skill_paths("validation-gates"))
        self.assertEqual(set(RW_MIRRORS), _manifest_skill_paths("release-workflow"))
        self.assertEqual(set(TS_MIRRORS), _manifest_skill_paths("testing-strategy"))

    def test_every_mirror_exists(self):
        for rel in (RM_MIRRORS + OR_MIRRORS + PR_MIRRORS + VG_MIRRORS + RW_MIRRORS + SE_MIRRORS + VT_MIRRORS
                    + VW_MIRRORS + TS_MIRRORS):
            with self.subTest(file=rel):
                self.assertTrue((implementation_root() / rel).is_file())


# label -> (source, text now in it, text the mutation puts there, checker, expected error fragment)
MUTATIONS = {
    "E1 restored": (RM_PATH, E1_LINE, OLD_E1_LINE, _e1_errors, "added line must occur exactly once"),
    "E1 FAIL effect dropped": (RM_PATH, E1_FAIL + " ", "", _e1_errors, "E1 clause missing: FAIL effect"),
    "E1 cap loosened": (RM_PATH, "at most CONDITIONAL_PASS", "at most PASS", _e1_errors,
                        "E1 clause missing: CONDITIONAL_PASS cap"),
    "E1 checker renamed": (RM_PATH, "the orchestrator's recorded verification, ", "", _e1_errors,
                           "E1 clause missing: checker name"),
    "E1 scope narrowed": (RM_PATH, "the release files you prepare", "the release document you prepare",
                          _e1_errors, "E1 clause missing: scope (the release files)"),
    "E1 field list widened": (RM_PATH, "the values of Status,", "the values of Version, Status,", _e1_errors,
                              "E1 clause missing: closed field list"),
    "E1 batch D text restored": (RM_PATH, E1_LINE, RULED_R1, _e1_errors, "E1 clause missing: independent checker"),
    "E1 independence dropped": (RM_PATH, E1_INDEPENDENT + " ", "", _e1_errors,
                                "E1 clause missing: independent checker"),
    "E1 row-missing dropped": (RM_PATH, "; " + E1_ROW_MISSING, ".", _e1_errors,
                               "E1 clause missing: row counts as missing"),
    "E1 other checker dropped": (RM_PATH, E1_OTHER_CHECKER, "", _e1_errors, "E1 clause missing: stale rule"),
    "E1 preview note dropped": (RM_PATH, E1_PREVIEW_NOTE, "", _e1_errors, "E1 clause missing: changelog preview note"),
    "E1 closed text dropped": (RM_PATH, " " + E1_CLOSED_TEXT, "", _e1_errors, "E1 clause missing: no other text"),
    "E1 text list widened": (RM_PATH, "Blockers, Changelog Preview", "Blockers, Notes, Changelog Preview",
                             _e1_errors, "E1 clause missing: closed field list"),
    "verdict block gains a section": (RM_PATH, "### Changelog Preview\n", "### Changelog Preview\n\n### Notes\n",
                                      _text_section_errors, "the verdict block has"),
    "verdict block loses a section": (RM_PATH, "### Changelog Preview\n", "", _text_section_errors,
                                      "the verdict block has"),
    "E2 restored": (RM_PATH, E2_LINE, OLD_E2_LINE, _e2_errors, "added line must occur exactly once"),
    "E3 restored": (OR_PATH, E3_LINE, OLD_E3_LINE, _e3_errors, "E3 clause missing: checker name"),
    "E3 batch D text restored": (OR_PATH, E3_LINE, RULED_R3, _e3_errors, "E3 clause missing: independent checker"),
    "E3 independence dropped": (OR_PATH, E3_INDEPENDENT, "", _e3_errors, "E3 clause missing: independent checker"),
    "B1 release version dropped": (VG_PATH, B1_RELEASE + ", and ", "and ", _b1_errors,
                                   "B1 clause missing: release version"),
    "B1 'as shown' dropped": (VG_PATH, B1_PLAN_SHOWN, "its remediation plan (owner, fix, deadline)", _b1_errors,
                              "B1 clause missing: plan as shown to the user"),
    "B1 new acceptance dropped": (VG_PATH, B1_NEW_ACCEPTANCE + ", and ", "", _b1_errors,
                                  "B1 clause missing: new acceptance"),
    "B1 lapsed deadline dropped": (VG_PATH, ", and " + B1_LAPSED, "", _b1_errors,
                                   "B1 clause missing: lapsed deadline"),
    "B1 owner clause dropped": (VG_PATH, " " + B1_OWNER, "", _b1_errors, "B1 clause missing: owner change"),
    "B1 opening restored": (VG_PATH, B1_OPENING, "**Security findings never qualify for CONDITIONAL_PASS.**",
                            _b1_errors, "B1 paragraph must open"),
    "C1 removed": (VG_PATH, " " + C1_TEXT, "", _b1_errors, "C1 clause missing: whole text"),
    "C1 rule 1 dropped": (VG_PATH, " " + C1_RULE_1, "", _b1_errors, "C1 clause missing: fix none possible, only when"),
    "C1 rule 2 dropped": (VG_PATH, " " + C1_RULE_2, "", _b1_errors, "C1 clause missing: new acceptance cures"),
    "C1 'only when' loosened": (VG_PATH, C1_NO_FIX, C1_NO_FIX.replace(" only when", " when"), _b1_errors,
                                "C1 clause missing: fix none possible, only when"),
    "C1 outside closer dropped": (VG_PATH, C1_CLOSER + " " + C1_CLOSER_USER + ", ", "", _b1_errors,
                                  "C1 clause missing: outside closer"),
    "C1 user as closer dropped": (VG_PATH, " " + C1_CLOSER_USER, "", _b1_errors,
                                  "C1 clause missing: closer may be the user"),
    "C1 plain statement dropped": (VG_PATH, ", " + C1_PLAIN, "", _b1_errors, "C1 clause missing: plain statement"),
    "C1 review date dropped": (VG_PATH, ", and " + C1_REVIEW_DATE, "", _b1_errors, "C1 clause missing: review date"),
    "C1 confirmation dropped": (VG_PATH, ", " + C1_CONFIRMED + "; " + C1_CITED, "", _b1_errors,
                                "C1 clause missing: security review confirms"),
    "C1 citation dropped": (VG_PATH, "; " + C1_CITED, "", _b1_errors,
                            "C1 clause missing: question cites the review"),
    "D1 restored to ADR-015": (VG_PATH, D1_TEXT, C1_SENTENCE_1_ADR_015, _b1_errors, "old text came back"),
    "D1 confirmation back outside 'only when'": (VG_PATH, ", and only when the Security Engineer's review",
                                                 "; the Security Engineer's review", _b1_errors,
                                                 "ADR-016 clause missing: and only when"),
    "D1 'before the user is asked' dropped": (VG_PATH, ", " + D1_BEFORE_ASKED + ",", "", _b1_errors,
                                              "ADR-016 clause missing: before the user is asked"),
    "D1 citing made part of the condition": (VG_PATH, "; " + C1_CITED, ", and " + C1_CITED, _b1_errors,
                                             "ADR-016 clause missing: citing duty after the semicolon"),
    "D1 citation points nowhere": (VG_PATH, C1_CITED, C1_CITED_ADR_015, _b1_errors, "old text came back"),
    "D1 consequence dropped": (VG_PATH, " " + D1_CONSEQUENCE, "", _b1_errors,
                               "ADR-016 clause missing: consequence sentence"),
    "D1 four to three": (VG_PATH, "these four", "these three", _b1_errors,
                         "ADR-016 clause missing: any one of these four"),
    "D1 invalid plan weakened": (VG_PATH, D1_NOT_VALID, "is an incomplete plan", _b1_errors,
                                 "ADR-016 clause missing: not a valid plan"),
    "D1 acceptance still holds": (VG_PATH, ", and " + D1_VOID, "", _b1_errors,
                                  "ADR-016 clause missing: the acceptance does not hold"),
    "D2 removed": (VG_PATH, " " + D2_TEXT, "", _b1_errors, "ADR-016 clause missing: D2 whole text"),
    "D2 later release dropped": (VG_PATH, D2_LATER + ", an", "An", _b1_errors,
                                 "ADR-016 clause missing: D2 later release"),
    "D2 undated statement": (VG_PATH, D2_DATED, "the Security Engineer's statement", _b1_errors,
                             "ADR-016 clause missing: D2 dated statement"),
    "D2 'for that release' dropped": (VG_PATH, D2_FOR_RELEASE, " that it still holds.", _b1_errors,
                                      "ADR-016 clause missing: D2 for that release"),
    "D2 moved before the consequence": (VG_PATH, D1_CONSEQUENCE + " " + D2_TEXT, D2_TEXT + " " + D1_CONSEQUENCE,
                                        _b1_errors, "ADR-016 clause missing: D2 directly after D1"),
    "W1 parenthesis dropped": (VG_PATH, " " + W1_PAREN, "", _b1_errors, "ADR-016 clause missing: W1 parenthesis"),
    "W1 changed fix dropped": (VG_PATH, "; a fix that now exists is a changed fix)", ")", _b1_errors,
                               "ADR-016 clause missing: W1 parenthesis"),
    "W2 back to 'It covers'": (VG_PATH, W2_TEXT, W2_TEXT_ADR_011, _b1_errors,
                               "ADR-016 clause missing: W2 an acceptance covers"),
    "W2 sentence cut short": (VG_PATH, ": at the next release that ships the finding, the finding blocks again until "
                              "it is fixed or the user accepts it again for that release", "", _b1_errors,
                              "ADR-016 clause missing: W2 sentence directly after C1"),
    "user-only sentence dropped": (VG_PATH, " " + USER_ONLY, "", _b1_errors,
                                   "ADR-016 clause missing: user-only acceptance"),
    "user-only sentence widened": (VG_PATH, "no agent grants, extends or infers", "no agent extends or infers",
                                   _b1_errors, "ADR-016 clause missing: user-only acceptance"),
    "W3 deadline dropped": (VG_PATH, " " + W3_DEADLINE, "", _w3_errors, "W3 clause missing: and its plan's deadline"),
    "W3 line reworded": (VG_PATH, W3_DEADLINE, "and the plan's deadline", _w3_errors, "exactly once, verbatim"),
    "C1 deadline identity dropped": (VG_PATH, C1_IS_DEADLINE, "The review date is separate from the plan's deadline",
                                     _b1_errors, "C1 clause missing: review date is the deadline"),
    "C1 limit added": (VG_PATH, C1_NO_LIMIT, "no later than the next planned release", _b1_errors,
                       "C1 clause missing: no other limit"),
    "C1 outcome record dropped": (VG_PATH, ", and " + C1_OUTCOME, "", _b1_errors,
                                  "C1 clause missing: owner records the outcome"),
    "C1 passed deadline narrowed": (VG_PATH, ", " + C1_WHEREVER, " after an earlier release", _b1_errors,
                                    "C1 clause missing: after a release or before this one"),
    "C1 cure weakened": (VG_PATH, " with a new plan and a deadline still ahead", "", _b1_errors,
                         "C1 clause missing: new acceptance cures"),
    "C1 undated acceptance": (VG_PATH, "the user's new, dated acceptance", "the user's new acceptance", _b1_errors,
                              "C1 clause missing: new acceptance cures"),
    "C1 statement dropped": (VG_PATH, ", and " + C1_STATEMENT, "", _b1_errors,
                             "C1 clause missing: conditions line statement"),
    "C1 statement loses the date": (VG_PATH, " and names its date and the release the old acceptance was given for",
                                    "", _b1_errors, "C1 clause missing: conditions line statement"),
    "C1 moved out of place": (VG_PATH, B1_OWNER + " " + C1_TEXT, C1_TEXT + " " + B1_OWNER, _b1_errors,
                              "C1 clause missing: directly after the owner sentence"),
    "C2 mitigation insertion dropped": (RM_PATH, C2_MITIGATION, "", _b3_errors, "C2 clause missing: mitigation slot"),
    "C2 deadline insertion dropped": (RM_PATH, C2_DEADLINE, "", _b3_errors, "C2 clause missing: deadline slot"),
    "C2 outside closer dropped": (RM_PATH, ", " + C2_CLOSER, "", _b3_errors, "C2 clause missing: outside closer"),
    "C2 plain statement dropped": (RM_PATH, ", " + C2_PLAIN + " " + C2_CONFIRMED, "", _b3_errors,
                                   "C2 clause missing: plain statement"),
    "C2 confirmation dropped": (RM_PATH, " " + C2_CONFIRMED, "", _b3_errors,
                                "C2 clause missing: security review confirms"),
    "C2 review date dropped": (RM_PATH, ", " + C2_REVIEW_DATE, "", _b3_errors,
                               "C2 clause missing: review date is the deadline"),
    "C2 statement dropped": (RM_PATH, ", " + C2_STATEMENT, "", _b3_errors,
                             "C2 clause missing: statement that it passed"),
    "C2 old date dropped": (RM_PATH, C2_OLD_DATE, ",", _b3_errors, "C2 clause missing: old deadline's date"),
    "C2 old release dropped": (RM_PATH, " " + C2_OLD_RELEASE, "", _b3_errors,
                               "C2 clause missing: release of the old acceptance"),
    "C2 insertions swapped": (RM_PATH, C2_MITIGATION + "], deadline=[", C2_DEADLINE + "], deadline=[", _b3_errors,
                              "C2 clause missing: mitigation slot"),
    "B3 grade dropped": (RM_PATH, B3_GRADE + ", ", "", _b3_errors, "B3 clause missing: grade"),
    "B3 release dropped": (RM_PATH, B3_RELEASE + ", ", "", _b3_errors, "B3 clause missing: release"),
    "B3 owner and fix dropped": (RM_PATH, ", with its owner and fix", "", _b3_errors,
                                 "B3 clause missing: the plan's owner and fix"),
    "B3 current owner dropped": (RM_PATH, B3_CURRENT_OWNER, "", _b3_errors, "B3 clause missing: current owner"),
    "B3 lapsed deadline dropped": (RM_PATH, B3_LAPSED, "", _b3_errors, "B3 clause missing: lapsed deadline"),
    "RW released version dropped": (RW_PATH, "is present in the released version and eligible:", "is eligible:",
                                    _rw_errors, "present in the released version"),
    "RW confirmation dropped": (RW_PATH, ", which `@security-engineer` confirms", "", _rw_errors,
                                "security engineer confirms"),
    "RW design impact dropped": (RW_PATH, "; a fix with design impact does not take this fast track", "", _rw_errors,
                                 "design impact"),
    "RW security gate narrowed": (RW_PATH, ", and always for an issue eligible as a breach or a weakened control", "",
                                  _rw_errors, "security gate"),
    "template pointer removed": (TPL_PATH, TPL_POINTER + "\n\n", "", _template_tail_errors, "must end with"),
    "template pointer weakened": (TPL_PATH, " A `SECURITY:MEDIUM` the user accepted for this release fills every slot "
                                  "of that format.", "", _template_tail_errors, "must end with"),
    "template text added": (TPL_PATH, TPL_POINTER + "\n", TPL_POINTER + "\n\nMore.\n", _template_tail_errors,
                            "must end with"),
    "B3 date dropped": (RM_PATH, " and the date]", "]", _b3_errors, "B3 clause missing: the user's words and date"),
    "B3 deadline move dropped": (RM_PATH, ", " + B3_DEADLINE, "", _b3_errors, "B3 clause missing: deadline move"),
    "R4 removed": (RM_PATH, R4_LINE + "\n\n", "", _r4_errors, "added line must occur exactly once"),
    "R10 removed (command)": (PR_PATH, R10_LINES[0] + "\n", "", _r10_errors, "added line must occur"),
    "R10 removed (template)": (TPL_PATH, R10_LINES[1] + "\n", "", _r10_errors, "added line must occur"),
    "no-merge weakened": (RM_PATH, "create or push a tag, or ", "", _no_merge_errors, "exactly once"),
    "preflight weakened": (OR_PATH, ", with the user's approval):", "):", _preflight_errors, "exactly once"),
    # ADR-017 (T958), groups 1 to 11 of § Test pins.
    "R1 citation dropped": (VG_PATH, R1_SOURCE + ".", ".", _b1_errors, "ADR-017 clause missing: verdict cites the section"),
    "R1 commit dropped": (VG_PATH, R1_CITES + R1_COMMIT, R1_CITES, _b1_errors,
                          "ADR-017 clause missing: commit that recorded it"),
    "R1 comparison dropped": (VG_PATH, " " + R1_COMPARE, "", _b1_errors,
                              "ADR-017 clause missing: top-level session compares"),
    "R1 release manager compares": (VG_PATH, "the top-level session's recorded verification compares",
                                    "the release manager compares", _b1_errors,
                                    "ADR-017 clause missing: top-level session compares"),
    "R1 fail closed dropped": (VG_PATH, "; " + R1_VOID, ".", _b1_errors,
                               "ADR-017 clause missing: acceptance does not hold (R1)"),
    "R1 mismatch only noted": (VG_PATH, R1_VOID, R1_MISMATCH + ", this is noted.", _b1_errors,
                               "ADR-017 clause missing: acceptance does not hold (R1)"),
    "R2 restored to ADR-016": (VG_PATH, D2_FOR_RELEASE, D2_FOR_RELEASE_ADR_016, _b1_errors, "old text came back"),
    "R2 'before the user is asked' dropped": (VG_PATH, R2_BEFORE_ASKED, "made for that release", _b1_errors,
                                              "ADR-017 clause missing: made for that release before the user is asked"),
    "R2 reference point dropped": (VG_PATH, " " + R2_REFERENCE, "", _b1_errors,
                                   "ADR-017 clause missing: reference point"),
    "R3 insertion 1 dropped": (RM_PATH, R3_SOURCE, "", _b3_errors, "B3 clause missing: R3 cited section"),
    "R3 insertion 2 dropped": (RM_PATH, R3_DATES, "", _b3_errors, "B3 clause missing: R3 dates"),
    "R3 review's date dropped": (RM_PATH, R3_REVIEW_DATE, "that review's artifact", _b3_errors,
                                 "B3 clause missing: R3 review's artifact and date"),
    "R3 dated statement dropped": (RM_PATH, " and, " + R3_STATEMENT, "", _b3_errors,
                                   "B3 clause missing: R3 dated statement"),
    "R4 bullet dropped": (VG_PATH, "\n" + R4_INPUT_LINE, "", _r4_input_errors, "R4 clause missing"),
    "R4 review date dropped": (VG_PATH, R4_INPUT_DATE, "the Security Engineer's confirming review", _r4_input_errors,
                               "R4 clause missing: confirming review with its date"),
    "R5 sentence dropped": (RM_PATH, " " + R5_DUTY, "", _r5_errors, "R5 clause missing: no self-compare"),
    "R5 no self-compare dropped": (RM_PATH, "; " + R5_NO_SELF_COMPARE + ", because", ", because", _r5_errors,
                                   "R5 clause missing: no self-compare"),
    # SEC-T806-03 (T958).
    "never-covers loses 'or high'": (VG_PATH, "graded critical or high, a breach", "graded critical, a breach",
                                     _b1_errors, "SEC-T806-03 clause missing: acceptance never covers"),
    # SEC-T736-01 (rest), T958.
    "B2 restored to ADR-011": (SE_PATH, B2_TEXT, B2_OLD, _b2_errors, "B2 clause missing: or sooner"),
    "B2 lapsed deadline dropped": (SE_PATH, " or passes before the release ships,", "", _b2_errors,
                                   "B2 clause missing: or sooner"),
    "SEC-T720-05 restored": (OR_PATH, OR_DEPLOY_ACCEPTANCE, OR_DEPLOY_OLD, _or_deploy_errors,
                             "SEC-T720-05 line must occur exactly once"),
    "SEC-T720-05 acceptance dropped": (OR_PATH, " with the explicit risk acceptance", "", _or_deploy_errors,
                                       "SEC-T720-05 line must occur exactly once"),
    "RW hotfix line restored": (RW_PATH, RW_HOTFIX_LINE, RW_HOTFIX_OLD, _rw_errors, "hotfix scope line"),
    "RW hotfix 'whatever its grade' dropped": (RW_PATH, "weakened, whatever its grade. Other medium",
                                               "weakened. Other medium", _rw_errors, "hotfix scope line"),
    "TD-T725-01 validate-tasks restored": (VT_PATH, VT_LINE, VT_OLD, _vt_errors, "'Before a release' must occur once"),
    "TD-T725-01 validate-workflow unmarked": (VW_PATH, AUTHORING_ONLY, "`prepare-release`", _authoring_only_errors,
                                              "authoring-only marker"),
    "TD-T725-01 testing-strategy unmarked": (TS_PATH, AUTHORING_ONLY, "`prepare-release`", _authoring_only_errors,
                                             "authoring-only marker"),
    "TD-T725-01 release-workflow unmarked": (RW_PATH, "the authoring repository's `/prepare-release` step 7",
                                             "`/prepare-release` step 7", _rw_authoring_errors, "TD-T725-01"),
}


class MutationProof(unittest.TestCase):
    """T721 item d: the pins fail on a temporary copy that restores the old text or breaks a clause."""

    def test_pins_fail_on_mutated_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            for n, (label, (source, now, mutated, check, expected)) in enumerate(MUTATIONS.items()):
                with self.subTest(mutation=label):
                    text = source.read_text(encoding="utf-8")
                    self.assertIn(now, text, f"{label}: the current text to mutate is missing")
                    copy = Path(tmp) / f"mutation-{n}.md"
                    copy.write_text(text.replace(now, mutated, 1), encoding="utf-8")
                    errors = check(_lines(copy))
                    self.assertTrue(any(expected in e for e in errors), f"{label}: pins passed: {errors}")
                    self.assertEqual(check(_lines(source)), [], f"{label}: the unmutated source must pass")

    def test_field_list_check_fails_on_widened_block(self):
        pr = _lines(PR_PATH)
        i = pr.index(R10_LINES[1])
        widened = pr[:i + 1] + ["- **Signed off by**: <name>"] + pr[i + 1:]
        errors = _field_list_errors(_lines(RM_PATH), widened)
        self.assertTrue(any("frozen ones" in e for e in errors), errors)


class ReferencedSectionsResolve(unittest.TestCase):
    def test_validation_gates_guidelines_self_review_rule(self):
        guidelines = _section(_lines(VG_PATH), "## Guidelines")
        self.assertIn("- Gate executors should not review their own work. Cross-agent review is mandatory.",
                      guidelines)

    def test_orchestrator_core_workflow_phase_5_step_2(self):
        core = _section(_lines(OR_PATH), "## Core Workflow")
        phase5 = _section(core, next(ln for ln in core if ln.startswith("### Phase 5:")))
        self.assertIn(CORE_P5_STEP2, phase5, "E3's (Core Workflow, Phase 5, step 2) must name the preparation step")

    def test_release_manager_policy_heading_exists(self):
        self.assertEqual(_lines(RM_PATH).count("### Release Gate Policy"), 1)


if __name__ == "__main__":
    unittest.main()
