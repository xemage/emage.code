# plan-227 — Batch V, fifth round: SEC-T900-02, -04, -06

**Created:** 2026-12-09
**Based on:**
- `docs/artifacts/tracked-debt-register-v43.md` § 5 (batch V: release condition, due before the next release document is gated);
- `docs/artifacts/security-review-t900-batch-v-v1.md` § 3 (the three findings and their remediation);
- `docs/plans/plan-194-batch-v-fourth-round.md` (Outcome).

**Scopes:** `T954`, `T955`.

## User decision (2026-12-09, verbatim)

> V go

It answers the orchestrator's recommendation after register v43: "batch V next … Say "V go" and I'll write the plan."

## Why

Batch V is one of the two release conditions (Q is written during release preparation). Its three LOW ids are all in `scripts/verify-release-docs.py`. Closing them empties batch V before the next tag.

## Approach (T954, devops-engineer)

Files: `scripts/verify-release-docs.py` and `tests/functional/test_verify_release_docs.py` only. Re-check each id against the current code first.

1. **SEC-T900-02** (textual exclusion in `pipe_and_tag_outside_code`): also compute the "outside code and comment" text from the markdown-it inline token's children (drop `code_inline` children and `html_inline` children that are comments), and refuse when **either** the current textual cut **or** the token-based cut shows a `|` and a tag-shaped `<` (item 2). The union never refuses less than today. Tests for the two shapes in T900 § 3: a backslash-escaped backtick pair around `|<b>`, and a `<!--` in one link title with a `-->` later in the paragraph.
2. **SEC-T900-04** (any plain `<` refused in a table paragraph): count only a tag-shaped `<`, that is, `<` followed by an ASCII letter, `/`, `!` or `?` (every CommonMark raw-HTML start). An autolink `<https://…>` still counts; say so in the help text. Tests: `| p95 | < 100 ms |` and `<=` now pass; `<b>`, `</b>`, `<!--`, `<?x`, `<!X` still refused. Update the help text and message.
3. **SEC-T900-06** (`strip_code` and the link regexes miss escapes, mispair backticks, and skip reference links and autolinks): in `check_links`, also take link targets from the markdown-it tokens (`link_open` `href`, `image` `src`, including resolved reference links) and check them the same way. Keep the current regex path and its SEC-T888-03 "cannot check" refusal; the set of targets checked is the union, never fewer than today. If the tokens are unavailable (over a limit, parser absent), keep the regex path's result and do not pass silently: report "cannot check" for that file, or show why the existing refusal already covers it. Decode percent-encoding the parser applies to `href` before the path lookup, or compare on the raw source, so a real file is not reported broken. Tests: an escaped backtick before a link, a double-backtick span holding triple backticks before a live link with a parenthesised target, a reference link `[a][r]` with `[r]: missing.md`, and an autolink to a missing relative file if CommonMark makes one (else document that it cannot).
4. **Sweeps, as in plan-194:** run the gate on every `docs/releases/v*.md` and the `REQUIRED_FILES`, and the table rule over `docs/**/*.md`; report the before and after counts. If a fix would newly fail a published release document or a required file, stop and report it as a blocker. Never edit a published release document or `tests/golden/`.
5. **Timing:** the worst-case shapes at the size caps stay linear; give before and after times.
6. **Mutations** for each fix (on a copy, with `timeout` and `ulimit -v`): reverting each fix must fail a named test.

## T955 (security-engineer, read-only)

Review T954 with a status per id, the verdict, and any new finding. The orchestrator supplies the diff and the run evidence.

After T955: the orchestrator verifies (the gates, a clean-worktree full suite, the diff read for weakened assertions), then one merge request, merged on a green pipeline. `.gitlab-ci.yml` is not touched.

## Constraints

- No `docker`.
- No runner, host, project-setting or CI-variable change. No image-digest change. No pin bump.
- No push, merge, tag or release by any agent.
- Never read secrets or the user's settings files.
- Never open `tests/golden/held-out/`. Never edit `tests/golden/` or a published `docs/releases/v*.md`.
- Downloads go only into the scratchpad.
- Budgets: T954 100k, T955 60k.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-09)

**T954** (devops-engineer): `5caeb3e2` and `db013067`, which change `scripts/verify-release-docs.py` and its tests only.
- **SEC-T900-04:** only a `<` that can start raw HTML or an autolink counts (`TAG_START_RE`).
- **SEC-T900-02:** a second cut follows the parser's own code spans and comments, and the rule refuses when either cut shows a `|` and a tag.
- **SEC-T900-06:** link targets are also taken from the parser tokens: reference links, links behind escaped backticks, and images. A Markdown file the parser cannot read in full is reported as "cannot check".
- **Deviations, accepted by T955:** a link whose text is only code stays unchecked, as before. Checking it would newly fail `docs/releases/v3.0.0.md` and `v3.0.1.md`. The parser path is skipped for a file that already fails as "cannot check".
- **Sweeps (developer):**
  - Releases: 0 refused and 0 broken links, before and after.
  - The table rule over `docs/**`: 6 plain `<` fewer and 1 true find more (`release-documents-ruling-v1.md:667`, not gated).
  - No required file newly fails.
- **Mutations (developer):** 11, each failing a named test.

**T955** (security-engineer): `docs/artifacts/security-review-t955-batch-v-fifth-round-v1.md`, **PASS**. Four new LOW findings, SEC-T955-01 to -04, were fixed in this merge request by the follow-up `db013067`, as the review's remediations ask (see its addendum). The orchestrator's checks:
- read the diff;
- ran 260 release-docs tests (OK) and the v12.0.0 gate (exit 0);
- ran the SEC-T955-01 mutation (it fails as it should);
- moved the sha256 pin of `scripts/verify-release-docs.py` in `tests/functional/test_ci_hash_pins.py` (`SCRIPT_SHA256`) to the reviewed file. The first clean suite failed 26 pin tests until then; see the review's addendum;
- ran a clean-worktree full suite, recorded in the merge request.

**Batch V ends empty.** For the next register:
- **Fixed:** SEC-T900-02, -04 and -06.
- **New and fixed in the range:** SEC-T955-01 to -04.
- **Batch V's release condition is met.**

**Budgets:**

| Task | Used (about) | Budget |
|---|---|---|
| T954 | 220k | 100k |
| T955 | 108k | 60k |
