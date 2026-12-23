# T1018 — Release document v14.0.0

**ID:** T1018
**Owner:** release-manager
**Status:** done
**Priority:** P0
**Tier:** judgment
**Depends on:** T1016, T1017
**Affects:** —
**Created:** 2026-12-22
**Completed:** 2026-12-23
**Based on:** `docs/plans/plan-241-release-v14.md` (all addenda); `docs/artifacts/release-next-audit-v3.md`; `docs/artifacts/mcp-pin-audit-next-v3.md`; `docs/artifacts/security-confirmation-t1016-sec-t660-t665-v2.md`; `docs/artifacts/security-review-t1024-playwright-pin-v1.md`; `docs/artifacts/codex-smoke-test-v1.md`; `docs/benchmarks/tb-delta-pilot-v2.md`; `docs/tracked-debt.md`; `docs/releases/_template.md`

## Objective

`docs/releases/v14.0.0.md`: what changed since v13.0.0, what stops working, and what a user has to do. The release job publishes the whole file as the GitLab Release description.

## Reader and style

The reader uses emage.code in a project and updates from v13.0.0. They know neither our plans nor our task numbers, and many read English as a second language.

- Plain English and short sentences. Say what the reader sees and what they do. Explain a term where it first appears.
- An internal id goes in parentheses at the end of the entry, never in the place of an explanation. No id in the Summary.
- Each breaking change is one entry: who is affected, what stops, and the migration item to read.
- Shorter than v13.0.0 (287 lines, 54 KB). Do not say the same thing in Highlights, Breaking changes and Changelog; link to the one full place.
- Limits stand beside the number that they limit, not at the end.

## Content

1. **Summary, Install.** The template's platform table with Codex and Antigravity. Node 22.24.0, 24.24.0 or 26.15.1 or later in the same line; Python 3.11 or later. Users of a release before v13.0.0 read the older guides first.
2. **Highlights:** § 7 of the audit, with each limit.
3. **Breaking changes:** B-1 to B-7. The count in the verdict is the number of entries.
4. **Migration Guide:** MI-1 to MI-13 in the audit's order, with the order for the reader at the top. **MI-2 changes with T1025:** a read-only user replaces `GITLAB_READ_ONLY_MODE=true` by `GITLAB_PERMISSION_MODE=readonly` before the update, and the installer of v14.0.0 keeps it and says so. An older installer writes `modify` back. On Codex the table is first moved out of the generated block. MI-4 names Node 26.15.1. The reason to update in MI-2, from T1024, word for word:
   > v13.0.0 starts `@zereight/mcp-gitlab` 2.2.5, which is in the range of more than a dozen published advisories. One that can apply to a normal setup: a hidden instruction in an issue can make your session switch on the server's download tool and overwrite files in your project (GHSA-vhp9-2xfv-rrfv, high, fixed in 2.3.0). No published advisory applies to 3.1.2 (read on 2026-12-23).
5. **Changelog:** Features, Fixes and Internal from §§ 1 to 3 of the audit, one line each.
6. **Known Issues:** the list of v13.0.0, changed as § 12 of the audit says, plus the 18 extra skills (TL-T1014-02), `server-memory` 1.0.0 (F-2, with T1024's grade), and what was observed in the two new clients: on 2026-12-23 Codex CLI 0.172.0-alpha.2, a pre-release older than the version that our guide follows, found the 45 skills and listed the ten servers; no session started, so no agent, skill, server or command rule has run in it, and nobody has tried Antigravity (`docs/artifacts/codex-smoke-test-v1.md`, TD-T1009-01). The audit's sentences that nothing was observed are older than this test. K-16 carries the scope of items 49, 57 and 59 and the user's new acceptance. One more, from T1024, word for word:
   > **Start an assistant only in a folder whose files you trust.** `npx`, which starts five of the servers, reads the project's `.npmrc` and `node_modules`. A hostile project or branch can use them to run its own program with your rights, or to read exported variables such as API keys. This is not new in v14.0.0. Details: `implementation/SECURITY.md`, section 4.2 (SEC-T1024-02).
7. **Gate Verdicts and RELEASE VERDICT:** pending, for T1022. **Rollback Plan:** the audit's "Rollback (tried)".

## What the document must not claim

§ 11 of the audit, with points 1 and 7 changed. Point 1: the document does not say that anything was observed in Codex beyond the skill list and the server list, that anything was observed in Antigravity, or that Codex enforces an agent's limits. Point 7: `readonly` survives an update with the installer of v14.0.0 on the five clients with a JSON file. It does not survive an older installer, nor inside the generated block on Codex. `modify` still does not block the three tools.

Three places of the audit are not copied (T1024): `release-next-audit-v3.md:149` and the first half of `:356` are out of date, because `readonly` now survives an update; `:265` praises a redirect fix that the shipped entry never needed.

The bundled browser: Google's build of 2026-12-09, a higher number than Stable but without a proof that it has the Stable fixes of 2026-12-15 and 2026-12-17 (SEC-T1024-03). The document does not call it "current" or "fully patched".

Neither Codex nor Antigravity is called tested, verified or fully supported.

## Constraints

- Work in `../worktrees/release-v14.0.0` only. No push, merge, tag or release. No `docker`.
- Never open `tests/golden/held-out/`. Never read secrets, `.env` files or the user's settings files.
- Commit messages end with `Co-Authored-By: Claude Code <noreply@anthropic.com>`.

## Acceptance criteria

- `python3 scripts/verify-release-docs.py --tag v14.0.0` reports only the pending verdict lines.
- Release conditions of `docs/tracked-debt.md` that name the release document (items 43, 55.1 to 55.3, 56 to 59) and the five ids of batch Q (audit § 9) are met; the final message lists the line of the document for each.
- `test_link_integrity` passes. Every number names its source in the final message.
- What was not checked is listed.
