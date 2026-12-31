# Model error analysis

Master orchestration contract for [research-error-analysis](../../research-error-analysis/SKILL.md) (companion criteria and operator entry point).

- **Entry:** Completed evaluation outputs with locked predictions, labels, metadata, split, checkpoint, and evaluation code pointers.
- **Roles:** `data-worker` (alignment, identifier, and label-integrity checks, read-only), `code-worker` (stratification analysis and finding draft); independent `evaluation-reviewer` (counts, units, uncertainty) and `biology-reviewer` (biological subgroup meaning).
- **Steps:**
  1. Fingerprint predictions, labels, metadata, split, checkpoint, and evaluation code before running analysis.
  2. Verify ID/label/prediction alignment and rule out pipeline or measurement defects prior to any error stratification.
  3. Stratify errors by biologically and computationally meaningful factors with sample counts and uncertainty; avoid ranking tiny subgroups by raw percentages.
  4. Inspect representative failure cases as qualitative leads without generalizing anecdotes into prevalence claims.
  5. Map surviving patterns to bounded mechanism hypotheses via [hypothesis design](hypothesis-design.md) and update documented claims or data risks after review.
- **Failure / Abort:** Halt stratification immediately on alignment mismatch, stale outputs, or measurement defects; route to [defect diagnosis](defect-diagnosis.md) or [data audit](data-audit.md) and discard invalid error summaries.
- **Artifacts:** `research/findings/` (plus `research/hypotheses/` and `research/DATA.md` risk notes when warranted).
- **Exit:** `ANALYSIS_COMPLETE` | `DEFECT_FOUND` | `DATA_RISK_ESCALATED` | `BLOCKED_BY_MISSING_EVIDENCE` | `INCONCLUSIVE`
