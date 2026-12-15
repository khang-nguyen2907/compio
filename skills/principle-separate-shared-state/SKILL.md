---
name: principle-separate-shared-state
description: Apply when workers, folds, seeds, runs, or reviewers may write the same branch, artifact, output path, or task state.
---

# Separate shared state

Give each actor an isolated worktree, output directory, run ID, or artifact section. Merge through one owner only after validation. Serialize access only when one shared writer is a true invariant.

