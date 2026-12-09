# plan-229 — Settle SEC-T735-06/-07; ADR-017 for the acceptance record's provenance

**Created:** 2026-12-09
**Based on:**
- `docs/artifacts/tracked-debt-register-v44.md` (§ 5 batch R and its precondition; § 7);
- `docs/artifacts/security-review-t734-t736-batch-h-v1.md` § 4 (SEC-T735-06, -07);
- `docs/artifacts/security-review-t806-adr-016-apply-v1.md` (SEC-T806-01, -02);
- ADR-011, ADR-012, ADR-015, ADR-016 (accepted; immutable).

**Scopes:** `T957` (this plan's first step). Later tasks are created after the user's ruling on ADR-017.

## User request (2026-12-09, verbatim)

> Settle SEC-T735-06/-07

## User decision (2026-12-09, AskUserQuestion, verbatim)

Question (as shown): "SEC-T735-07 is already fixed: ADR-016 reworded that exact sentence ("An acceptance covers only the release…", commit 018777cb), so the register will mark it fixed. That leaves SEC-T735-06: when you accept a MEDIUM for a release, the verdict records the remediation plan "as shown to the user", but nothing says where that showing is recorded or requires the top-level session to compare the two. The fix changes text that accepted ADRs (ADR-012 B3, ADR-015 C2) fixed, so it needs a new ADR. Two other batch-R LOWs, SEC-T806-01 and SEC-T806-02, touch the same paragraph and the same `mitigation` slot, and also need an ADR. How should SEC-T735-06 be settled?"

Answer: **"One ADR for all three (Recommended)"** — option description: "Solution-architect drafts ADR-017 covering SEC-T735-06, SEC-T806-01 and SEC-T806-02 (the plan cites where it was shown, the top-level session compares, and the confirming statement's date is recorded). You accept or reject it; then the writer applies it, Security reviews, and the rest of batch R can follow. Unblocks batch R."

## Routes (the orchestrator's record)

- **SEC-T735-07: fixed.** Its fix ("An acceptance covers only the release it was given for") was applied as ADR-016 row W2 (SEC-T802-02), commit `018777cb` (plan-157); `implementation/knowledge/skills/validation-gates/SKILL.md:70` carries it today. Registers v7 to v44 did not record this; register v45 marks it fixed by that commit.
- **SEC-T735-06, SEC-T806-01, SEC-T806-02:** one ADR, ADR-017 (this plan). Batch R's precondition (v12 to v44) is met by this route.
- **Rest of batch R** (SEC-T736-01 rest, SEC-T693-07, SEC-T806-03): unchanged, on trigger; ADR-017's apply step is a change to the release-gate text, so their trigger fires then and the orchestrator may fold them into the apply task.

## Task Decomposition

1. **T957** (solution-architect): draft `docs/decisions/ADR-017-<slug>.md`, status **Proposed**, in the form of ADR-015 and ADR-016 (context, decision, rows with exact before/after text per file and line, consequences, open questions for the user). It covers:
   - SEC-T735-06: the release verdict's `mitigation` (and the § Verdict Rules sentence) cites where the plan was shown to the user (the plan or checkpoint section that records the question verbatim), and the top-level session's recorded verification compares the recorded plan with that source.
   - SEC-T806-01: (a) the Security Engineer's dated statement must exist before the user is asked; (b) reference points for "an earlier review" and "a later release".
   - SEC-T806-02: the `mitigation` slot names the confirming review with its date and, at a later release, the dated statement, and the date the question was put; the Release gate inputs list the confirming review.
   - Which accepted rows it supersedes (ADR-012 B3, ADR-015 C2, ADR-016 D2/D3, others found), and the test pins (`tests/functional/test_release_self_review_text.py`) the apply step must change.
2. **The user** accepts or rejects ADR-017 (the orchestrator asks; never self-ticks).
3. After acceptance (new tasks): technical-writer applies in `implementation/knowledge/` and pins; the orchestrator regenerates mirrors and registry; Security Engineer reviews; root refresh needs the user's approval at that moment.

## Constraints

- T957 writes only the ADR file. No edits to accepted ADRs, sources, tests or ledger.
- No `docker`. Never open `tests/golden/held-out/`; never read secrets or the user's settings files.

## Approval

- [ ] Approved by the user

## Addendum (2026-12-09): ADR-017 accepted; apply and review

**User decision (AskUserQuestion, verbatim answer):** "Accept with all recommendations (Recommended)". The question and option description are quoted verbatim in ADR-017's header (commit `efab6085`). The orchestrator checked that the four quoted "current text" passages of R1 to R3 and R5 occur verbatim in the source, and that no other file under `implementation/knowledge/`, `docs/wiki/` or `tests/functional/` carries the changed sentences.

**T957 done** (solution-architect): `docs/decisions/ADR-017-medium-acceptance-record-provenance.md`, drafted `1875462e`, acceptance recorded `efab6085`. About 134k tokens against 80k.

**New tasks (same MR):**

2. **T958** (backend-developer, from `efab6085`): apply ADR-017 rows R1 to R5 in `implementation/knowledge/` (`skills/validation-gates/SKILL.md`, `agents/release-manager.md`); add the "Superseded in part by ADR-017" header notes to ADR-012, ADR-015 and ADR-016 in the form ADR-016 used for ADR-015; change `tests/functional/test_release_self_review_text.py` as ADR-017 § Test pins lists (split pins, new checkers, the listed mutation groups). Batch R's triggers fire with this edit, so also: SEC-T806-03 (pin the "An acceptance never covers …" sentence with one mutation) and the rest of SEC-T736-01 (pins and mutations for B2 `security-engineer.md:86`, SEC-T720-05 `orchestrator.md:262`, `release-workflow:233`, TD-T725-01), each only where the text exists today. Regenerate mirrors (`node implementation/scripts/sync.mjs --root implementation`) and registry (`python3 implementation/scripts/generate-registry.py`); declare root drift in `tests/functional/test_root_install_parity.py` as earlier apply tasks did. SEC-T693-07 stays on trigger.
3. **T959** (security-engineer): review T958 against ADR-017 (rows, superseded notes, pins, mutations, mirrors); PASS / CONDITIONAL_PASS / FAIL with findings.
4. Root refresh after merge needs the user's approval at that moment.

## Outcome (2026-12-09)

- **SEC-T735-07:** fixed earlier by ADR-016 W2 (`018777cb`); register v45 records it.
- **T957** (solution-architect): ADR-017 drafted (`1875462e`) and accepted by the user, "Accept with all recommendations (Recommended)" (`efab6085`).
- **T958** (backend-developer): rows R1 to R5 applied in `validation-gates/SKILL.md` and `release-manager.md` (`3c8af218`), with "Superseded in part by ADR-017" notes on ADR-012, ADR-015 and ADR-016, and the mirrors and registry regenerated. Root drift is declared for 7 paths. Tests are in `7f9708b5`: `test_release_self_review_text` goes from 30 to 40 tests and from 95 to 123 mutations. Two disclosed deviations are both stricter than the ADR: the D1 clauses are pinned with their punctuation, and `ADR_017_OLD` also holds the old B1 sentence. Fixed: SEC-T735-06, SEC-T806-01, SEC-T806-02, SEC-T806-03 and SEC-T736-01 (rest). About 161k tokens against 150k.
- **T959** (security-engineer): PASS. `docs/artifacts/security-review-t959-adr-017-apply-v1.md`. New finding **SEC-T959-01** (LOW, tracked): the R1 comparison does not name the finding's id and grade. Until a text change is decided, the next release plan's recorded verification compares them too. About 169k tokens against 80k (the agent estimated 75k).
- **Orchestrator verification:**
  - the R new texts occur verbatim in the source;
  - each removed pin has a replacement;
  - each ADR changed by one header line only;
  - a mutation dropping the R1 comparison fails 56 tests;
  - the clean-worktree suite and the pipelines at the MR head ran before the merge (MR description).
- **Batch R after this plan:** SEC-T693-07 only, on trigger. Its route precondition is met.
- **Next:** register v45. The root refresh of the 7 drift paths needs the user's approval at that moment.
