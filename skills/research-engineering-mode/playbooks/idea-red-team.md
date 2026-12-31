# Research idea red team

Use this gate before calling an idea novel or committing a novelty-bearing idea to an experiment or implementation plan.

1. Freeze the claim package: baseline failure, idea, biological and computational mechanisms, discriminating prediction, novelty claim, intended value, closest known work, transfer boundary, and proposed evaluation.
2. Dispatch independent attack lanes:
   - **Prior art:** find the closest methods even when terminology differs.
   - **Novelty:** decompose what is claimed new across input, representation, operator, objective, supervision, data, evaluation, output, and application.
   - **Biology:** attack identities, assumptions, mechanism, population, boundary conditions, and biological relevance.
   - **ML and statistics:** test whether capacity, optimization, regularization, tuning, stochastic variation, or a weaker baseline can explain the expected effect.
   - **Data and evaluation:** attack provenance, leakage, split, statistical unit, metric, checkpoint selection, shortcuts, and claim alignment.
   - **Falsification and value:** find the smallest observation that defeats the mechanism and ask whether success would be scientifically or practically meaningful.
3. Require primary or authoritative evidence for prior-art and biological attacks. Label unresolved searches and inaccessible evidence; absence of a found paper is not proof of novelty.
4. Build a closest-prior-art matrix and an attack register. Each attack records evidence, affected claim, severity, `FATAL`, `REPAIRABLE`, or `OPEN`, and the most direct decisive check without penalizing stronger ideas that require deeper verification.
5. Separate verdicts:
   - `NOVELTY`: `SURVIVES`, `PARTIAL`, `NOT_NOVEL`, or `INCONCLUSIVE`;
   - `MECHANISM`: `PLAUSIBLE`, `WEAK`, `CONTRADICTED`, or `UNTESTABLE`;
   - `EVALUATION`: `ADEQUATE`, `REQUIRES_CONTROLS`, or `INVALID`;
   - `VALUE`: `MEANINGFUL`, `MARGINAL`, or `UNSUPPORTED`;
   - `OVERALL`: `PROCEED`, `REVISE_AND_REVIEW`, `REJECT`, or `NEED_MORE_EVIDENCE`.
6. Convert repairable attacks into required controls, comparisons, boundary statements, or evidence tasks. Do not silently change the idea to escape an attack.
7. Stop when every decision-relevant attack is resolved, converted into a test, or marked open with consequence. Do not continue generating objections that cannot change the decision.
8. Before protocol freeze, run a focused second pass on whether the experiment distinguishes the proposed mechanism from the surviving alternative explanations.

The idea advocate may answer attacks but cannot review or accept its own idea. The Master makes the final disposition and records it in the decision log.
