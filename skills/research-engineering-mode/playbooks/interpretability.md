# Interpretability

Master orchestration contract for [research-interpretability](../../research-interpretability/SKILL.md) (companion criteria and operator entry point).

- **Entry:** Frozen checkpoint, evaluation outputs, and a concrete interpretation question specifying why it matters.
- **Roles:** `experiment-worker` (run approved attribution/ablation checks on frozen artifacts), `code-worker` (analysis scripts and finding draft), `literature-worker` (external annotation/evidence lookup, read-only); independent `biology-reviewer` and `evaluation-reviewer` (plus `reproducibility-reviewer` for seed-stability claims).
- **Steps:**
  1. Pin the computational object being analyzed, its intended biological mapping, and checkpoint/data fingerprints.
  2. Classify every finding explicitly along the claim ladder: visualization, association, predictive attribution, counterfactual effect, or causal claim.
  3. Run controls for instability, shortcut learning, and confounding; check sensitivity across seeds, samples, subgroups, and plausible baselines.
  4. Compare patterns against external biological annotations when applicable and dispatch independent biological and evaluation review.
  5. Record what the evidence supports alongside the additional validation required for any stronger claim.
- **Failure / Abort:** Downgrade or reject causal/biological claims if sensitivity checks fail, shortcuts explain the pattern, or checkpoint/input alignment is unverified; escalate if new intervention experiments are required.
- **Artifacts:** `research/findings/` (and `research/CLAIMS.md` if project claims narrow or change).
- **Exit:** `INTERPRETATION_BOUNDED` | `NEEDS_STRONGER_VALIDATION` | `CONFOUNDED_OR_UNSTABLE` | `BLOCKED_BY_MISSING_EVIDENCE` | `INCONCLUSIVE`
