# Dependent research stack

- **Trigger:** Executing an ordered dependency chain where each unit requires accepted upstream evidence (unlike independent lanes in [parallel autopilot](autopilot-parallel.md) or monitoring an active job in [run babysit](run-babysit.md)); specializes [autonomous run](autonomous-run.md).
- **Roles:** Master (chain order, invalidation tracking, promotion, acceptance); `code-worker` or `experiment-worker` (current unblocked unit); independent `code-reviewer`, `scope-reviewer`, and declared domain reviewers (`evaluation-reviewer`, `biology-reviewer`, `reproducibility-reviewer`).

1. Confirm the accepted dependency graph, per-unit verifiable states, promotion gates, budgets, and stop conditions.
2. Start unit `k` only after required upstream evidence and reviews are accepted; keep baseline sources immutable.
3. Keep commits, configs, artifacts, and result fingerprints aligned with the chain at every unit boundary.
4. Review each unit independently before promoting downstream work; Master accepts, revises, or rejects it.
5. Record each promoted state, fingerprint, and resume pointer in the plan/task board and decision log.
6. Stop at the next [reviewed experiment checkpoint](../references/research-checkpoints.md) or boundary and hand back the accepted chain, rejected branches, and first unresolved gate.

- **Failure / abort:** On unit failure or conflict, halt downstream dependent units immediately and never build on unaccepted state. If an upstream unit changes, mark only affected descendants stale, preserve rejected artifacts, and rerun/re-review from the earliest invalidated unit; retry only recoverable infra failures and escalate locked-protocol, objective, or authority changes.
- **Artifacts:** Ordered unit commits/diffs, per-unit evidence and fingerprints, invalidation list, reviewer reports, updated plan/task board, and decision log.
- **Exit:** `STACK_COMPLETE` | `PARTIAL_CHAIN` | `BLOCKED_AT_GATE` | `INVALIDATED_RERUN_REQUIRED` | `PAUSED_AT_BOUNDARY` | `INCONCLUSIVE`
