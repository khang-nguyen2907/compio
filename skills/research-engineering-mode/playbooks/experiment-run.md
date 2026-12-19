# Experiment run

1. Require an accepted and frozen experiment specification. Use [protocol before results](../principles/protocol-before-results.md) if a proposed adjustment changes a locked choice.
2. Fingerprint code, data, config, environment, seeds, checkpoints, and output location.
3. Run each fold, seed, or condition in isolated units. Use [idempotent operations](../principles/idempotent-operations.md) when restarting or resuming a unit.
4. Monitor validity signals and resource bounds. Do not change the protocol mid-run.
5. Preserve raw predictions and per-run metrics before aggregation.
6. Audit execution validity, then aggregate with the declared uncertainty method.
7. Report baseline, candidate, signed difference, uncertainty, repetition unit, threshold, and gate outcome. Use [explain the number](../principles/explain-the-number.md) for the reporting contract.
8. Update the experiment artifact and invalidate dependent evidence when required.

