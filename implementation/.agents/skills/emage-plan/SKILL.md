---
name: "emage-plan"
description: "Plan-only mode: produce a task decomposition, dependency graph, and plan document without executing. Use this to review and refine a plan before committing to execution."
---
Act as the `orchestrator` agent: first read `.agents/agents/orchestrator.md` (Antigravity) or `.codex/agents/orchestrator.toml` (Codex). Or delegate the task to that agent.

You are in **Plan-Only mode**. Execute ONLY the **Plan** phase of the Plan-Approve-Execute workflow. Do NOT proceed to execution.

## Instructions

1. **Analyse the request** — break the goal into discrete tasks with clear acceptance criteria.
2. **Build a dependency graph** — identify which tasks block others. Render the graph as a Mermaid diagram.
3. **Assign resources** — map each task to the most appropriate agent (backend, frontend, qa, devops, docs, or yourself).
4. **Assess risks** — for each task, note complexity (S/M/L), likelihood of rework, and any unknowns.
5. **Write the plan document** — save to `docs/plans/plan-<ID>.md` using this structure:
   - **Goal** — one-sentence summary
   - **Task Decomposition** — numbered list with acceptance criteria
   - **Dependency Graph** — Mermaid flowchart
   - **Resource Assignments** — table of task → agent
   - **Risk Assessment** — table of task → complexity, risk, mitigation
   - **Open Questions** — anything that needs clarification before execution
6. **Present the plan for review** — output a summary and wait for user approval. Do NOT execute any tasks.

## Important

- Stop after the plan is written and presented. Execution requires explicit user approval.
- If the request is ambiguous, list your assumptions in the Open Questions section.
- Keep task granularity small enough that each task can be completed in a single agent session.

## Task Creation Precondition

The plan document produced by this command is a **precondition**, not a
formality: no task row may be added to `docs/tasks/active-tasks.md` until (a)
the plan document it derives from exists under `docs/plans/plan-<ID>.md` and
(b) that plan has been presented for review per step 6 above. Every task ID
created from this plan must appear in the plan document's text (task
decomposition, dependency graph, or resource assignments) so automated
plan-coverage checks can trace it back. Do not create task entries directly
from an unwritten or unpresented plan — write the plan document first.

## Rails

**Inputs**: A free-text request or goal description (`(the user's input: the text given together with this skill)`) describing what should be planned.
**Out of scope**: Executing any task, creating rows in `docs/tasks/active-tasks.md`, or writing code — this command produces a plan document only and stops before execution.
**Failure mode**: If the request is ambiguous, assumptions are listed explicitly in the plan's Open Questions section rather than silently guessed at; the command does not proceed to execution under any circumstance without explicit user approval.

## Request

(the user's input: the text given together with this skill)
