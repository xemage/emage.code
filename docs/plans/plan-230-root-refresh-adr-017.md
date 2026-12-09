# plan-230 — Root refresh for ADR-017 (T960)

**Created:** 2026-12-09
**Based on:**
- `docs/plans/plan-229-release-acceptance-record-provenance.md` (Outcome; root drift of 7 paths declared by T958);
- `tests/_baselines/root-install-drift.json`.

**Scopes:** `T960`.

## User request (2026-12-09, verbatim)

> run the refresh now
> Then v45

This answers the orchestrator's question after plan-229, "Should I run the refresh now?". The second line is for the next plan (register v45).

## Task Decomposition

1. **T960** (orchestrator): run `bash scripts/install.sh --target <worktree> --platform all --projections-only` in a worktree from develop `0b8b7de0`, check that only the 7 declared paths change, empty the drift baseline with a dated comment, and check that `--print-drift` gives `[]`.

## Constraints

- Only the 7 declared root paths and the drift baseline change. The user's own uncommitted edits in the main checkout are not touched.

## Approval

- [ ] Approved by the user

## Outcome (2026-12-09)

**T960** (orchestrator): `install.sh --projections-only` exited 0 and changed exactly the 7 declared paths: `.claude/agents/release-manager.md`, `.claude/skills/validation-gates/SKILL.md`, `.cline/skills/validation-gates/SKILL.md`, `.github/agents/release-manager.agent.md`, `.github/skills/validation-gates/SKILL.md`, `.opencode/agents/release-manager.md` and `.opencode/skills/validation-gates/SKILL.md` (14 insertions, 10 deletions). The drift baseline is emptied, `--print-drift` gives `[]` in the worktree, and `test_root_install_parity` passes. The clean-worktree suite and the pipelines ran before the merge (see the MR).
