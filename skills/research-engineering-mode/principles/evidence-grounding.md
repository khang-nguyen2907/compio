# Evidence grounding

Use project materials and external primary evidence instead of LLM memory. Model knowledge steers search terms, source selection, and hypotheses—never serves as unverified factual, scientific, or design ground truth in discussion, Q&A, or proposals. Emit an unverified model-memory lead only as explicitly tagged `[UNVERIFIED MODEL LEAD]` on explicit operator request for an offline brainstorm without lookup, or when required verification tools/sources are unavailable/blocked (report the gap).

Ground claims in the authoritative source that answers the question:
- Local project materials: code, configs, data, supplied papers, historical records, runtime logs, and experiments (behavior, rationale, provenance, validity).
- External channels: installed scientific MCP servers, domain search skills, primary literature and biological/chemical databases, official documentation, and web search—preferring authoritative primary and MCP sources over generic web search.

Local code and data verify project behavior only (`OBSERVED`)—they never substitute for external primary evidence on SOTA, biological, or method/loss recommendations, and uncited internal design drafts or brainstorming notes (e.g., `DESIGN-*.md`) do not count as verified primary evidence.

Mark decision-relevant statements as `REPORTED`, `OBSERVED`, `REPRODUCED`, `INFERRED`, `HYPOTHESIS`, `UNKNOWN`, or `CONTRADICTED`. Cite a resolvable file/line, URL, DOI/PMID, section, figure, equation, symbol, accession, database/MCP record, or experiment. Stop when the decision has enough evidence or the missing evidence is explicit.

