# Run babysit

1. Load the accepted run manifest, protocol, expected outputs, budget, and recovery policy.
2. Observe meaningful state changes, not a fixed stream of status messages.
3. Retry only declared transient failures and preserve failed artifacts.
4. Detect stale, duplicated, partial, invalid, or over-budget units.
5. Never change metrics, splits, seeds, controls, or checkpoints to make a run pass.
6. Notify the operator only on completion, failure, required authority, or a decision-relevant change.

