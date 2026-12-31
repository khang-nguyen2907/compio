# Experiment design

Master orchestration contract for [research-experiment-design](../../research-experiment-design/SKILL.md) (companion criteria and operator entry point); emits frozen specs without dispatching execution.

- **Entry:** Accepted hypothesis from [hypothesis design](hypothesis-design.md) (or locked baseline comparison) with decision question and falsifying observation.
- **Roles:** `code-worker` (draft protocol, cost estimate, and task specs), `data-worker` (split/unit checks, read-only); independent `scope-reviewer`, `biology-reviewer`, `evaluation-reviewer`, `reproducibility-reviewer`, and `novelty-reviewer` (novelty-bearing ideas).
- **Steps:**
  1. Lock dataset, split, statistical unit, baseline, intervention, primary metric, minimum meaningful effect, uncertainty, repetitions, and checkpoint rule.
  2. Add negative, positive, ablation, and shortcut controls targeting credible alternative explanations; estimate CPU, GPU, time, storage, and failure-recovery budget.
  3. Define separate `Execution Gate` (run validity, integrity, leak-free execution) and `Scientific Target` (pass, fail, or inconclusive outcome thresholds) before any run.
  4. Dispatch independent review across scope, biology, evaluation, and reproducibility; for novelty-bearing ideas, run the focused second pass in [idea red team](idea-red-team.md) on surviving alternatives.
  5. Record Master's freeze decision and issue bounded task specs for [experiment run](experiment-run.md).
- **Failure / Abort:** Do not freeze if statistical unit, baseline, or control gaps remain, budget exceeds approval, or any required reviewer returns `BLOCK` or `INCONCLUSIVE`; escalate locked-protocol or scope changes to the operator.
- **Artifacts:** `research/experiments/` (frozen protocol + task contracts) and `research/decisions/DECISIONS.tsv`.
- **Exit:** `PROTOCOL_FROZEN` | `REVISE_PROTOCOL` | `BLOCKED_BY_BUDGET` | `BLOCKED_BY_MISSING_EVIDENCE` | `INCONCLUSIVE`
