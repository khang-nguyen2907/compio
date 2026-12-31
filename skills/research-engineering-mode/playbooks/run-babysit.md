# Run babysit

- **Trigger:** Supervising already-dispatched long-running local or remote jobs for liveness, transient retries, and gate integrity (unlike planning/merging independent lanes in [parallel autopilot](autopilot-parallel.md) or advancing dependent units in [stack autopilot](autopilot-stack.md)); specializes [autonomous run](autonomous-run.md).
- **Roles:** Master (manifest check, retry authorization, escalation, final status); `experiment-worker` (runs/restarts frozen units); `code-worker` (infra/log diagnostics only without changing frozen protocol); `reproducibility-reviewer` or `evaluation-reviewer` (post-run audit when complete or disputed).

1. Load the accepted run manifest, frozen protocol, expected outputs, fingerprints, resource budget, and declared retry policy.
2. Observe meaningful state transitions (start, checkpoint, completion, failure, stall, budget threshold) rather than polling noise.
3. Check active outputs against expected schemas/shapes to catch stale, duplicated, partial, corrupt, or over-budget units.
4. Retry only explicitly declared transient infrastructure failures (e.g., node preemption or transient network/I/O error) within retry and budget caps, preserving every failed attempt's logs and artifacts.
5. Notify Master/operator only on completion, fatal failure, exhausted retries, budget breach, authority boundary, or a decision-relevant change.
6. Record attempt IDs, recovery actions, final fingerprints, and output status labels in the run log and decision log.

- **Failure / abort:** Separate recoverable infra faults (bounded retry allowed) from scientific, data, integrity, or gate failures (stop immediately, no retry). Never change metrics, splits, seeds, controls, hyperparameters, or checkpoint rules to make a run pass; preserve partial artifacts and route non-transient failures to defect diagnosis or operator review.
- **Artifacts:** Run manifest, labeled per-attempt logs/configs/checkpoints (`accepted | partial | failed | stale`), resource summary, and decision-log entry.
- **Exit:** `RUN_COMPLETED` | `RETRY_EXHAUSTED` | `FAILED_SCIENTIFIC_OR_GATE` | `OVER_BUDGET` | `ABORTED_BY_OPERATOR` | `INCONCLUSIVE`
