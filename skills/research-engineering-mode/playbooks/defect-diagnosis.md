# Defect diagnosis

1. Reproduce the symptom with the most direct decisive check that reliably exposes the failure.
2. Trace the first incorrect state across data, representation, control flow, configuration, checkpoint, and measurement. For a tensor or data transition, use [representation-state tracing](../principles/trace-representation-state.md).
3. Distinguish system failure from observation failure.
4. Write a failing behavioral check when a direct deterministic target exists, avoiding redundant full-suite reruns during inner loops without downgrading behavioral coverage. Use [behavioral test design](../principles/test-behavior-not-implementation.md) to choose an observable result.
5. Fix the root cause with the smallest scoped change.
6. Use [staged verification](../principles/stage-verification.md) to choose targeted checks, impacted integration checks, and a smoke path.
7. Report the candidate and gate results to the Master for review and acceptance.

