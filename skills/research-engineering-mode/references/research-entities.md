# Research entities

Keep immutable sources separate from mutable interpretations.

| Entity | Identity | Purpose |
|---|---|---|
| Source package | `B###` baseline or `R###` reference | One paper plus its supplement, pinned code, and data pointers |
| Paper card | Source ID | Paper-specific evidence and baseline mapping |
| Idea | `I###` | Proposed change supported by one or more sources |
| Hypothesis | `H###` | Falsifiable mechanism and discriminating prediction |
| Experiment | `E###` | Frozen protocol testing a hypothesis or decision |
| Finding | `F###` | Validated observation and bounded interpretation |

One paper can support several ideas; one idea can cite several papers. Do not embed an idea, hypothesis, or finding as the only copy inside a paper card.

Reference-paper states are `REGISTERED`, `SOURCE_VERIFIED`, `FOCUSED_READING`, `EVIDENCE_EXTRACTED`, and `BASELINE_MAPPED`. The final outcome is `REFERENCE_ONLY`, `IDEA_CREATED`, `CONTRADICTION_FOUND`, `NEEDS_MORE_EVIDENCE`, or `NOT_RELEVANT`.

Pin external code to a revision and keep it read-only. Implement transferred methods independently in project code.
