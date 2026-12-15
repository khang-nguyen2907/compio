---
name: research-why
description: Explain why authors or project maintainers chose a scientific, data, evaluation, or architecture decision from the recorded rationale.
---

# Research why

Answer rationale questions from the record, not from implementation shape.

1. Read `RESEARCH.md` and identify the decision being explained.
2. When routed by `research-engineering-mode`, dispatch a read-only worker to search the paper, supplement, cited methods, repository history, author notes, dataset documentation, and other primary records that can state the rationale.
3. Use code to establish behavior, not motivation.
4. Separate `REPORTED` rationale from `INFERRED` reconstruction.
5. State when the record does not answer the question.

Lead with the stated rationale. Cite the record. Then distinguish why the choice was made from whether current evidence supports it. Preserve uncertainty language.

