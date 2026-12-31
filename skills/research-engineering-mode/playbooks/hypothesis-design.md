# Hypothesis design

Master orchestration contract for [research-hypothesis-design](../../research-hypothesis-design/SKILL.md) (companion criteria and operator entry point).

- **Entry:** Grounded baseline failure, error pattern, or literature lead with recorded source evidence.
- **Roles:** `literature-worker` (primary mechanism/prior-art checks, read-only), `data-worker` (baseline/data evidence, read-only), `code-worker` (draft canonical artifact); independent `biology-reviewer`, `evaluation-reviewer` (testability), and `novelty-reviewer` (when novelty/transfer is claimed).
- **Steps:**
  1. Pin the observed failure, baseline reference, and evidence pointers in the hypothesis brief.
  2. Separate biological mechanism, computational mechanism, and expected model behavior from competing explanations.
  3. Specify a prediction that diverges from credible alternatives, its falsifying observation, boundary conditions, and support grade (`direct`, `transferred`, `analogous`, or `speculative`).
  4. When novelty, transferred mechanism, or scientific value is claimed, run [idea red team](idea-red-team.md) before locking the hypothesis.
  5. Route the candidate packet for independent review; record Master's disposition in `research/decisions/DECISIONS.tsv`.
- **Failure / Abort:** Reject proposals that cannot change a decision, name no discriminating test, or lack mechanism evidence; halt on `FATAL` red-team attacks or escalate if a proposal alters the accepted objective.
- **Artifacts:** `research/hypotheses/` (and `research/red-team/` when red-teamed).
- **Exit:** `HYPOTHESIS_READY` | `REVISE_REQUIRED` | `REJECTED` | `BLOCKED_BY_MISSING_EVIDENCE` | `INCONCLUSIVE`
