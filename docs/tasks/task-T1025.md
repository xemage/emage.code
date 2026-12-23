# T1025 — Keep a stricter GitLab permission mode when the installer runs again

**ID:** T1025
**Owner:** orchestrator
**Status:** done
**Priority:** P0
**Tier:** standard
**Depends on:** T1014
**Affects:** —
**Created:** 2026-12-23
**Based on:** `docs/plans/plan-241-release-v14.md` (Addendum 2); `docs/artifacts/release-next-audit-v3.md` (TL-T1014-01)

## Objective

A user who sets the GitLab server to `readonly` keeps that setting when `install.sh` runs again, and sees it in the output.

## Cause

`scripts/merge-mcp-json.py` lets the generated value win for every key that both files hold. The generated entry holds `GITLAB_PERMISSION_MODE=modify`, so a user's `readonly` became `modify`, with exit code 0 and no message. Reproduced on 2026-12-23 with `--update` in five sample projects (Claude Code, GitHub Copilot, Opencode, Cline, Antigravity). The merge is the same in every install mode. v14.0.0 makes this matter more: the server 3.1.2 refuses the old `GITLAB_READ_ONLY_MODE`, and `implementation/PREREQUISITES.md` sends its users to `GITLAB_PERMISSION_MODE=readonly`.

## What to do

1. `scripts/merge-mcp-json.py`: keep the user's value when it is stricter than the generated one (`readonly`, then `modify`, then `full`; the server compares the exact strings, `build/config.js:56-60` of 3.1.2). Replace every other value. Name the key in both cases, never the value.
2. Tests over each shipped JSON config.
3. `implementation/PREREQUISITES.md`, `docs/wiki/mcp-servers.md` and `docs/wiki/quick-start.md`: how to make the server read-only, what a run keeps, and the extra step on Codex, where the generated block is replaced as its comment says.

## Not in scope

Other generated values that a user might tighten, such as the arguments of the `playwright` entry: `args` are replaced by design, and the guides say to use an own entry under another name.

## Acceptance criteria

- The reproduction keeps `readonly` on the five platforms with `--update`, `--projections-only` and a plain install, and prints the note.
- `full`, an empty value, another spelling and a placeholder become `modify`, with a note.
- The Security Engineer reviews it (T1024) before the merge.
