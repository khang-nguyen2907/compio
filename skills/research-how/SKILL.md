---
name: research-how
description: Explain how a computational biology system, data pipeline, model, metric, or biological representation works from project evidence.
---

# Research how

Answer mechanism questions. Use `research-why` for author rationale.

1. Read `RESEARCH.md` and state the scoped interpretation of the question.
2. When routed by `research-engineering-mode`, dispatch a read-only worker to trace the relevant path through paper, code, data, configuration, and runtime evidence.
3. Read [evidence grounding](../research-engineering-mode/principles/evidence-grounding.md).
4. When a representation changes, read [trace representation state](../research-engineering-mode/principles/trace-representation-state.md).
5. Reconcile paper notation, code layout, runtime shape, and biological meaning. Preserve mismatches.
6. The Master verifies the evidence and writes the answer. Do not forward a worker report.

Lead with the smallest complete mental model. Show the input, operation, state change, output, main information gain or loss, and consequence. Cite the strongest evidence and name what remains unknown.

