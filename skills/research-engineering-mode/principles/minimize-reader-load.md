# Minimize reader load

Organize code, artifacts, and handoffs so a reviewer can trace conclusion, evidence, and state transitions in one pass without reconstructing hidden context.

- **Clarity check:** Keep (1) each conclusion beside its supporting evidence or `file:line` pointer, (2) one canonical name per concept, metric, or state across code and docs, (3) explicit state transitions rather than implicit side effects, and (4) no pass-through wrapper or extra index file unless it enforces a real boundary, invariant, or orientation entry point.
- **Anti-pattern:** Synonym drift for the same entity or status, jumping through nested indirection or boilerplate layers to find one rule, burying conclusions beneath raw logs, or forcing readers to recall unstated assumptions from earlier chat turns.
- **Tie-breaker:** Against `progressive-disclosure`, `progressive-disclosure` controls *depth and channel* (answer first in chat, keep raw auditable detail in canonical artifacts, expand depth on demand), while `minimize-reader-load` controls *structure within any single file, diff, or view* (placement, naming, explicit transitions, and low indirection). Never compress away a required boundary, invariant, or uncertainty label just to make prose shorter.
