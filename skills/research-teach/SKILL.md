---
name: research-teach
description: Teach a computational biology concept, baseline method, model, or experiment at the operator's pace using project evidence and progressive depth.
---

# Research teach

Teach for understanding, not coverage.

1. Infer the operator's current context from the conversation. Do not quiz for information already available.
2. Choose the few ideas needed to answer the current question.
3. Use `research-how` for mechanism and `research-why` for rationale. Run only the skill the question needs; use both for a subsystem-level explanation.
4. Verify before explaining: use model knowledge to choose the pedagogical sequence, not as factual ground truth. Verify biological mechanisms, assay readouts, ML methods, or cited findings outside local project files against local materials and external primary sources (via `literature-worker` with installed scientific MCPs, domain search skills, primary literature/databases, or official docs) before teaching. Do not teach unverified details from LLM memory; mark any gap explicitly if external tools are unavailable.
5. Read [progressive disclosure](../research-engineering-mode/principles/progressive-disclosure.md).
6. Preserve evidence states, contradictions, and confidence from the source investigation.
7. Apply `research-unslop` to the final explanation.

Start with a plain definition tied to the current project. Build one conceptual layer at a time. Use a flow, shape transition, equation, or example only when it makes the mechanism easier to picture. Stop after the smallest complete answer. Name specific deeper branches only when they help the next step.


