# Autonomous research run

1. Require an accepted objective, task graph, authority boundary, budget, stop conditions, and decision log.
2. Dispatch independent ready tasks in parallel without shared writes.
3. Drain worker and reviewer results. The Master accepts, revises, or rejects each unit.
4. Retry only recoverable execution failures. Do not reinterpret failed scientific gates.
5. Log consequential choices and every deviation from the accepted plan.
6. Stop for authority, scientific-objective, locked-protocol, material-budget, external-action, or irreversible boundaries.
7. Finish with current state, accepted evidence, failed or inconclusive work, decisions, blockers, and exact resume point.

For spec-driven research, stop at the next [reviewed experiment checkpoint](../references/research-checkpoints.md) before starting a later round.

