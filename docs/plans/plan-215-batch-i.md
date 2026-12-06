# plan-215 — Batch I: installer and generator

**Created:** 2026-12-06
**Based on:**
- `docs/artifacts/tracked-debt-register-v39.md` § 5 (batch I, 25 ids; the list is carried "as v37 § 5", reconstructed below from v14, v17 to v20, v22, v23 and v28);
- `docs/artifacts/security-review-t722-t725-batch-a-v1.md` (SEC-T722-01 to -05, SEC-T725-01 to -03, SEC-T724-01);
- `docs/artifacts/security-review-release-v10-v1.md` (SEC-T762-05);
- `docs/artifacts/security-review-t780-gemini-removal-v1.md` (SEC-T780-03, -04, -07);
- `docs/artifacts/tracked-debt-register-v5.md` (TD-T724-01), `-v12.md` (TL-T753-06, TL-T773-02 to -04, TL-T780-03 to -06), `-v17.md` (TL-T819-04), `-v20.md` (SEC-T835-03), `-v28.md` (TD-T888-01).

**Scopes:** `T936`, `T937`, `T938`.

## User request (2026-12-06, verbatim)

> I go

(The orchestrator had recommended: "batch I (25 items; SEC-T725-02 is marked "do first") or the release-bound batches V, Q and AB. I'd start batch I unless you want a release soon.")

## The 25 ids (the orchestrator's reconstruction)

v14 § 5 listed 23; v17 added QA-T818-03 and TL-T819-04; v18 removed TD-T774-01 and QA-T818-03 and added SEC-T829-01, -02; v19 swapped those for SEC-T832-01, -02; v20 removed them and added SEC-T835-03; v22/v23 added and removed TD-T849-01; v28 added TD-T888-01. Result:

| Part | Ids | Files (at the review's time; line numbers may have moved) |
|---|---|---|
| **A: `install.sh`** (T936) | SEC-T725-01, SEC-T725-02, SEC-T725-03, SEC-T762-05, TL-T753-06, SEC-T780-03, SEC-T780-04, SEC-T780-07, TL-T780-03, TL-T780-06 | `scripts/install.sh`, its tests |
| **B: generator and Python** (T937) | SEC-T722-01, SEC-T722-02, SEC-T722-03, SEC-T722-05, TL-T819-04, TL-T780-04, TL-T773-02, TL-T773-03, TL-T773-04, TL-T780-05, SEC-T724-01, TD-T724-01, SEC-T722-04, SEC-T835-03, TD-T888-01 | `implementation/scripts/sync.mjs`, `scripts/merge-mcp-json.py`, `implementation/runtime/memory/context_retriever.py`, `.../context_retriever_mcp_server/server.py`, their tests |

Each id's finding and recommended fix is in its source artifact. The agent first checks that the finding still applies at the current `develop` (some may have been fixed in passing, for example SEC-T722-04's userinfo redaction by T797); an id that no longer applies is reported with the evidence (file:line, commit), not changed.

## Task Decomposition

1. **T936** (devops-engineer), part A, in `agent/devops-engineer/T936`:
   - **SEC-T725-02 and SEC-T762-05 first** (v11 "do first"): the `authoringOnly` filter fails closed. A missing manifest or a missing `authoringOnly` key is an error, not an empty list; each entry must be in `files` and under the platform's commands directory; kept local names are refused. Check that every shipped manifest has the key (the generator writes it); if one does not, report it.
   - SEC-T725-01 (same-directory guard with `-ef`), SEC-T725-03 (refuse symlinks on the path components, or document as accepted with the reason), TL-T753-06 (`files` in a target's manifest names the withheld command: fix or rule no reader, with evidence), SEC-T780-04 (the FIFO hang in the three notice functions), SEC-T780-07 (`ascii_printable` on the two raw argv echoes), SEC-T780-03 (the stricter body-line scan), TL-T780-03 (merge the three near-identical `notice_previous_<platform>_install` functions only if ADR-014 D4.4 allows it; otherwise rule and say why), TL-T780-06 (the orphaned process after the FIFO test's timeout).
2. **T937** (backend-developer), part B, in `agent/backend-developer/T937`:
   - SEC-T722-01 (`..` in a dangling link's text), SEC-T722-02 (40 resolved hops, boundary tests 40 pass / 41 refused), SEC-T722-03 (refuse a token for an unknown server or a case variant; refuse object-form `tools` maps with an `mcp__` key), SEC-T722-05 (each MCP file's physical path under the physical ROOT or its `outputDir`), TL-T819-04 (`validateArgPlaceholders` beyond `args`, where placeholders can occur), TL-T780-04 (the long comment line), TL-T773-02 to -04, TL-T780-05 (the nits: names, rationale, wording, docstring).
   - SEC-T724-01 and TD-T724-01 (`merge-mcp-json.py`: accept only the reference forms the generator writes for that wrapper; literal generated `env` values do not read as hand-edited).
   - SEC-T722-04 (redact userinfo; catch `RemoteResolutionError` in the server's `main()` with one line, no traceback), SEC-T835-03 (blame git, not the remote, when git failed), TD-T888-01 (the substring check against random temp names).
   - Generated output must not change for the shipped sources; if `sync.mjs --check` or the registry check shows drift, regenerate under `implementation/` as the AGENTS.md describes and report it. No root refresh in this plan; if the root drift gate shows a change, stop and report.
3. **T938** (security-engineer): review T936 and T937 against this plan, OWASP, the Immutable Security Constraints, nothing weakened. Rule on every id the agents report as no longer applying, and on TL-T780-03 / SEC-T725-03 if ruled rather than changed. Grade every new finding.

Then the orchestrator: own verification (diff scope, every removed or loosened assertion's replacement, the gates, a clean-worktree suite on the merged result of both branches, the MR pipeline), one MR, merge pinned to the verified sha.

## Constraints

- No `docker`.
- Never open `tests/golden/held-out/`; recursive greps over `tests/` need `--exclude-dir=held-out`.
- Never read secrets, token files or the user's settings files.
- No change to runners, project settings or CI variables.
- No hand edit of a derived platform folder (`.claude/`, `.github/`, `.opencode/`, `.cline/`, `.clinerules/`, and their `implementation/.<platform>/` mirrors, which only `sync.mjs` writes).
- Installer tests run in temporary directories only; never run `install.sh` against this repository or the user's home.
- Mutation runs on a copy, with `timeout` and `ulimit -v`.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-06)

**T936** (devops-engineer, part A): `0bdc7372` (SEC-T725-02, SEC-T762-05: the `authoringOnly` check moves to the new `scripts/authoring-only-paths.py` and fails closed on a missing manifest or key, an entry not in `files`, outside the commands directory or under a kept name, and an `outputDir` mismatch), `b46a7ca7` (SEC-T725-01: `-ef` on the tree and the entry's directory, deliberately not per file; SEC-T725-03: `guard_authoring_marker` refuses a symlink on the marker path in every mode), `2d9b2d72` (SEC-T780-07), `697fd19e` (SEC-T780-03, -04, TL-T780-03, -06: shared `previous_install_detected`, a non-blocking `O_NOFOLLOW` reader with `S_ISREG`, a stricter body-line scan, process-group kill on timeout). TL-T753-06 ruled: no reader of a target's `files`. During its timeout mutation the agent killed three orphaned `head` processes of its own and removed their temporary directory `/tmp/emage-projections-only-5f1gnjxp`. About 173k tokens against 120k.

**T937** (backend-developer, part B): `216167c0` (SEC-T835-03, SEC-T722-04's remaining `main()` half; the userinfo redaction was already done by T797/T831), `b039d725` (TD-T888-01), `a33b7120` (SEC-T724-01, TD-T724-01), `c43943be` (TL-T819-04, TL-T780-04), `196a9446` (SEC-T722-03, TL-T773-04), `f1978c43` (SEC-T722-01, -02, -05), `69b26878` (TL-T773-02, -03, TL-T780-05), `888b2c25` (two `test_mcp_agent_denials` fixtures aligned). No generated output changed. The 41-hop bound is an equivalent mutant now (the kernel reports ELOOP first) and stays as a defensive limit. About 235k tokens against 120k.

**T938** (security-engineer): `docs/artifacts/security-review-t938-batch-i-v1.md`, **CONDITIONAL_PASS**; condition C1 (the SEC-T722-03 refusal tests and the `test_mcp_agent_denials` replacement) closed by the orchestrator's addendum in the same artifact. All 25 ids fixed or ruled (TL-T753-06 no reader). New LOW for the next register: SEC-T938-01 (the kept-name check compares only the first path component; `.` components pass), SEC-T938-02 (the notice-body scan lacks `unlink`, `truncate`, `dd`, `install`, `find -delete`). Six migration notes for the next release document are in § 4 of the review.

**CI fix after the first MR pipeline (2026-12-06):** MR !743 pipelines 3161422699 and 3161422622 failed on one test, `test_a_chain_of_40_links_is_followed_to_its_end` (new in T937). In `unit-tests` job 18698473117 (`python:3.12-alpine`, Alpine's nodejs, musl) `fs.realpath` itself refused the plain 40-link chain with ELOOP (the `cannot resolve … (ELOOP)` branch of `physicalFolded`, not the hand-hop bound); glibc locally follows 40. musl's source could not be read (its site timed out, the mirror path was 404), so its exact limit is not stated. `94a81fee` (T937 agent, resumed) loosens the test on purpose: a 40-link chain is either followed to its end or refused fail-closed with ELOOP, nothing written and no input deleted, and it must never be refused by the hand-hop bound (which still catches the old 39-hop loop on glibc); the 41-link refusal test is unchanged; the `sync.mjs` comment and the test docstring no longer claim the 40th link is always followed. SEC-T722-02 stays fixed: the bound is 40 hand hops and the comment is correct.

**The orchestrator's own verification:** both branches combined at `684852bf`; gates (ledger, scorecard, `sync.mjs --check`, registry, root drift `[]`) pass; every removed assertion in the test diff has an equal or stricter replacement; clean-worktree suite at `684852bf` 3051 OK, skipped=24 (three active rows); after `94a81fee` the hop-limit, CI-pin and function-size tests (211 OK) and the generator checks; the full suite on musl is the MR pipeline's `unit-tests`, as recorded in the merge request.

