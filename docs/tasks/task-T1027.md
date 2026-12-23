# T1027 — The corrections of the gates in the guides outside the release document

**ID:** T1027
**Owner:** orchestrator
**Status:** in_review
**Priority:** P0
**Tier:** standard
**Depends on:** T1026
**Affects:** —
**Created:** 2026-12-23
**Based on:** `docs/plans/plan-241-release-v14.md` (Addendum 7); `docs/artifacts/qa-gate-release-v14-v1.md`; `docs/artifacts/tech-lead-release-v14-v1.md`

## Objective

The guides say the same as the corrected release document and the corrected installer.

## What to do

| File | Change | From |
|---|---|---|
| `README.md`, `docs/wiki/quick-start.md`, `implementation-guide.md`, `cline-setup.md`, `codex-setup.md`, `antigravity-setup.md` | `git clone --branch main`: the default branch is `develop`, and `main` holds the last release | QA-T1019-04 |
| `docs/releases/_template.md` | `git clone --branch <version>`, for the documents of later releases | QA-T1019-04 |
| `docs/wiki/codex-setup.md`, `antigravity-setup.md` | How to add the assistant to a project that already has emage.code | QA-T1019-01 |
| `docs/wiki/quick-start.md`, `README.md` | What an install without `--update` keeps, and the copies of `AGENTS.md` and `CLAUDE.md` | QA-T1019-01, -05 |
| `implementation/PREREQUISITES.md` | `GITLAB_ALLOWED_GROUPS` has no replacement in our entry; the browser takes about 720 MB | QA-T1019-03, -07 |
| `docs/wiki/mcp-servers.md` | An own entry gets no more updates; the versions to use for a removed server that the user keeps | TL-T1020-03, T1021 |
| `README.md`, `docs/wiki/quick-start.md`, `docs/wiki/commands-and-skills-overview.md` | The three old texts of its table | TL-T1020-14 |
| `docs/tracked-debt.md` | A new row for QA-T1019-08 | QA, C4 |

## Constraints

- No change of a derived platform folder and none of a published release document.
- No change of the installer; that is T1026.

## Outputs

One commit on `release/v14.0.0`. The tech lead and the security gate read it with the first commit of T1022.

## Acceptance criteria

- Every row of the table is done, and no living guide still has a clone command that gives the development version.
- `test_link_integrity`, `test_mcp_package_pins`, `test_gitlab_token_handling` and the other tests that read these files pass; `sync.mjs --check`, `generate-registry.py --check` and `validate-tasks.py` pass.
