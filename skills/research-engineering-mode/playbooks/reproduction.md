# Reproduction

1. The Master reads `RESEARCH.md` and any existing plan or readiness record needed to route the request. Present a short initial plan with the paper target, worker assignments, dependencies, and gates. Mark unresolved inputs as discovery tasks.
2. Dispatch the missing preflight workstreams concurrently when their inputs and worker capacity are available:
   - **Code** — a `code-explorer` traces the original repository's entry points, configs, and declared dependencies and returns file and symbol pointers.
   - **Dataset** — a `data-worker` verifies the publisher's dataset page using an approved web-capable route and returns source links, version, access conditions, and available splits. If the dataset identity is unknown, record the evidence needed to resolve it and continue the other ready work.
   - **Environment** — a `code-worker` uses a read-only task contract to report installed runtime versions, CPU/CUDA visibility, and available compute on the target host, with commands and observed outputs.
   - Use [baseline investigation](baseline-investigation.md) for other missing evidence. Schedule a compatibility decision after the input reports it needs. For example, matching installed libraries against repository requirements depends on those two reports; collecting either report can start independently. Queue any workstream that lacks a qualified route and continue the others.
3. Review worker evidence and refine the plan. Start implementation only from `READY_FOR_REPRODUCTION` or record the accepted risk. Freeze the paper target, dataset, preprocessing, split, architecture, objective, training budget, checkpoint rule, metric, and tolerance.
4. Assign independent implementation from the reproduction specification. Use original code only through declared compatibility checks. Have workers verify deterministic components with small fixtures and one integrated smoke.
5. Obtain code, scope, biology, evaluation, and reproducibility review before the full run.
6. Dispatch the accepted protocol with recorded fingerprints and per-run outputs.
7. Review the comparison of reported and local results with uncertainty and known deviations. The Master decides acceptance and coordinates updates to `REPRODUCTION.md` and error-analysis targets.

Exit with `REPRODUCED_WITHIN_TOLERANCE`, `PARTIALLY_REPRODUCED`, `NOT_REPRODUCED`, or `INCONCLUSIVE`.

