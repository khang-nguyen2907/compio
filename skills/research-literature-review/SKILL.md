---
name: research-literature-review
description: Review in-domain, outer-domain, and cross-domain literature to address a baseline failure or research decision.
---

# Research literature review

Use [the literature-review playbook](../research-engineering-mode/playbooks/literature-review.md). Activate only the needed lanes below and dispatch `2–3` independent workers in parallel before waiting:

- **Lane A (In-domain SOTA & benchmarks, `literature-worker`):** recent primary papers, preprints, and reference implementations for the target task/domain.
- **Lane B (Outer/cross-domain mechanisms, `literature-worker`):** transferable methods from adjacent domains addressing the exact observed baseline failure mode.
- **Lane C (Domain/assay/baseline constraints, optional):** assign by permission contract — `literature-worker` for external biological/assay literature constraints (Web/MCP); `code-explorer` for offline baseline code/config/compute-declaration tracing (no shell, no external MCP/web calls); `data-worker` for offline local dataset/split/empirical feasibility checks (no external MCP/web calls).

On external `literature-worker` lane prompts, name installed scientific MCP servers or domain search skills available in the host session (preferring authoritative primary-literature tools over generic web search), and specify an explicit inclusion rule and stop condition. Give offline `code-explorer` / `data-worker` lanes local scope, file paths, and stop conditions without external MCP or web-search instructions.

The Master reconciles duplicates, contradictions, evidence strength, and transfer risk, then returns mechanism-clustered candidate idea cards and the search stop reason.

