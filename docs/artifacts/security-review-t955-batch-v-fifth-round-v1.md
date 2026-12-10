# Security Review: T955 — plan-227 batch V fifth round (T954: SEC-T900-02, -04, -06)

**Based on:** `docs/plans/plan-227-batch-v-fifth-round.md` (worktree `agent-devops-engineer-T954`); `docs/artifacts/security-review-t900-batch-v-v1.md` § New findings (SEC-T900-02, -04, -06 rows and remediations) and its orchestrator's addendum; the diff `t955-diff.patch` for `5caeb3e2` on `agent/devops-engineer/T954`; the orchestrator's `t955-evidence.md`; `scripts/verify-release-docs.py` at `5caeb3e2` (`normalize_target`, `strip_code`, `markdown_tokens`, `check_links` and the new helpers, `without_code_spans`, `without_comments`, `table_code_html_line`, `document_refusal`, `parsed_refusal`, `run_checks`, `REQUIRED_FILES`); `scripts/verify-release-docs.py` on develop (`7f6812bc`) for comparison; `tests/functional/test_verify_release_docs.py` at `5caeb3e2` (`BatchVFifthRoundTests` and the changed line in `BatchVFourthRoundTests`).
**Reviewer:** security-engineer (read-only; no shell, so every claim below is reasoned from the code, none was run. Test results and sweeps are the orchestrator's and the developer's).
**Date:** 2026-12-09.

## Summary
- **Risk Level:** LOW
- **Findings:** 0 CRITICAL, 0 HIGH, 0 MEDIUM, 4 LOW (new)
- **Status:** PASS

## Per-id status

| Id | Status | Basis |
|----|--------|-------|
| SEC-T900-02 | fixed | `table_pipe_tag_line` now refuses when `pipe_and_tag_outside_code(token.content)` **or** `pipe_and_tag_outside_parsed_code(token)` is true. The first operand is the old textual cut with only the SEC-T900-04 narrowing, so the union refuses no less than before. The parser cut removes only what markdown-it reports as `code_inline` (image alt included, via `inline_leaves`) or as an `html_inline` comment. A span it cannot place ends the cut and keeps the rest (`break`), which fails closed. Both shapes from T900 § 3 are tested: the escaped backtick pair around `\|<b>`, and `<!--` in one title with `-->` in a later one. The image-alt and blockquote variants are tested too. The remaining bypass is in SEC-T955-01, which already existed before T954. |
| SEC-T900-04 | fixed (intended relaxation) | `TAG_START_RE = <[A-Za-z/!?]` covers every CommonMark raw-HTML start: open tag, closing tag, comment, processing instruction, declaration and CDATA. It also covers every URI autolink, because a scheme starts with an ASCII letter. It misses email autolinks whose local part starts with a digit or a symbol such as `_`, `.`, `+`, `=` or `#`. These produce only a `mailto:` link, but the help text says every autolink still counts: SEC-T955-02. `<b>`, `</b>`, `<!--`, `<?x`, `<!X` and `<https://…>` are still refused (tested). `< 100 ms`, `<=`, `<-`, `<<` and a trailing `<` now pass (tested). |
| SEC-T900-06 | fixed per its remediation, with two declared deviations | The parser path adds the `link_open` `href` and `image` `src` targets, references resolved, to the pattern path. A path the pattern path already looked up keeps that verdict (`seen`), so it never checks fewer targets than before. Percent-encoding is decoded with `urllib.parse.unquote`, and the raw and decoded forms are both tried. A target with a URI scheme is skipped, which is correct: markdown-it's `validateLink` already drops `javascript:`, `vbscript:`, `file:` and non-image `data:`, and the gate is not an XSS filter. If the tokens are missing (over a limit, at the nesting limit, or no parser), the gate reports "cannot check" and fails closed. Deviation 2, where the parser path is skipped when the pattern path found "cannot check", loses nothing: that file has already failed. Deviation 1, code-only link text, leaves a known gap that the help text does not state: SEC-T955-04. The parser path now also runs on `scripts/install.sh` and on every other required file: SEC-T955-03. |

## Answers to the probes

1. **Union and completeness.**
   - The old check was `"|" in rest and "<" in rest` on the textual cut. The new check is `pipe_and_tag(textual) or pipe_and_tag(parsed)`. The only thing it refuses less is a `<` that is not followed by `[A-Za-z/!?]`, which is the intended SEC-T900-04 relaxation.
   - The cuts join text at their seams. A join can create a new `<`+letter pair, which makes the gate refuse more, never less. A contiguous `<b` in the source can never be split by a cut, because cuts start and end at backtick runs or at the exact edges of a comment.
   - CommonMark raw HTML is complete under the set: `<` + letter, `</`, `<!--`, `<?`, `<!` + letter, and `<![CDATA[`.
   - Autolinks: URI autolinks are covered. Email autolinks are not fully covered: SEC-T955-02.
   - GLFM adds no other inline construct that starts with `<`.
   - `\<b` and `&lt;` behave as documented. `\<` still counts, which fails closed.
2. **SEC-T900-02: does the parser cut fail closed?**
   - **A span that cannot be placed:** `span()` returns None, and the cut keeps the rest of the content. Tested by changing the child's content.
   - **A wrong placement:** `span()` may match an earlier backtick pair, for example one inside a link title. That pair's content must still equal the child's content, apart from the newline↔space change and one trimmed space on each side. The real span then stays in the kept text with the same characters, so the result for `|` and for a tag-shaped `<` can only stay the same or become a refusal. Comments are found by exact `find`, so the same argument holds.
   - **Escaped backticks:** `BacktickRuns.opener` treats the first backtick of a run as escaped after an odd number of backslashes. This matches CommonMark: inside a span a backslash is literal, so closers are never escaped. If the two disagree, the result is a failure to place the span, which fails closed.
   - **Image alt text:** the alt is walked in place. Title text is not a child of the inline token, so it stays in the kept text, which is the point of the fix.
   - **Cost:** every run is visited once through the cursor, and closers are found by bisection. The content comparison runs only when the lengths match. In the worst case the total compare cost is bounded by the text size times the number of distinct run lengths, about √(2n) at the cap. It runs in C slices, so it is not a practical risk. The developer's timing test (nine shapes at the cap, under 2 s) agrees.
   - **A bypass past both cuts:** yes, one, and it already existed before T954. A comment that holds `|` and then a tag, as in `| a | <!-- x | <b> --> |`, is removed by both cuts. A GFM table splits cells at every unescaped `|`, inside a comment too, so `<b>` becomes live in the next cell. The table-rule parse (`table_html_refusal`) catches it only when markdown-it-py also sees a table, which is the same precondition as SEC-T900-02. Code spans have their own fail-closed rule for this case (`table_code_html_line`); comments have none: SEC-T955-01.
3. **SEC-T900-06**
   - **Percent-decoding:** `%2e%2e/x.md` decodes to `../x.md`. Browsers treat `%2e%2e` as a dot-segment too, so the two agree. `%2F` decodes to a separator, which a server would not do, so a link could pass that GitLab would 404. That costs link quality only, not security, and it is not graded.
   - **URI-scheme skip:** correct, as above. A relative file whose name contains `:` before any `/` is a URI with a scheme to a browser too.
   - **Other targets:** empty, fragment-only and absolute targets behave as in the pattern path. `[a]()` is still refused by the SEC-T888-03 excerpt scan.
   - **Deviation 1:** acceptable, because it never checks fewer targets than before. Note that `check_links` runs only on `REQUIRED_FILES` and on the tag's own document, so v3.0.0.md and v3.0.1.md are link-checked only when those tags are re-verified (and in the developer's sweep). The gap should be stated where an author reads it: SEC-T955-04.
   - **Deviation 2:** acceptable, as stated in the table.
   - **"Cannot check":** fails closed in all four cases: over `MAX_DOCUMENT_CHARS`, a line over `MAX_LINE_CHARS`, at the nesting limit, and with `MarkdownIt` absent. All four are tested.
4. **Parser cost on `REQUIRED_FILES`:** this is new. Ten required files plus the tag's own document can each take up to about 47 s on the parser's worst shape at the cap (CI pin 4.2.0, developer's figure, not re-run). That gives about 8–9 min if every file were crafted. Only a committer can bring it about, the change is reviewed in the MR, a run that is stopped by the job timeout fails closed, and real files parse in milliseconds. Graded LOW together with the install.sh and size-cap points: SEC-T955-03.
5. **Weakened assertions:** none beyond the intended one.
   - The only test line removed is the `"``a` |<"` → `"``a` |<b"` input change. The new SEC-T900-04 test asserts that the old input now passes, so the change is visible and intended.
   - The new refusal message still holds the substring `TABLE_RULE` and `(SEC-T888-01)`.
   - The script removals are the old rule bodies and the old message, replaced by supersets.
   - Orchestrator's run: 255 tests OK on markdown-it-py 3.0.0. The developer reports 255 OK on the 4.2.0 CI pin and 11 mutations, each failing a named test (not re-run).

## New findings

| Id | Severity | OWASP | Location | Description | Remediation |
|----|----------|-------|----------|-------------|-------------|
| SEC-T955-01 | SECURITY:LOW | A03 | `without_comments`, `without_parsed_code`, `table_code_html_line` | An HTML comment that holds a `\|` and then a tag-shaped `<`, in a paragraph that may be a table, is cut by both cuts. GFM splits cells at that `\|`, so the rest of the comment, `<b> -->`, can be live HTML in the next cell. Only the table-rule parse catches it, and only when markdown-it-py also reads a table. Code spans have a fail-closed rule for this split (`table_code_html_line`); comments have none. This existed before T954 (T888/T899 excluded comments), it needs a committer, and the MR review and GitLab's sanitizer limit the impact. | Do not cut a comment that holds a `\|`: in `without_comments` and in `without_parsed_code`, keep such a comment in the kept text, so the existing rule sees its `\|` and `<`. For example, in `without_parsed_code`: `elif child.type == "html_inline" and holds_only_comments(child.content) and "\|" not in child.content:`, and the same test on the found slice in `without_comments`. Test: `\| a \| <!-- x \| <b> --> \|` in a paragraph that markdown-it-py does not read as a table is refused. |
| SEC-T955-02 | SECURITY:LOW | A04 (inaccurate control documentation) | `TAG_START_RE`, `MIGRATION_POINTER_HELP` | The help text says an autolink "still counts". A CommonMark email autolink can start with a digit or with one of `.#$%&'*+=^_{}~-`, as in `<1@example.com>` or `<_x@example.com>`. Those are not counted, and the test pins `a \| <_x` as allowed. The result is a visible `mailto:` link, not hidden text or raw HTML, so the effect is small. The claim is still wrong. | Either add the email-autolink start characters to `TAG_START_RE` (`<[A-Za-z0-9/!?.#$%&'*+=^_{}~-]`, which would bring back refusals for `<1`), or say in the help text: "a URI autolink, which therefore still counts; an email autolink that starts with a digit or a symbol does not count, since it makes only a mailto link". |
| SEC-T955-03 | SECURITY:LOW | A04 / A05 (resource use, false refusal) | `check_links` → `check_parsed_links`, `REQUIRED_FILES` | The parser path now parses every required file, `scripts/install.sh` included, which is not Markdown. The cost is up to about 47 s per file on the worst shape on 4.2.0, about 8–9 min in total, bounded only by the job timeout (fails closed). The size limits also become a release blocker for these files: if `README.md` or `scripts/install.sh` grows past 131072 characters or past the nesting limit, every tag fails with "cannot check a link … reference links". The message does not say that the file only needs to be shorter. Today's files pass (`--tag v12.0.0` exits 0). Sizes were not measured. | Run `check_parsed_links` only for `.md` files: skip `scripts/install.sh`, whose `[x](y)` patterns are not links. Record each required file's current size against the cap in the help text or in a test (`assertLess(len(text), MAX_DOCUMENT_CHARS * 0.8)`), so growth shows up before a tag. Optionally, give the run a time budget and report "cannot check" when it is spent. |
| SEC-T955-04 | SECURITY:LOW | A04 | `parsed_link_targets` / `text_is_only_code`; help text | A link or image whose text is only a code span is checked by neither path, as before (T899). An author can therefore keep a broken target out of the check by writing its text as code. The code docstring says so; the help text, which says what the gate checks, does not. Links in raw HTML (`<a href>`, `<img src>`) in required files are not checked either. That already existed before T954, and release documents refuse HTML. | Add to the help text: "the target of a link whose text is only a code span, and of a link written in HTML, is not checked". Or check code-only links and exempt only a listed set of published paths (`docs/releases/v3.0.0.md`, `v3.0.1.md`). |

Not graded (for QA or the Tech Lead): `test_sec_t900_02_a_span_the_cut_cannot_place_keeps_the_rest` changes `children[...].content` on tokens returned by `markdown_tokens`, which is `lru_cache`d and shared. If another test in the same loaded module parses the same text, it gets the changed tokens. Copy the token first (`copy.deepcopy`), or call `markdown_tokens.cache_clear()` in `tearDown`.

## Recommendations (priority order)
1. Fix SEC-T955-01 in this MR if it is cheap (a two-line condition and one test). It is the same backstop gap as SEC-T900-02, in comments instead of titles. Otherwise track it as LOW in the next register, in batch V if batch V is to stay the gate's release condition.
2. SEC-T955-03: limit the parser path to `.md` files and pin the required-file sizes in a test.
3. SEC-T955-02 and SEC-T955-04: correct the help text.
4. Fix the test's change to cached tokens (not graded).

## VERDICT: PASS

### Findings Summary
| Severity | Count | Resolved | Remaining |
|----------|-------|----------|-----------|
| CRITICAL | 0 | 0 | 0 |
| HIGH | 0 | 0 | 0 |
| MEDIUM | 0 | 0 | 0 |
| LOW | 3 reviewed ids + 4 new | 3 (SEC-T900-02, -04, -06) | 4 (SEC-T955-01 to -04) |

### Justification
SEC-T900-02, -04 and -06 are fixed as their remediations and plan-227 asked:
- Each fix is a union with the old check.
- The only relaxation is the intended one for SEC-T900-04.
- Every new path fails closed when it cannot place a span or cannot read a document.
- No assertion is weakened beyond the intended input change, which a new test makes visible.

No Immutable Security Constraint is breached, and no control that `security-guidelines.md` requires is removed or weakened. The four new findings are LOW, and the first already existed before T954. The verdict is PASS on the condition, from § Verdict Rules, that each new LOW is tracked as technical debt.

### Conditions
- SEC-T955-01 to -04: owner=@orchestrator (record them) / @devops-engineer (fix), remediation=as in the table, deadline=the next register as tracked LOW debt, or this MR for SEC-T955-01.

### Blockers
None.

### OWASP Coverage
| Category | Reviewed | Findings |
|----------|----------|----------|
| A01: Broken Access Control | No (not in scope) | 0 |
| A02: Cryptographic Failures | No (not in scope) | 0 |
| A03: Injection | Yes (HTML left live by a table cell split) | 1 (SEC-T955-01) |
| A04: Insecure Design | Yes (gate coverage and documentation) | 3 (SEC-T955-02, -03, -04) |
| A05: Security Misconfiguration | Yes (resource limits) | shared with SEC-T955-03 |
| A06: Vulnerable Components | No (no dependency change; markdown-it-py pin unchanged) | 0 |
| A07: Auth Failures | No (not in scope) | 0 |
| A08: Data Integrity Failures | Yes (the release gate is a CI integrity control) | 0 |
| A09: Logging & Monitoring | Yes (messages name the path and the target, never content) | 0 |
| A10: SSRF | Yes (no network; local `exists()` only) | 0 |

## What stays open
- SEC-T955-01 to -04, all LOW.
- Batch V's three ids close with this MR. Whether SEC-T955-01 joins batch V is the orchestrator's decision.

## Orchestrator's addendum (2026-12-09)

The reviewer recommended fixing SEC-T955-01 in this merge request and listed cheap fixes for the other three. The developer did all four in a follow-up commit, `db013067`, on the same branch:

- **SEC-T955-01:** a comment that holds a `|` is no longer cut, by `without_comments` or by `without_parsed_code`. New test `test_sec_t955_01_a_comment_holding_a_pipe_is_not_cut`, with three shapes. T900's own comment shape is now refused by both cuts and is asserted so. The orchestrator ran the mutation that reverts both changes, in a detached worktree with `ulimit -v` and `timeout`: all three subtests fail.
- **SEC-T955-03:** the parser link check runs only for `.md` files, so `scripts/install.sh` is not parsed. A test keeps each required `.md` file under 80% of `MAX_DOCUMENT_CHARS` and below the nesting limit. The "cannot check" message says that the file only needs to be shorter or to nest less.
- **SEC-T955-02 and SEC-T955-04:** the help text is corrected as the table asks, and a test pins the wording.
- **Ungraded item:** the tests copy the `lru_cache`d tokens before they change them.

The orchestrator read the diff. No assertion is weakened: each test input that changed is still asserted, and the comment shapes moved from "allowed" to "refused". The orchestrator's runs at `db013067`: `test_verify_release_docs` ran 260 tests, OK, and `verify-release-docs.py --tag v12.0.0` exits 0. The follow-up implements this review's own remediations, so no second review was held. **For the next register:** SEC-T900-02, -04 and -06 are fixed, and SEC-T955-01 to -04 are minted and fixed in this merge request. Batch V is empty.

**Pin update (orchestrator, 2026-12-09):** the first clean-worktree suite at `b34b826a` failed 26 tests, all in `tests/functional/test_ci_hash_pins.py`. Both pipelines failed for the same reason. `scripts/verify-release-docs.py` runs in the CI release jobs and is pinned by sha256 in `SCRIPT_SHA256`. Its control asks that an intended change update the hash and be reviewed by the Security Engineer (SEC-T918-01, -02). This review covers the change. The pin is moved from `a0aeecc9…` (develop) to `a29d2d1d…`, the file at `db013067`, unchanged since. No other test failed. `test_ci_hash_pins` now passes (183 tests).
