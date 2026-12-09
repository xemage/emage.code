# T973 — Grade the T963 findings F-1 to F-3 before the v12.1.0 release branch

**ID:** T973
**Owner:** security-engineer
**Status:** done
**Priority:** P0
**Tier:** judgment
**Depends on:** T963
**Affects:** —
**Created:** 2026-12-09
**Completed:** 2026-12-09
**Based on:**
- `docs/plans/plan-232-next-release.md` (Addendum 4)
- `docs/artifacts/mcp-pin-audit-next-v2.md` (§ 3.1, § 7.1, § 7.2)
- The user's words of 2026-12-09, verbatim: "release preparation go", "Approve (Recommended)", "v12.1.0, MINOR (Recommended)"

## 1. What and why

Grade T963's findings F-1 (`@zereight/mcp-gitlab@2.2.5`, GHSA-5xhm-p3jx-2fmc), F-2 (Node 24.22.3 in the CI images; Node 24.24.0 fixes four vendor-HIGH CVEs) and F-3 (OpenSSL 3.5.9 in the pinned images) on the `SECURITY:*` scale, against how this repository and its targets use each component. A HIGH or CRITICAL blocks the release (ADR-011); the grade decides whether a fix comes before the release branch.

## 2. Output

The artifact text for `docs/artifacts/security-review-t973-t963-findings-v1.md`, between `=====BEGIN ARTIFACT=====` and `=====END ARTIFACT=====` in the final report. Read-only.

## 3. Constraints

- No shell, no write; read-only review. `grep_content` with `root_dir` in the main checkout.
- Never open `tests/golden/held-out/`.
- Never read secrets, token files, `.env*`, or the user's `.claude/settings*.json` and `.vscode/*.json`.
- Token budget: 60k.

## 4. Acceptance criteria

- Each of F-1 to F-3 has an id (`SEC-T973-NN`), a grade, an OWASP category, the reasoning against this repository's use with cited lines, and a recommended route (release blocker, fix in this release, or tracked LOW).
- Each CVE in F-2 that Node rates high is assessed separately against what the CI jobs run.

## 5. Blocker protocol

Report each blocker with its type and severity.
