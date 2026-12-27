---
name: research-arena
description: Produce independent candidate designs, hypotheses, explanations, or protocols, then synthesize the strongest evidence-backed result.
---

# Research arena

Freeze a **grounded evidence packet** before spawning candidate workers: local baseline, spec, code, and (when present) data artifacts, plus verified external primary evidence whenever the question depends on external facts—via [research-literature-review](../research-literature-review/SKILL.md) for ML/research architecture or method design, or official docs/specs for software engineering—so candidates never compete using unverified LLM memory alone. Keep offline workers free of external calls; put verified external findings in the frozen packet or assign external search strictly to `literature-worker` before synthesis.

Give each worker the same question, grounded evidence packet, evidence boundary, budget, and output contract. Keep candidates independent. Compare correctness, evidence, mechanism, falsifiability, cost, and risk. Select a base, graft only compatible strengths, and explain why the result beats each candidate.

Arena generates and compares candidates. It does not replace the red-team gate for a selected novelty-bearing idea.

