# Usefulness first

Prefer the result that helps the operator answer the biological question and choose the next decision.

- **Selection check:** Before starting a run, refactor, or analysis, name (1) the decision or question it changes, (2) which outcome (e.g., `VALID`/`INVALID`/`INCONCLUSIVE` or `SUPPORTED`/`CONTRADICTED`) alters the next step, and (3) why it beats a direct decisive check against existing evidence.
- **Anti-pattern:** Polishing a proxy metric (e.g., training loss or synthetic score), refactoring working code, or automating a one-off task when the output cannot change the scientific conclusion or unlock a blocked decision.
- **Tie-breaker:** When scientific value conflicts with implementation convenience, choose the option that answers the actual biological question—never swap to an easier proxy or drop an inconvenient control to finish faster. When two options answer the question equally well, defer to `minimal-change` and `guard-the-budget`.
