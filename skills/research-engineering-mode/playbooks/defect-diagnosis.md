# Defect diagnosis

1. Reproduce the symptom with the cheapest direct check.
2. Trace the first incorrect state across data, representation, control flow, configuration, checkpoint, and measurement. For a tensor or data transition, use [representation-state tracing](../../principle-trace-representation-state/SKILL.md).
3. Distinguish system failure from observation failure.
4. Write a failing behavioral check when a cheap deterministic target exists. Use [behavioral test design](../../principle-test-behavior-not-implementation/SKILL.md) to choose an observable result.
5. Fix the root cause with the smallest scoped change.
6. Use [staged verification](../../principle-stage-verification/SKILL.md) to choose targeted checks, impacted integration checks, and a smoke path.
7. Report the candidate and gate results to the Master for review and acceptance.

