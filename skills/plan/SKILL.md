---
name: plan
description: Turn an approved spec into independently verifiable tasks, a dependency graph, and research checkpoints when results inform later choices.
---

# Plan

Start from an operator-approved [spec](../spec/SKILL.md). Reuse the active plan and task list. Default to `tasks/plan.md` for software or `research/PLAN.md` for research. Delegate needed discovery and any plan edits outside the Master's allowed paths. Preserve active and accepted entries when revising the plan.

Link the approved spec and state the mode, **software** or **research**. Give each task a stable ID, spec reference, expected output, dependencies, write scope, exact verification gate, independent reviewer (or operator-approved `NONE` rationale), and resource class (defaulting to `CPU` for ordinary software tasks). Split into independently testable outcomes. Keep shared interfaces or writes ordered where required. Use the [dispatch contract](../research-engineering-mode/references/task-contract.md) for execution details.

In research mode group one or more modules into a question-driven round with a frozen train and eval protocol, budget, and reviewed report task. Give the report a checkpoint ID and mark the tasks in later rounds as waiting for that checkpoint. Record the decision the report must inform. Use [research checkpoints](../research-engineering-mode/references/research-checkpoints.md) for the graph and bridge fields.

Present the plan and wait for operator approval before [building](../build/SKILL.md).
