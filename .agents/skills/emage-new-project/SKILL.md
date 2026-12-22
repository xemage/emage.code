---
name: "emage-new-project"
description: "Start a new software project from an idea. Triggers the full orchestration workflow: planning, architecture, setup, development, testing, and deployment."
---
Act as the `orchestrator` agent: first read `.agents/agents/orchestrator.md` (Antigravity) or `.codex/agents/orchestrator.toml` (Codex). Or delegate the task to that agent.

I have a new project idea. Please orchestrate the full team to turn this into a real software product:

## Phase 1: Plan-Approve-Execute

1. **Create a plan document** with task decomposition and dependency graph
   - Write the plan to `docs/plans/plan-<ID>.md`, with `<ID>` as the `plan-approve-execute` skill § File Location defines it
   - Include: objective, scope, task DAG (Mermaid), risk assessment, estimated phases
   - Reference protocol: `plan-approve-execute` skill § The Three Phases › Phase 1: Plan (Plan Document Format)
2. **Present the plan for my approval before executing**
   - Show the plan summary, task count, estimated phases, and identified risks
   - Wait for explicit approval (`APPROVED`, `APPROVED_WITH_CHANGES`, or `REJECTED`)
   - Do NOT proceed to execution until approval is received

## Phase 2: Requirements & Architecture

3. Analyze the idea and ask any clarifying questions
4. Have the Product Owner create requirements and user stories
5. Have the Solution Architect design the system
6. Have the Scrum Master plan sprints

## Phase 3: Setup & Execution

7. Set up the project with DevOps
8. Run an Architecture Briefing before parallel development
9. Coordinate development, testing, and deployment
10. Enforce task status callbacks for all delegated work
11. Run an Integration Checkpoint before QA execution

## Phase 4: Reporting & Governance

12. Report blockers and escalations explicitly
13. Use progressive context loading for delegations (only objective, dependency slice, artifact refs, blockers)
14. After each phase, publish a compact checkpoint summary:
	- `[CHECKPOINT] id=<phase_or_gate> | done=[...] | in_flight=[...] | blocked=[...] | decisions=[...] | artifact_refs=[...] | next=[...]`
	- Write checkpoint per `AGENTS.md` § Checkpoint Protocol: store at `docs/checkpoints/checkpoint-<SEQ>-<phase>.md`, with `<phase>` naming the phase
15. Choose the model class by task tier (`model-routing-policy` rule) and refer to documents instead of repeating them
16. Record the measured token use in each phase checkpoint, or "not measured" (`AGENTS.md` § Token Governance)

## Phase 5: Validation & Artifacts

17. Run validation gates before phase transitions (reference: `validation-gates` skill § Gate Types and § Verdict Format)
18. Produce versioned artifacts for all deliverables:
    - Format: `<artifact-name>-v<N>.md`, per `AGENTS.md` § Artifact Versioning
    - Store in `docs/artifacts/`
    - Include artifact manifest in checkpoint summaries
19. Build an initial task dependency graph with lifecycle states
    - Track states: `pending → in_progress → blocked → in_review → done | cancelled`
    - The state is spelled `in_review`, NOT `review`.
    - Write active tasks to `docs/tasks/active-tasks.md`

## Rails

**Inputs**: A free-text project idea (`(the user's input: the text given together with this skill)`).
**Out of scope**: Proceeding to execution before the Phase 1 plan is presented and explicitly approved (`APPROVED`/`APPROVED_WITH_CHANGES`/`REJECTED`).
**Failure mode**: If validation gates fail at any phase transition, blocks progression to the next phase rather than continuing silently.

Here's my idea:

(the user's input: the text given together with this skill)
