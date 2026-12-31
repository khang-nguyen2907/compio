# Compute performance

**Trigger:** A functionally correct workload needs measured throughput, latency, memory, or compute-efficiency improvement against a locked baseline. Do not use for wrong-output bugs ([defect diagnosis](defect-diagnosis.md)), live hangs/OOMs/divergence ([runtime forensics](runtime-forensics.md)), or post-hoc analysis of a single archived trace ([trace forensics](trace-forensics.md)).
**Roles:** `experiment-worker` executes controlled benchmark units (`code-worker` for non-experiment software paths or scoped optimizations); `code-explorer` inspects hot paths (read-only); `code-reviewer` and `reproducibility-reviewer` (plus `evaluation-reviewer` if precision, ordering, or model output can change) verify results.

1. Define the target workload, decision threshold, baseline, metric, noise floor, correctness invariant, and resource budget.
2. Measure end to end on the target host and capture matching profiles or hardware counters.
3. Name the measured limiter and rule out skipped, cached, failed, unrepresentative, or untuned work.
4. Change one controlled factor at a time while preserving required numerical and behavioral outputs.
5. Repeat enough measured runs (excluding warm-up) to estimate run-to-run variation.
6. Report baseline, candidate, signed difference, uncertainty, measured limiter, and relevance to the full run.

**Failure / Escalate:** Stop and reject the candidate if outputs drift beyond tolerance, profiler overhead invalidates the baseline, variance exceeds the claimed gain, or budget runs out; escalate to Master before changing precision, batch size, or locked protocol settings.
**Artifacts:** Paired benchmark table, raw timing/profile logs with fingerprints, and optimization diff (if authorized).

Exit: `GAIN_VERIFIED` | `NO_SIGNIFICANT_GAIN` | `PARITY_BROKEN` | `BLOCKED` | `INCONCLUSIVE`
