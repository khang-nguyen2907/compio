---
name: research-swarm
description: Fan out independent research or engineering workstreams and return one reconciled evidence report.
---

# Research swarm

Use for multi-part research, feasibility, or engineering requests—with or without a pre-written `SPEC.md` or `PLAN.md`. Do not dump a multi-part request onto one catch-all worker or run the lookups sequentially in Master.

## Partition before dispatch

Split along both axes before spawning any worker, preventing overlapping writes:

- **Independent units:** partition across distinct sources, databases/datasets, papers, libraries/APIs, modules, hypotheses, subgroups, or verification checks (`2–4` bounded lanes for typical ad-hoc requests).
- **Permission boundaries (hard split):** never combine subtasks needing different role capabilities in one worker:
  - Online external lookups (`literature-worker`): primary literature, public databases/datasets, and official library/API docs; name available scientific MCP servers and domain search skills.
  - Offline runtime/environment probes (`code-worker`, explicit `Read-only — no writes`, non-mutating checks only): Python imports, package versions, CPU/GPU/CUDA visibility, and disk/CLI readiness—no package installs, scripts, or mutating/heavy model smokes (prompt-enforced on native `code-worker`, which retains write tools vs. `access: "read-only"` on the bridge).
  - Offline local data checks (`data-worker`): schemas, counts, identifiers, splits, leakage, local data availability.
  - Offline static reads (`code-explorer` for code/reference repos, `paper-analyst` for supplied papers/supplements).

## Dispatch and reconcile

- Dispatch all ready independent lanes in parallel before waiting; give each worker a bounded question, explicit source scope, stop rule, and expected evidence pointers.
- Reconcile returned evidence, contradictions, unknowns, and cross-lane dependencies (for example, dataset requirements vs. library inputs vs. server hardware) into one Master-owned synthesis.
- If a follow-up written report or inventory artifact is requested, bundle it into one `code-worker` after discovery returns instead of spawning one writer per lane.

