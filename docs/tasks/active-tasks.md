# Active Tasks

| ID | Title | Owner | Status | Priority | Depends on | Last update |
|----|-------|-------|--------|----------|-----------|-------------|
| T1019 | QA gate v14.0.0 | qa-engineer | in_progress | P0 | T1018 | 2026-12-23 |
| T1021 | Security gate v14.0.0 | security-engineer | in_progress | P0 | T1018 | 2026-12-23 |
| T1022 | Release verdict v14.0.0 | release-manager | in_progress | P0 | T1019, T1020, T1021, T1026, T1027 | 2026-12-24 |
| T1026 | The installer keeps what a project has in `docs/`, and saves an own `AGENTS.md` or `CLAUDE.md` | orchestrator | in_review | P0 | T1020 | 2026-12-24 |
| T1027 | The corrections of the gates in the guides outside the release document | orchestrator | in_review | P0 | T1026 | 2026-12-24 |

> **Active rows (`plan-123`, post-release follow-ups after v8.0.0; approved by the user on 2026-10-16).** T662, T678 and T679 (Cursor removal in three steps under the accepted ADR-010), T663 (Opencode per-agent denies), T665 (GitLab token scope: implementation of the accepted design), T666 and T667 (named GitLab tool sets), T668 to T670 (golden realignment B under grant G-2, evaluator baseline v22, promote `orchestrator`; baseline v22 approved by the user on 2026-10-16), T672 to T677 (themed debt tasks from the tracked-debt register) (themed debt tasks). Baseline v21 until T669; root drift 0.

> Status values: `pending` · `in_progress` · `blocked` · `in_review` · `done` · `cancelled`
> Priority values: `P0` (critical path) · `P1` (important) · `P2` (nice-to-have)
> Owners are agent names from `knowledge/agents/`.

> `docs/tasks/completed-tasks.md` is the full archive of finished tasks, `docs/checkpoints/` holds the phase-boundary summaries, and the pre-2026-10-09 notes that used to sit here are kept verbatim in `docs/tasks/ledger-notes-archive.md`. A short table means little is currently in flight.


Per-task briefs live alongside this file as `task-T001.md`, `task-T002.md`, …
