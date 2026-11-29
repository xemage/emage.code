# plan-209 — Brave 2.2.0 pin bump

**Created:** 2026-11-29
**Based on:**
- `docs/artifacts/tracked-debt-register-v37.md` (§ 6.3 and § 7: the Brave 2.2.0 question);
- `docs/plans/plan-173-brave-2-1-5-pin-bump.md` (the 2.1.5 bump, the pattern for this one);
- `docs/artifacts/security-review-t852-brave-2-1-5-v1.md`;
- `docs/wiki/mcp-pin-bump-checklist.md`.

**Scopes:** `T924`, `T925`, `T926`.

## User decision (2026-11-29, verbatim)

The user asked: "Check if there is a new Brave". The orchestrator reported that nothing is newer than 2.2.0 and recommended staying on 2.1.5, as 2.2.0 carries no security fix. It added that a bump would be a normal pin bump with the checklist, a security review and a root refresh with the user's approval. The user answered:

> Bump

## Facts (the orchestrator's record, 2026-11-29)

- **Release:** `@brave/brave-search-mcp-server@2.2.0`, published 2026-11-19T17:17:41Z, `gitHead` `78f32e1d`. npm `latest` is 2.2.0; no newer version exists on npm or GitHub releases. It is 10 days old, past the 7-day young-pin window.
- **Provenance:** `dist.attestations.provenance` present (SLSA v1). No `preinstall`, `install` or `postinstall` script.
- **Dependencies** (exact): as 2.1.5 (`@modelcontextprotocol/sdk` 1.32.2, `zod` 4.6.7, `dotenv` 17.3.1, `express` 5.2.1, `commander` 14.0.3), plus a new `eventsource-parser` 3.1.1.
- **Size:** unpacked 250137 bytes, against 196303 for 2.1.5.
- **Release notes (GitHub v2.2.0):**
  - a new tool `brave_answers` (Answers API; `enable_citations`; `enable_research`, which can run for several minutes with progress notifications; needs an Answers plan on the key);
  - `brave_summarizer` deprecated but working;
  - summarizer output changes (entity lists kept; footnote references);
  - a fix for API errors whose body is not JSON.
  - No security fix is listed.
- **Current pin:** `@brave/brave-search-mcp-server@2.1.5` in `implementation/knowledge/mcp/servers.yaml`, the generated mirrors, `tests/functional/test_mcp_package_pins.py` and `tests/functional/test_pin_bump_checklist.py`; the checklist names 2.1.5 in § 1, § 4 and § 5.

## Task Decomposition

1. **T924** (devops-engineer): the bump, following `docs/wiki/mcp-pin-bump-checklist.md` § 1, as T851 did.
   1. **Review the package:**
      - its provenance;
      - its maintainers;
      - install scripts;
      - the new dependency `eventsource-parser` 3.1.1: its own provenance, dependencies, install scripts and advisories;
      - `npm diff` from 2.1.5 to 2.2.0, read in full for new network, process, file or env access and new endpoints.
      - Name every new endpoint (the Answers API) and say whether it is on the same host as the existing calls.
   2. **The transport flag:** check that `--transport stdio` still overrides `BRAVE_MCP_TRANSPORT` in 2.2.0's `dist/config.js`.
   3. **SEC-T702-08 (batch P, upstream issue #377):** say whether 2.2.0 changes it.
   4. **Audit:**
      - `audit-mcp-pins.py audit --audit-level low` with 2.2.0;
      - the release gate `audit --audit-level high --signatures` without `--accept`;
      - `age` over the npm pins.
   5. **The pin:** edit it in `servers.yaml` and in the tests, re-aiming every test that names 2.1.5 as the current pin, with no assertion weakened. Then run `sync.mjs --root implementation` and `generate-registry.py`.
   6. **The checklist:** § 1 (the brave line), § 4 (the gate command, if it names the pin) and a § 5 run record.
   7. **New tool names:** grep the repository (outside `tests/golden/held-out/`) for Brave tool names such as `brave_summarizer` and `brave_web_search`. Report any list or doc that should name `brave_answers` or the deprecation, and fix it if it is in scope.
   8. **Declare the root drift** in `tests/_baselines/root-install-drift.json`, as T851 did.

   **Stop and report** if 2.2.0 or its new dependency shows an advisory at high or above, if provenance is missing, or if the diff shows new process or file access.
2. **T925** (security-engineer, read-only): review T924.
   - Does the bump introduce anything new (the dependency, the endpoint, the long-running research call)?
   - Do SEC-T702-07 (forced stdio) and SEC-T702-08 still hold as recorded?
   - Is any test or control weakened?
3. **T926** (orchestrator): the root refresh. It **needs the user's approval at that moment.**

## Constraints

- Do not run the Brave server and do not use an API key.
- No `docker`.
- Never read secrets or the user's settings files (`.claude/settings*.json`, `.vscode/*.json` in the root).
- Never open `tests/golden/held-out/`.
- Accepted ADRs, immutable `-vN` artifacts and shipped release documents are not edited.
- The derived root folders are not edited by hand; they change only in T926.

## Addendum (2026-11-29): SEC-T925-02

T925 (PASS) found that the new tool `brave_answers` is on by default (SEC-T925-02, LOW). The orchestrator asked the user, in the question dialog: "Should we keep it on or turn it off at launch?" The user chose, verbatim: "Turn it off (Recommended)". The option read: add `--disabled-tools brave_answers` to the Brave launch line; the launch test then allows exactly that one extra flag, and every other flag stays forbidden; caveat: a user-set `BRAVE_MCP_ENABLED_TOOLS` makes Brave refuse to start.

- **T924 (continued):** add the flag in `servers.yaml`, regenerate, and re-aim `_brave_launch_ok` and its tests to require exactly `--transport stdio --disabled-tools brave_answers`. Every other flag and `BRAVE_MCP_*` stay forbidden. Add mutations for the flag. Document the flag and the caveat in the checklist and the MCP server docs. Also fix T925's O-1 wording in checklist § 1 item 2.
- **T925 (continued):** re-review the addition.

## Approval

- [ ] Approved by the user

## Outcome (2026-11-29)

**T924** (devops-engineer, `58aa2eae`, `d5d48810`): the `brave` pin is `@brave/brave-search-mcp-server@2.2.0`, launched as `--transport stdio --disabled-tools brave_answers`.
- **Review:** SLSA v1 provenance, the same 10 maintainers, no install script; `eventsource-parser` 3.1.1 is dependency-free and has no fs, process, network or env access. `npm diff` read: `dist/config.js`, `dist/index.js` and `dist/utils.js` byte-identical to 2.1.5 (the orchestrator re-ran `cmp`); one new endpoint, `/res/v1/chat/completions`, on the same constant host.
- **Audits:** `--audit-level low` clean before and after; the release gate with `--signatures` and no `--accept` exit 0; `provenance` and `age` exit 0.
- **Checklist and tests:** the voided 2.1.5 young-pin exception removed and the exception test made exact; the Brave launch flags note; § 5 records. Launch test exact for both flags, 18 in-test mutations; file mutations each caught.
- **Budget:** about 120k + 145k tokens by the harness count (bump and follow-up) against 80k + 40k.

**T925** (security-engineer): v1 PASS, with SEC-T925-01 (unbounded Answers stream and error-body reads, LOW) and SEC-T925-02 (`brave_answers` on by default, LOW). After the user's choice, v2 PASS: SEC-T925-02 fixed; SEC-T925-01 carried (the stream path is unreachable while the tool is off; the error-body read is the SEC-T702-08 class); SEC-T925-03 new LOW (new tools are off only by a deny list), for which the orchestrator added the checklist rule in `cd32ac80` (a decision on each new tool at every bump). SEC-T702-07 holds; SEC-T702-08 open. For register v38: SEC-T925-01, -02 (fixed), -03 (fixed by the rule, or tracked, the tech-lead rules).

**T926** (orchestrator): the root refresh, with the user's approval at that moment (question dialog, verbatim: "Refresh now (Recommended)"). `bash scripts/install.sh --target <worktree> --platform all --projections-only` exited 0 and changed exactly the 4 declared paths, with identical 3-line diffs. Drift baseline emptied; `--print-drift` gives `[]`.

**The orchestrator's own verification:** provenance, the `cmp` identity, the runtime file access and API host, the diff scope, no weakened assertion, the gates, and the clean suite at `d5d48810` (2932 OK, skipped=24: one fewer skip because the ledger had active tasks). The suite and pipeline at the closeout head are recorded in the merge request.
