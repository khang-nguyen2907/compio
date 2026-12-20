---
name: research-code-review
description: Review software and research code for correctness, maintainability, boundary contracts, hidden state, and verification gaps.
---

# Research code review

Start from the **Review Packet** (task contract, biological/scientific claim when present, verbatim gates, `git diff`, worker evidence, and caller/module pointers) and batch targeted reads in parallel.

- **Diff-first, NOT diff-only:** inspect the diff first, then run targeted blast-radius reads on callers, module boundaries, tests, configs, and artifacts. Actively catch silent domain, math, and architectural failures—code that runs and passes syntax or unit tests yet leaks state or breaks contracts or invariants (in ML/research code, wrong tensor shapes, masks, or losses, or failure to learn).
- **Actionable findings only:** do not request style changes without a concrete maintenance or correctness consequence. Tie every finding to exact code and a concrete failure mode.
- **Fail-closed budget:** if the turn budget is exhausted before required evidence is verified, return `VERDICT: INCONCLUSIVE` (`REVIEW_BUDGET_EXCEEDED`) listing checked vs unchecked items—never rubber-stamp `PASS`.

End with an explicit terminal line: `VERDICT: PASS`, `VERDICT: REVISE`, `VERDICT: BLOCK`, or `VERDICT: INCONCLUSIVE`.

