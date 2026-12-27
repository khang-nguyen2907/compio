# Literature review

1. State the baseline failure mode and decision the review must support.
2. Dispatch only needed independent search lanes in parallel to bounded workers before waiting, giving external `literature-worker` lanes explicit queries, installed scientific MCP/domain-skill priority, inclusion/exclusion rules, and stop conditions, and keeping offline `code-explorer` / `data-worker` lanes strictly local (scope, file paths, and stop conditions; no external MCP or web-search instructions):
   - **Lane A — In-domain SOTA & benchmarks** (`literature-worker`): recent primary papers, preprints, and reference implementations.
   - **Lane B — Outer/cross-domain mechanisms** (`literature-worker`): transferable methods targeting the exact baseline failure mode.
   - **Lane C — Domain/assay/baseline constraints** (optional): `literature-worker` for external biological/assay constraints (Web/MCP), `code-explorer` for offline baseline code/config/compute-declaration tracing (no shell; no external MCP/web calls), or `data-worker` for offline local dataset/split/empirical feasibility checks (no external MCP/web calls).
3. Prefer primary papers and authoritative database records. Record queries, dates, versions, and inaccessible sources.
4. Extract mechanism, population, data, evaluation, effect, uncertainty, limitations, and implementation evidence.
5. Separate direct evidence from analogy and transfer speculation.
6. Cluster methods by mechanism and compare them against the baseline failure mode.
7. Register decision-relevant sources and create paper cards only for evidence used in the synthesis.
8. Produce candidate idea cards, not a paper list. Keep ideas separate from their supporting papers.

Exit when the decision has enough evidence, the search saturates, or the remaining evidence is inaccessible.

