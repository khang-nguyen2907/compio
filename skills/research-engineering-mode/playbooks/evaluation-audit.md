# Evaluation audit

1. State the scientific decision and target population.
2. Lock the split, statistical unit, metrics, aggregation, checkpoint rule, and threshold rule.
3. Verify metric code on independent fixtures.
4. Audit leakage, subgroup behavior, prevalence, calibration, repeats, and uncertainty.
5. Compare the metric with the claim it is used to support.
6. Record what the number could measure instead.
7. Update `EVAL.md` with pass, fail, and inconclusive interpretation.

Exit with `EVALUATION_VALID`, `EVALUATION_MISALIGNED`, or `EVALUATION_INCOMPLETE`.

