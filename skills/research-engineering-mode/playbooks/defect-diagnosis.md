# Defect diagnosis

**Trigger:** Reproducible wrong output, failing test, or assertion/logic defect (including deterministic exceptions) in local code or checks. Do not use for live hangs/OOMs/divergence without a deterministic repro ([runtime forensics](runtime-forensics.md)), already-captured traces ([trace forensics](trace-forensics.md)), or speeding up correct code ([compute performance](compute-performance.md)).
**Roles:** `code-explorer` traces callers and invariants (read-only); `data-worker` checks data/schema causes when implicated (read-only); `code-worker` reproduces, writes the failing test, and applies the minimal fix; `code-reviewer` (plus `scope-reviewer`, and `evaluation-reviewer` if metrics/splits change) reviews before Master acceptance.

1. Reproduce the symptom with the most direct decisive check that reliably exposes the failure.
2. Trace the first incorrect state across data, representation, control flow, configuration, checkpoint, and measurement; use [representation-state tracing](../principles/trace-representation-state.md) for tensor or data transitions.
3. Distinguish system failure from observation or test-harness failure.
4. Write a failing behavioral check when a direct deterministic target exists, avoiding redundant full-suite reruns in inner loops without downgrading coverage; follow [behavioral test design](../principles/test-behavior-not-implementation.md).
5. Fix the root cause with the smallest scoped change inside the authorized write scope.
6. Verify with [staged verification](../principles/stage-verification.md) (targeted checks, impacted integration checks, and smoke path if crossing a boundary).
7. Return root cause, diff, failing-then-passing evidence, and gate results to Master; do not self-accept.

**Failure / Escalate:** If the bug is non-reproducible after bounded isolation, belongs to a live runtime/trace/perf class, requires altering locked metrics/splits/protocols, or fails the fix twice, stop and escalate to Master with observed state and narrowed hypotheses.
**Artifacts:** Regression check (when deterministic), scoped fix diff, and root-cause/verification note in the ticket or run report.

Exit: `FIXED_CANDIDATE` | `OBSERVATION_FAULT` | `REPRO_BLOCKED` | `ESCALATED` | `INCONCLUSIVE`
