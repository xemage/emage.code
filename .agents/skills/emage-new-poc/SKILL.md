---
name: "emage-new-poc"
description: "Start a proof-of-concept project focused on hypothesis validation and rapid delivery."
---
Act as the `poc-orchestrator` agent: first read `.agents/agents/poc-orchestrator.md` (Antigravity) or `.codex/agents/poc-orchestrator.toml` (Codex). Or delegate the task to that agent.

I want to start a proof-of-concept project.

Read the `poc-guidelines` rule first (`poc-orchestrator` agent § Rule File names its path).

## Phase 0: Lightweight Plan

1. **Create a lightweight PoC plan** before execution:
   - **Hypothesis**: Restate the hypothesis clearly with measurable success criteria
   - **Validation path**: Define what evidence proves/disproves the hypothesis
   - **3-step plan**: (a) Feasibility check → (b) Core build → (c) Evaluate & demo
   - Write to `docs/plans/plan-<ID>.md`
   - Reference protocol: `poc-orchestrator` agent § Plan-Approve-Execute (PoC-Adapted) › PLAN PHASE (lightweight); hypothesis format: `poc-guidelines.md` § Hypothesis-First Validation
2. **Present the plan for approval** before proceeding

## Phase 1: Coordinate & Build

Please coordinate the PoC team and focus on:
3. Clarifying the hypothesis and success criteria
4. Running feasibility checks first
5. Building a lightweight dependency graph and lifecycle states
6. Running an Architecture Briefing before parallel work
7. Building only what is needed for validation
8. Enforcing task status callbacks for delegated streams
9. Running an Integration Checkpoint before final evaluation and demo

## Phase 2: Evaluate & Deliver

10. Preparing a stakeholder demo and evaluation report
11. **Capturing technical debt explicitly**:
    - Maintain a Technical Debt Scorecard: severity, effort, risk, owner
    - Write to `POC-DEBT-SCORECARD.md` in the PoC root, per `poc-guidelines.md` § Debt Scorecard
    - Flag any debt items that would block production adoption
12. Reporting blockers and escalations explicitly

## Phase 3: Governance

13. Use progressive context loading for delegations (hypothesis slice, dependency slice, artifact refs, blockers)
14. After each PoC gate, publish a compact checkpoint summary:
	- `[CHECKPOINT] id=<poc_gate> | done=[...] | in_flight=[...] | blocked=[...] | decisions=[...] | artifact_refs=[...] | next=[...]`
	- Write checkpoint per `AGENTS.md` § Checkpoint Protocol: store at `docs/checkpoints/checkpoint-<SEQ>-<phase>.md`, with `<phase>` naming the PoC gate
15. Keep to the timebox, and choose the model class by task tier (`model-routing-policy` rule)
16. Record the measured token use in each PoC checkpoint, or "not measured" (`AGENTS.md` § Token Governance)

## Rails

**Inputs**: A free-text hypothesis/PoC request (`(the user's input: the text given together with this skill)`).
**Out of scope**: Proceeding past Phase 0 (lightweight plan) before the user approves it; production-scale build-out.
**Failure mode**: If the feasibility check (Phase 1, step 4) finds a critical assumption fails, stops or reframes rather than continuing to build.

PoC request:

(the user's input: the text given together with this skill)
