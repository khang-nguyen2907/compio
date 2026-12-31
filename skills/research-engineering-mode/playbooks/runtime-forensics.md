# Runtime forensics

**Trigger:** Active live runtime anomaly—hang, deadlock, OOM, NaN/divergence, retry loop, or data stall—during execution without an existing trace explaining it. Use [defect diagnosis](defect-diagnosis.md) for deterministic wrong-output bugs, [trace forensics](trace-forensics.md) when a trace/snapshot already exists, or [compute performance](compute-performance.md) to tune correct workloads.
**Roles:** `experiment-worker` captures live telemetry on frozen experiment hosts (`code-worker` for software/infra runtimes or bounded harness repros); `code-explorer` maps code paths (read-only); `code-reviewer` and `reproducibility-reviewer` review instrumentation or fix proposals.

1. Capture the live symptom, environment, workload, code, data, config, and checkpoint fingerprints without mutating the failing run state.
2. Enable non-mutating telemetry/probes (routing any source instrumentation edits through `code-worker` and an authorized ticket) before changing model, data, or runtime behavior.
3. Trace resource use, data stalls, numerical failures, divergence, deadlocks, and retry loops while the symptom occurs.
4. Identify the first measured limiter or invalid runtime state; do not infer it from code inspection alone.
5. Reproduce the finding in a bounded, isolated harness with matching fingerprints.
6. Propose the smallest fix or next discriminating measurement and route any code change through an authorized ticket.

**Failure / Escalate:** Stop immediately if live probing risks corrupting checkpoints, saturating shared hosts, exceeding compute budget, or mutating a locked protocol; preserve logs/snapshots and escalate to Master (or route captured traces to [trace forensics](trace-forensics.md)).
**Artifacts:** Preserved telemetry/logs, fingerprint record, bounded repro harness command, and forensics findings report.

Exit: `CAUSE_MEASURED` | `TRACE_CAPTURED` | `HARNESS_FAILED` | `BLOCKED` | `INCONCLUSIVE`
