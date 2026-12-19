---
name: build
description: Run an approved spec-driven plan through delegated implementation and independent review, stopping research after its next reviewed experiment report.
---

# Build

Use the [Master workflow](../research-engineering-mode/SKILL.md). Require an approved [spec](../spec/SKILL.md) and [plan](../plan/SKILL.md). If either is missing, report the gap and stop. Use the plan's mode and any scope the operator requested.

Dispatch ready independent tasks before waiting. Use the original task ID and gate. Review candidates, delegate corrections within scope, and accept verified results. Reconcile existing attempts before resuming. Continue eligible work when a separate assignment is blocked.

- **Software.** Run the approved graph to completion and report accepted work and blockers. Escalate decisions outside the approved plan.
- **Research.** Run the current approved round through build, train, eval, and review. Report results against baseline, execution validity, uncertainty, and the next decision. Stop at the checkpoint for discussion even when the plan already lists later rounds. Apply [research checkpoint and amendment rules](../research-engineering-mode/references/research-checkpoints.md) before any later round.
