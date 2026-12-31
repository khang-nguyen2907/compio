# Pause safely

- **Trigger:** Stopping work for context/quota/time limits, operator hold, or Master provider handoff while edits or jobs may be in flight; complements [session pickup](session-pickup.md).
- **Roles:** Master (halts dispatch, labels state, writes `HANDOFF.md` and pickup prompt); active `code-worker` or `experiment-worker` (finishes safe atomic unit or runs declared termination/checkpoint flush).

1. Stop dispatching new work and freeze the current task board; start no speculative edits or new runs.
2. Let safe atomic units finish, or terminate in-flight units only through their declared checkpoint or recovery path.
3. Preserve code, configs, logs, predictions, checkpoints, and partial outputs with explicit status labels (`accepted | candidate | partial | failed | stale`).
4. Verify immutable baseline sources and accepted artifacts remain intact; collect live `git branch --show-current`, `git rev-parse --short HEAD`, `git status --short`, and active job IDs (`compio status --summary` only if `.compio/` exists).
5. Update task state, decision log, invalidated evidence, blockers, and exact resume command or verify gate.
6. Run [handoff](../../handoff/SKILL.md) to archive prior state progressively in `handoffs/INDEX.tsv` + `handoffs/*.md`, write fresh `HANDOFF.md`, and return a 1-line pickup prompt.

- **Failure / abort:** If a job will not stop cleanly or a dirty worktree has unknown ownership, never discard, reset, or drop files — record the exact job ID/PID, dirty paths, and risk in `HANDOFF.md` and stop for operator intervention.
- **Artifacts:** Fresh `HANDOFF.md` (`<= 80` lines), optional appended `handoffs/INDEX.tsv` and archive file, labeled partial outputs, and updated task/decision logs.
- **Exit:** `PAUSED_CLEANLY` | `PAUSED_WITH_DIRTY_STATE` | `JOBS_STILL_RUNNING` | `BLOCKED_ON_TERMINATION`
