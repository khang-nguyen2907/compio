# Parallel research autopilot

- **Trigger:** Executing multiple independent ready tasks concurrently with disjoint write scopes and outputs (unlike a dependent chain in [stack autopilot](autopilot-stack.md) or monitoring an active job in [run babysit](run-babysit.md)); specializes [autonomous run](autonomous-run.md).
- **Roles:** Master (dispatch, integration, acceptance); one `code-worker` or `experiment-worker` per lane; independent `code-reviewer`, `scope-reviewer`, and declared domain reviewers (`evaluation-reviewer`, `biology-reviewer`, `reproducibility-reviewer`).

1. Confirm an accepted plan with disjoint write scopes, per-lane outputs, verification gates, budgets, and stop conditions.
2. Dispatch all ready independent lanes concurrently before waiting; assign one worker owner per lane and keep Master as sole integration owner.
3. Drain candidate packages and check that artifacts and test results match each lane's current code, config, and input fingerprints.
4. Dispatch required independent reviewers per lane; Master accepts, revises, or rejects each lane (workers cannot self-accept).
5. Integrate accepted lanes one by one through declared integration gates; re-run affected integration checks after each merge.
6. Record accepted, rejected, and deferred lanes plus deviations in the plan/task board and decision log.

- **Failure / abort:** Quarantine a failing lane without blocking valid independent lanes. On merge or interface conflict, stop integrating the conflicting lane, preserve its diff and artifacts, and route for revision or escalation; retry only recoverable infra failures, never alter locked protocols, metrics, or gates, and stop at authority, budget, external-action, or [checkpoint](../references/research-checkpoints.md) boundaries.
- **Artifacts:** Per-lane candidate diffs/outputs and fingerprints, reviewer reports, integration-gate logs, updated task board, and decision log.
- **Exit:** `WAVE_INTEGRATED` | `PARTIAL_WAVE` | `INTEGRATION_BLOCKED` | `PAUSED_AT_BOUNDARY` | `INCONCLUSIVE`
