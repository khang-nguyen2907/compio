# Paper parity

**Trigger:** Comparing a local reimplementation or pipeline against a specific reported paper artifact (table, figure, metric, prediction, or behavior); use [reproduction](reproduction.md) for end-to-end paper reproduction orchestration.
**Roles:** `paper-analyst` extracts reported targets and conditions (read-only); `code-explorer` maps reference code and tensor states (read-only, no execution); `data-worker` audits source/split drift (read-only); `code-worker` runs locked comparison checks; `evaluation-reviewer`, `reproducibility-reviewer`, and `code-reviewer` inspect mismatches and claims.

1. Define the target paper artifact, metric, tolerance, and immutable source fingerprints.
2. Lock matched conditions (data, split, preprocessing, architecture, seed, checkpoint, precision) and list unavoidable deviations.
3. Compare intermediate data, representations, outputs, and metrics—not only the final score; use [representation-state tracing](../principles/trace-representation-state.md).
4. Localize the first divergence point across pipeline stages.
5. Classify each mismatch as paper ambiguity, original-code behavior, reimplementation defect, data drift, or stochastic variation.
6. Record per-component parity, uncertainty, and bounded claim scope without altering frozen reference code or targets.

**Failure / Escalate:** Stop and report if immutable sources/checkpoints are missing, deviations violate the locked tolerance, or a reimplementation defect triggers a fix outside scope (route to [defect diagnosis](defect-diagnosis.md)); escalate unresolved paper–code ambiguity to Master.
**Artifacts:** Per-component parity table and mismatch log in `REPRODUCTION.md` (or the assigned comparison artifact) plus linked command logs.

Exit: `PARITY_MATCHED` | `PARTIAL_PARITY` | `MISMATCH_LOCALIZED` | `BLOCKED` | `INCONCLUSIVE`
