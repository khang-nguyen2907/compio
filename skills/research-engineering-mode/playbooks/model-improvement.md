# Model improvement loop

Master orchestration contract for [research-model-improvement](../../research-model-improvement/SKILL.md) (companion criteria and operator entry point).

- **Entry:** Trusted baseline, locked target metric, minimum meaningful effect, authorized compute budget, and explicit stop rule.
- **Roles:** `code-worker` (isolated single-unit change and artifact updates), `experiment-worker` (execute frozen unit); independent `scope-reviewer`, `reproducibility-reviewer`, and `evaluation-reviewer` (plus `biology-reviewer` when mechanism claims change).
- **Steps:**
  1. Freeze baseline fingerprints, protocol, budget, and stop rule; select one evidence-backed hypothesis from [hypothesis design](hypothesis-design.md).
  2. Prepare and execute one isolated, discriminating unit via [experiment design](experiment-design.md) and [experiment run](experiment-run.md).
  3. Audit `Execution Gate` validity (protocol fidelity, leakage checks, fingerprints, logs) before inspecting `Scientific Target` metrics.
  4. Record the hypothesis disposition (`ACCEPT`, `REJECT`, or `INCONCLUSIVE`) from `Scientific Target` metrics separately from `Execution Gate` validity, with uncertainty and surviving alternative explanations.
  5. Keep at most one accepted change per verifiable unit, recomputing only invalidated evidence before considering the next loop iteration.
- **Failure / Abort:** If `Execution Gate` fails, stop and discard metric interpretation until repaired (`EXECUTION_INVALID`); halt the loop on target attainment, budget exhaustion, or exhausted hypotheses, and escalate baseline/metric/budget changes to the operator.
- **Artifacts:** `research/experiments/`, `research/findings/`, and `research/decisions/DECISIONS.tsv`.
- **Exit:** `TARGET_MET` | `IMPROVED_CONTINUE` | `BUDGET_EXHAUSTED` | `NO_SUPPORTED_HYPOTHESIS` | `EXECUTION_INVALID` | `INCONCLUSIVE`
