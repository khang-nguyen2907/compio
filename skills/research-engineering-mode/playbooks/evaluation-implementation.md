# Evaluation implementation

**Trigger:** Implementing or updating scoring, alignment, statistical aggregation, uncertainty estimation, subgroup reporting, or threshold evaluation code from a locked evaluation contract.
**Roles:** `code-explorer` traces prediction-to-label alignment and existing evaluators (read-only); `data-worker` audits evaluation split/group keys when needed (read-only); `code-worker` implements evaluator code and fixtures; `evaluation-reviewer`, `reproducibility-reviewer`, and `code-reviewer` verify metric correctness before scientific use.

1. Start from the locked evaluation contract (metrics, thresholds, aggregation unit, uncertainty method, and claim boundary).
2. Implement explicit sample/entity alignment, score direction/semantics, aggregation, uncertainty intervals, subgroup handling, and reporting output.
3. Verify every metric against independently derived hand-calculated or reference fixtures—never circularly against the same helper.
4. Test statistical-unit grouping, missing or empty groups, score ties, degenerate/single-class slices, NaNs, and exact threshold boundaries.
5. Run one small representative prediction artifact through the full evaluation and reporting path (`T3`).
6. Obtain `evaluation-reviewer`, `reproducibility-reviewer`, and `code-reviewer` approval before any scientific decision uses this evaluator.

**Failure / Escalate:** Stop and escalate to Master if metric definitions, tie-breaking, unit grouping, or missing-group rules are unspecified, or if alignment mismatches predictions/labels; never change locked thresholds, metrics, or splits to force a pass.
**Artifacts:** Evaluator module, independent reference fixtures, edge-case tests, smoke output artifact, and review verdicts.

Exit: `EVAL_VERIFIED` | `REVISED` | `SPECIFICATION_INCOMPLETE` | `BLOCKED` | `INCONCLUSIVE`
