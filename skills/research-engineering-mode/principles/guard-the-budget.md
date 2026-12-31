# Guard the budget

Protect model context, human attention, token cost, and compute cost separately.

Eliminate mechanical waste—avoid blind or redundant reads, duplicate sweeps, redundant full-suite reruns in inner loops, and pasted payloads. Never cut substantive depth to save tokens: never skip invariants, callers, edge cases, failure modes, or deeper verification when the task or gate warrants them.

Use `master-readonly-fast-path` by reading purpose: Master reads coordination and index files (`HANDOFF.md`, `RESEARCH.md`, `CODEBASE.md`, `SPEC.md`/`PLAN.md`, small manifests) for orientation (plus bounded accepted artifacts when existing evidence suffices) and performs targeted `file:line` anti-cheat spot-checks on diffs, candidate artifacts, and verification gates to catch shortcuts or hallucinations. Route bulk work—multi-file repo discovery, deep cross-module tracing, multi-figure visual inspection, and long log or data sweeps—to bounded workers. Give file pointers, not pasted payloads. Keep raw logs and long evidence in artifacts. Return summaries that preserve the conclusion, evidence, confidence, contradiction, unknown, and consequence.

Do not spawn overlapping investigations unless independent review is intentional. Reuse evidence while its code, data, configuration, and source versions remain valid.

Use 80/20 reasoning to choose what to investigate, prototype, or explain first. Never use it to lower the evidence bar for data leakage, statistical units, locked protocols, primary metrics, reproducibility, or biological and causal claims.

