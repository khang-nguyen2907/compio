# Trace forensics

**Trigger:** An existing profiler dump, execution trace, memory snapshot, or run log has already been captured and needs post-hoc root-cause or limiter attribution. Use [runtime forensics](runtime-forensics.md) to instrument a live anomaly, [defect diagnosis](defect-diagnosis.md) for deterministic logic bugs, or [compute performance](compute-performance.md) for controlled speedup experiments.
**Roles:** `code-worker` inspects binary/structured trace artifacts using read-only shell commands (no mutation of raw traces); `code-explorer` maps trace symbols to source callers (read-only); `code-reviewer` or `reproducibility-reviewer` checks attribution rigor before acting on conclusions.

1. Preserve the immutable profiler dump, trace, memory snapshot, logs, and run manifest with fingerprints.
2. Verify the artifact covers the reported workload, hardware, rank/worker, and failure or slowdown time window.
3. Reconstruct the critical path, resource saturation, synchronization stalls, memory spikes, and abnormal events.
4. Rule out cached, skipped, failed, warm-up, or unrepresentative iterations before interpreting durations or counts.
5. Tie every limiter or failure claim to an exact trace span, timestamp, stack frame, or hardware counter.
6. Return findings, gaps, uncertainty, and the next direct measurement or scoped fix candidate.

**Failure / Escalate:** If the trace is truncated, missing timestamps/manifests, mismatched to the run fingerprint, or cannot distinguish candidate causes, stop without guessing and escalate to Master for a targeted capture via [runtime forensics](runtime-forensics.md).
**Artifacts:** Trace attribution report referencing immutable artifact paths, exact span/counter locations, and uncertainty bounds.

Exit: `LIMITER_ATTRIBUTED` | `INSUFFICIENT_TRACE` | `ARTIFACT_MISMATCH` | `INCONCLUSIVE`
