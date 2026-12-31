# T1017 — Release branch and version markers v14.0.0

**ID:** T1017
**Owner:** release-manager
**Status:** done
**Priority:** P0
**Tier:** standard
**Depends on:** T1014, T1015, T1023, T1024, T1025
**Affects:** —
**Created:** 2026-12-22
**Completed:** 2026-12-23
**Based on:** `docs/plans/plan-241-release-v14.md` (Addenda 1 and 2); `docs/artifacts/release-next-audit-v3.md` § 12

## Objective

`release/v14.0.0` exists on top of `develop` after the first merge request of plan-241, and every living version marker names v14.0.0.

## What to do

The orchestrator creates the branch and its worktree `../worktrees/release-v14.0.0`. Change the nine markers in five files that § 12 of the audit lists: `README.md`, `docs/wiki/README.md`, `docs/wiki/home.md`, `docs/wiki/implementation-guide.md` and `implementation/README.md`. Look for further statements that call v13.0.0 the current or latest release, or that describe Codex and Antigravity as unreleased. Leave history as it is.

## Acceptance criteria

- `python3 scripts/check-version-consistency.py` passes and names v14.0.0.
- `node implementation/scripts/sync.mjs --root implementation --check`, `python3 implementation/scripts/generate-registry.py --check` and `test_link_integrity` pass.
- One commit, `chore(release): version markers v14.0.0 (T1017)`. No push, merge, tag or release.
