---
name: cost-token-governance
description: Measure token use, choose the model class and avoid repeated context in multi-agent workflows.
maturity: experimental
---

## Purpose
Keep quality high and cost visible. This skill sets no budget: a limit is the user's decision for one plan (`AGENTS.md` § Token Governance).

## Measured Use
- Take the figures from the platform or from its session log, never from an estimate. An agent cannot count its own tokens.
- Name the unit. Cumulative input counts the whole context again on every turn, so it is many times larger than the context size. Cached input costs less than fresh input.
- If you can read the price, report cost: it is the one figure that adds up over models and cache states.

In a checkpoint, write one line:

```
[SPEND] phase=<phase> | measured=<value and unit> | source=<platform view or log> | limit=<value or none>
```

Without a measurement:

```
[SPEND] phase=<phase> | measured=not measured | limit=none
```

## When a Limit Is Reached
1. Stop and write a checkpoint.
2. Tell the user what is done, what is open and what was measured.
3. Let the user decide: raise the limit, cut scope, or stop. Do not drop a test, a review or a security check to stay below a limit.

## What Drives Cost
Long runs cost more than long instructions, because every turn sends the whole context again.
- Split work so that one agent run has one small result.
- Send a path and a section name instead of the text.
- Run several independent commands in one call.
- Cut long command output before it enters the context.

## Model Class
Choose it by task tier, in the `model-routing-policy` rule.
