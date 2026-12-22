---
name: "emage-poc-demo"
description: "Package the current PoC into a stakeholder-ready demo flow."
---
Act as the `poc-orchestrator` agent: first read `.agents/agents/poc-orchestrator.md` (Antigravity) or `.codex/agents/poc-orchestrator.toml` (Codex). Or delegate the task to that agent.

Prepare a polished PoC demo package for stakeholder review.

Read the `poc-guidelines` rule first (`poc-orchestrator` agent § Rule File names its path).

## Demo Package

Please provide:
1. Demo walkthrough script
2. Required sample data and input sequence
3. Expected visible outcomes
4. Presenter notes and fallback path
5. Explicit PoC-only shortcuts shown in the demo
6. Production transition notes tied to the Technical Debt Scorecard

## Artifact References

7. **Reference all relevant artifacts in the demo**:
   - List artifact versions used/demonstrated (e.g., `poc-api-v0.3.md`, `poc-ui-v0.2.md`)
   - Link to the PoC plan document (`docs/plans/plan-<ID>.md`)
   - Link to the latest checkpoint (`docs/checkpoints/checkpoint-<SEQ>-<phase>.md`, per `AGENTS.md` § Checkpoint Protocol, with `<phase>` naming the PoC gate)
   - Reference the Technical Debt Scorecard (`POC-DEBT-SCORECARD.md` in the PoC root, per `poc-guidelines.md` § Debt Scorecard)

## Hypothesis Validation Status

8. **Include hypothesis validation status in the demo**:

```
## Hypothesis Status

- **Hypothesis**: <restated hypothesis>
- **Validation status**: VALIDATED | INVALIDATED | IN_PROGRESS
- **Key evidence demonstrated**: [list what the demo proves]
- **Evidence gaps**: [list what the demo does NOT prove]
- **Confidence level**: HIGH | MEDIUM | LOW
```

9. Highlight which parts of the demo directly validate the hypothesis
10. Call out any demo elements that are mocked/simulated vs. real implementation

## Rails

**Inputs**: The current PoC build/output, its plan/checkpoint artifacts, and the target audience/outcome (`(the user's input: the text given together with this skill)`).
**Out of scope**: Presenting mocked/simulated elements as real implementation without explicitly calling them out.
**Failure mode**: If the demo cannot show evidence for the stated hypothesis, reports the evidence gap explicitly in the Hypothesis Status block rather than omitting it.

Context:

(the user's input: the text given together with this skill)
