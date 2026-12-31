# Research workspace cleanup

- **Trigger:** Removing stale worktrees, merged/abandoned branches, caches, scratch outputs, or superseded partial runs after completion or under disk pressure.
- **Roles:** Master (reviews inventory, enforces safety/confirmation gate, records removals); `code-worker` (performs read-only inventory, deletes only approved items, verifies links afterward); `scope-reviewer` (optional for multi-artifact or result-adjacent cleanups).

1. Inventory worktrees, branches (merged vs unmerged), git stashes, environments, caches, checkpoints, raw predictions, scratch files, and partial runs with sizes and status.
2. Resolve ownership, task state, manifest/decision links, reproducibility dependencies, and recoverability before proposing any removal.
3. Separate clearly merged/regenerable items from protected assets (immutable baselines, accepted/published artifacts, manifests, active runs, unmerged branches, stashes, and unique checkpoints).
4. **Safety & confirmation gate:** present the exact deletion list with sizes and recoverability, and obtain explicit operator confirmation before deleting any unmerged branch, stash, experiment checkpoint, raw output, or artifact not unambiguously regenerable.
5. Delete only approved items using safe checks (prefer `git branch -d`; never `-D` or destructive stash/checkpoint removal without explicit confirmation), leaving active jobs and `.git` history intact.
6. Verify active worktrees, task/decision links, manifests, and baseline fingerprints still resolve; report every removed item and whether it is recoverable.

- **Failure / abort:** If ownership, merge status, reference links, or recoverability is uncertain — or operator confirmation is missing — retain the item untouched (`RETAINED_PENDING_CONFIRMATION`). If post-cleanup checks expose a broken link or missing artifact, halt immediately, restore if recoverable, and escalate.
- **Artifacts:** Pre-cleanup inventory, operator-approved deletion list, post-cleanup integrity/link check output, and removal/recoverability report.
- **Exit:** `CLEANED_VERIFIED` | `PARTIAL_CLEANUP` | `RETAINED_PENDING_CONFIRMATION` | `ABORTED_SAFETY_HOLD` | `INTEGRITY_ERROR`
