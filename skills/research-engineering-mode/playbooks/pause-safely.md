# Pause safely

1. Stop dispatching new work.
2. Let safe atomic units finish or terminate them through their declared recovery path.
3. Preserve code, configs, logs, predictions, checkpoints, and partial outputs with status labels.
4. Update task state, decision log, invalidated evidence, blockers, and exact resume command or action.
5. Verify that immutable baseline and accepted artifacts remain intact.
6. Run [handoff](../../handoff/SKILL.md) to write the rolling `HANDOFF.md` snapshot and archive prior state in `handoffs/INDEX.tsv` + `handoffs/*.md`, then return a compact pickup brief.

