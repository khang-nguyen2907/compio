---
name: spec
description: Turn an agreed software or computational biology research intent into a grounded, reviewable specification before planning or implementation.
---

# Spec

Produce a clear, verifiable specification before planning or writing code. Support **software** and **research** modes cleanly without cross-contaminating them.

## Mode & Artifact Location

Detect or confirm the active mode before drafting:

- **Software mode (general engineering):** Use the project's existing spec location or default to `SPEC.md`. Keep it lightweight with zero computational-biology boilerplate.
- **Research mode (computational biology & ML):** Default to `research/SPEC.md`, citing `RESEARCH.md` and any existing experiment contract or immutable source registry (`research/sources/SOURCES.tsv`).

## Workflow

1. **Grounded Discovery.** Read active project rules and locked decisions (`AGENTS.md` / `CLAUDE.md`, plus `RESEARCH.md` in research mode). If `CODEBASE.md` is present, read it for orientation and check its `Indexed @ <short-sha>` header against live `HEAD` (`git diff --name-only <short-sha>..HEAD` directly in standalone mode, or delegated to `code-worker` when a Master guard restricts shell/git); delegate an incremental refresh—or initial creation from `../../assets/project-template/CODEBASE.md` on an unfamiliar existing, handed-over, or multi-module repo—to `code-worker` rather than scanning blindly in Master context. Keep `CODEBASE.md` optional on empty greenfield repos and distinct from `research/ARCH.md`. If specific code behavior, interfaces, data schemas, or baselines remain unknown, delegate bounded read-only inspection. Never guess interfaces, schemas, or baselines, and keep registered baseline/reference sources immutable (distinguished from mutable working or handed-over project code).
2. **Focused Clarification.** Ask only high-leverage questions about consequential ambiguity: goals, constraints, public interfaces, edge cases, or open scientific/protocol choices. Reuse decisions already recorded.
3. **Draft the Specification.** Fill the template below. In software mode, omit the Research-only block. In research mode, state falsifiable hypotheses, claim boundaries, and locked vs open protocol choices explicitly.
4. **Pre-Approval Adversarial Gate.** Before presenting the draft for operator approval:
   - If the spec introduces a **new research idea, hypothesis, mechanism, or transferred method**, run [research-red-team](../research-red-team/SKILL.md) first so novelty, mechanism, and defeaters survive challenge before locking the spec.
   - If the spec **locks a scientific protocol, reproduction/benchmark contract, evaluation metric, or high-risk architecture**, run [research-interrogate](../research-interrogate/SKILL.md) with 1–2 independent reviewers (e.g., `evaluation-reviewer`, `biology-reviewer`, or `code-reviewer`) to attack leaky metrics, split/data blind spots, and missing failure modes.
   - For routine, low-risk software specs, skip external interrogation and self-check that every acceptance criterion is concrete, falsifiable, and non-gameable.
5. **Hard Stop.** Resolve or record any open findings and blocking questions, save the draft, and **STOP for explicit operator approval** before [planning](../plan/SKILL.md). Never generate a task plan or write implementation code during `spec`.

## Specification Template

```markdown
# <Title>

- **Status:** DRAFT | APPROVED
- **Mode:** software | research
- **References:** <AGENTS.md / CLAUDE.md / RESEARCH.md / experiment contract / issue links>

## Objective & Outcome
<Concrete problem statement and observable end state.>

## Current Behavior / Baseline
<Grounded summary of existing code/behavior or immutable baseline paper/code/metrics with file paths.>

## In Scope
- <Concrete deliverable or capability>

## Non-Goals (Out of Scope)
- <Explicit exclusion to prevent scope creep>

## Constraints & Interfaces
- <APIs, CLI flags, schemas, performance/runtime/compatibility constraints, invariants>

## Edge Cases & Failure Modes
- <Boundary inputs, error handling, backward compatibility; in research, include silent ML/data/biological failures such as leakage, shape/mask bugs, degenerate metrics, or label mismatch>

## Boundaries
- **Always:** <Invariants workers must enforce without asking (e.g., deterministic tests, immutable baselines)>
- **Ask First:** <Changes requiring operator approval (e.g., schema/API breaks, protocol/budget changes)>
- **Never:** <Hard prohibitions (e.g., modifying immutable sources, weakening gates, committing secrets)>

## Observable Acceptance Criteria
- [ ] <Measurable, non-gameable criterion stating what real artifact or behavior must be proven—not a trivial exit code alone>

## Open Questions
- <Blocking ambiguity needing operator decision before approval, or "None">
```

### Research-Mode Additions (include ONLY when `Mode: research`)

Append these three sections inside `research/SPEC.md`:

```markdown
## Research Question & Falsifiable Hypothesis
- **Question:** <Specific scientific or modeling question>
- **Hypothesis & Mechanism:** <Falsifiable claim and proposed biological/ML mechanism>
- **Discriminating Predictions:** <Observations that distinguish this mechanism from baselines/confounders>
- **Claim Boundary:** <Representation/assay readout limits; what biological or causal claims are NOT licensed>

## Evidence Outcomes
- **Supports:** <Required comparison vs baseline, direction, and meaningful-effect threshold>
- **Falsifies:** <Observation that refutes the hypothesis>
- **Inconclusive:** <Conditions under which evidence cannot decide (e.g., high variance, invalid run); negative and inconclusive results are valid outcomes>

## Locked vs Open Protocol Choices
- **Locked:** <Immutable sources/baselines, splits, leakage invariants, statistical unit, primary metric + uncertainty + meaningful-effect threshold, controls, compute budget>
- **Open (needs decision before plan/build):** <Protocol parameters still unresolved, or "None">
```

## Exit Gate

Present the saved spec path, a concise summary of key decisions, any `research-red-team` or `research-interrogate` findings resolved (or still open), and blocking open questions. **Stop and wait for explicit operator approval** before moving to [plan](../plan/SKILL.md).
