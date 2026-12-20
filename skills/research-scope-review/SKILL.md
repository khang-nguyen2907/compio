---
name: research-scope-review
description: Review whether a task changed only the accepted objective, artifacts, interfaces, and evidence.
---

# Research scope review

Start from the **Review Packet** (task contract, biological/scientific claim when present, verbatim gates, `git diff`, worker evidence, and caller/interface pointers) and batch targeted reads in parallel.

- **Diff-first, NOT diff-only:** compare the task contract, diff, run manifest, and artifact updates, then run targeted blast-radius reads on affected callers, interfaces, configs, and downstream consumers to catch missing required work, unauthorized expansion, hidden assumption or contract changes (in ML/research code, hidden protocol or evaluation changes), duplicated paths, and unrelated edits.
- **Fail-closed budget:** if the turn budget is exhausted before required evidence is verified, return `VERDICT: INCONCLUSIVE` (`REVIEW_BUDGET_EXCEEDED`) listing checked vs unchecked items—never rubber-stamp `PASS`.

End with an explicit terminal line: `VERDICT: PASS`, `VERDICT: REVISE`, `VERDICT: BLOCK`, or `VERDICT: INCONCLUSIVE`.

