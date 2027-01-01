# Active Tasks

| ID | Title | Owner | Status | Priority | Depends on | Last update |
|----|-------|-------|--------|----------|-----------|-------------|
| T1035 | A permission check for a fine-grained GitLab token | devops-engineer | in_progress | P0 | — | 2027-01-01 |
| T1036 | Steps to isolate the GitLab server | devops-engineer | pending | P0 | — | 2027-01-01 |
| T1037 | The guide for the narrower token and the isolation | technical-writer | pending | P1 | T1035, T1036 | 2027-01-01 |
| T1038 | Code review and security review of T1035 to T1037 | tech-lead | pending | P1 | T1035 | 2027-01-01 |
| T1039 | The review of SEC-T660-01 and SEC-T665-01 | security-engineer | pending | P1 | T1037, T1038 | 2027-01-01 |

> **Active rows (`plan-123`, post-release follow-ups after v8.0.0; approved by the user on 2026-10-16).** T662, T678 and T679 (Cursor removal in three steps under the accepted ADR-010), T663 (Opencode per-agent denies), T665 (GitLab token scope: implementation of the accepted design), T666 and T667 (named GitLab tool sets), T668 to T670 (golden realignment B under grant G-2, evaluator baseline v22, promote `orchestrator`; baseline v22 approved by the user on 2026-10-16), T672 to T677 (themed debt tasks from the tracked-debt register) (themed debt tasks). Baseline v21 until T669; root drift 0.

> Status values: `pending` · `in_progress` · `blocked` · `in_review` · `done` · `cancelled`
> Priority values: `P0` (critical path) · `P1` (important) · `P2` (nice-to-have)
> Owners are agent names from `knowledge/agents/`.

> `docs/tasks/completed-tasks.md` is the full archive of finished tasks, `docs/checkpoints/` holds the phase-boundary summaries, and the pre-2026-10-09 notes that used to sit here are kept verbatim in `docs/tasks/ledger-notes-archive.md`. A short table means little is currently in flight.


Per-task briefs live alongside this file as `task-T001.md`, `task-T002.md`, …
