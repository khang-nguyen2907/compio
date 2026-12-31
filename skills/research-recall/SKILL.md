---
name: research-recall
description: Reconstruct current project context from canonical artifacts, decisions, active runs, and recent work before resuming research.
---

# Research recall

Check `HANDOFF.md` first if present and reconcile it against live state (`git status --short`, `git log -n 3 --oneline`, and running jobs; run `compio status --summary` only when `.compio/` is active). Trust live reality over stale handoff text and report discrepancies. Do not read `handoffs/` archives by default; search `handoffs/INDEX.tsv` only when a specific historical decision or failure needs lookup.

If `CODEBASE.md` is present, check its `Indexed @ <short-sha>` header via `git diff --name-only <short-sha>..HEAD` (directly in standalone mode, or delegated to `code-worker` when a Master guard restricts shell/git) before relying on recorded topology or entrypoints, and delegate any refresh to `code-worker`. Read only the relevant slices of `RESEARCH.md`, the active plan, recent `research/decisions/DECISIONS.tsv` rows, and referenced artifacts needed for the current resume point.

Return the current objective, accepted evidence, active hypotheses, open contradictions, task state, invalidated evidence, blockers, and next ready decision. Do not replay the full history.

