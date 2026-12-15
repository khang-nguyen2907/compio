# Reproduction

1. Start only from `READY_FOR_REPRODUCTION` or record the accepted risk.
2. Freeze the paper target, dataset, preprocessing, split, architecture, objective, training budget, checkpoint rule, metric, and tolerance.
3. Implement independently from the reproduction specification. Use original code only through declared compatibility checks.
4. Verify deterministic components with small fixtures and one integrated smoke.
5. Review code, scope, biology, evaluation, and reproducibility before the full run.
6. Run the accepted protocol with recorded fingerprints and per-run outputs.
7. Compare reported and local results with uncertainty and known deviations.
8. Update `REPRODUCTION.md` and error-analysis targets.

Exit with `REPRODUCED_WITHIN_TOLERANCE`, `PARTIALLY_REPRODUCED`, `NOT_REPRODUCED`, or `INCONCLUSIVE`.

