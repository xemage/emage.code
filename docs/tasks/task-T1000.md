# T1000 — Security review of merge request E (plan-238 and the plan-239 runbook)

**ID:** T1000
**Owner:** security-engineer
**Status:** done
**Priority:** P1
**Tier:** judgment
**Depends on:** T998, T999, T1002, T1004
**Affects:** —
**Created:** 2026-12-21
**Based on:**
- `docs/plans/plan-238-due-now-debt-y-ab.md` (§ Facts found while planning); `docs/plans/plan-239-benchmark-pilot.md`
- `docs/decisions/ADR-018-review-depth-by-risk.md`; the rules at the top of `docs/tracked-debt.md`
- `docs/artifacts/security-review-t978-batch-ad-v1.md` (SEC-T978-01, SEC-T978-03)

**Model:** Opus 5.5. Read-only: the orchestrator gives you the diff as a file.

## 1. What to review

The whole diff of merge request E against `develop`:

1. **T998 (SEC-T978-01, SEC-T978-03).** Is every statement about `GITLAB_PERMISSION_MODE=modify` and `GITLAB_DENIED_TOOLS_REGEX` true to the code of the pinned server? The extracted tarball of `@zereight/mcp-gitlab@3.1.2` (integrity checked by the orchestrator) is at `/tmp/claude-1000/s/670097500169/scratchpad/dl-gitlab-312/pkg/package/build/`; read `tools/registry.js` (`deleteTools`, `destructiveTools`), `tools/permission.js`, `tools/denied-regex.js` and the call handler in `index.js` (search "Enforce list-time filtering on direct calls"). Is the advice (token below Maintainer, the anchored pattern, read the log) right and enough? Is the Python 3.11 floor supported by T998's check results in the commit and the orchestrator's notes?
2. **T999 (SEC-T867-03, TL-T876-02, SEC-T856-02).** Does the new user-name pattern close the gap without a false negative that matters? Is the generated output byte-identical (the orchestrator gives you the `sync.mjs --check` result)? Do the recorded counts support SEC-T856-02 staying open "On trigger"?
3. **T1002, the runbook.** Key handling (a key used only for the pilot, spending limit, no shell history, no persistent file, revoked at the end); isolation (a VM used only for the pilot, no other credential, not a production host, no Git credentials); what the runs execute (untrusted task images, an agent with permissive settings); what is copied back; the stop rules; whether the caps keep the user's $60 and $75 limits.
4. **T1004, the removal of the `supabase` MCP server, and the root refresh.** Added to this brief on 2026-12-21, after plan-239 Addendum 1. Is the server gone from every generated file and the root copy? Is the migration text right about what `install.sh --update` removes or keeps, and about Opencode, where the generated `supabase_*: deny` is gone with the server, so an entry a user keeps is open to every agent? Do the changed tests still guard what they guarded, or did any get weaker?

## 2. Output

`docs/artifacts/security-review-t1000-merge-request-e-v1.md` text, returned in your report (you have no write tool; the orchestrator saves it verbatim): a verdict (`PASS` | `CONDITIONAL_PASS` | `FAIL`), findings `SEC-T1000-NN` with grade (`SECURITY:CRITICAL|HIGH|MEDIUM|LOW`), location, description, impact and remediation, an OWASP coverage table, and for each debt id of plan-238 whether it may close, narrow or stay open, with the reason.

## 3. Rules

Read only. Never open `tests/golden/held-out/`. Never read `.env*`, credential or token files, or the user's settings files. Do not estimate your token use.

## 4. Blocker protocol

Report a blocker with type and severity if the diff file is missing or a file you need cannot be read.
