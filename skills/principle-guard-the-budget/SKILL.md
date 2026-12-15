---
name: principle-guard-the-budget
description: Apply when context, human attention, token cost, or compute cost can grow without improving the decision.
---

# Guard the budget

Protect model context, human attention, token cost, and compute cost separately.

Route bulk work to bounded workers. Give file pointers, not pasted payloads. Keep raw logs and long evidence in artifacts. Return summaries that preserve the conclusion, evidence, confidence, contradiction, unknown, and consequence.

Do not spawn overlapping investigations unless independent review is intentional. Reuse evidence while its code, data, configuration, and source versions remain valid.

Use 80/20 reasoning to choose what to investigate, prototype, or explain first. Never use it to lower the evidence bar for data leakage, statistical units, locked protocols, primary metrics, reproducibility, or biological and causal claims.

