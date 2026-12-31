---
name: plan
description: Turn an approved specification into atomic, independently verifiable tickets, parallel waves, adversarial review contracts, and research checkpoints.
---

# Plan

Decompose an operator-approved [spec](../spec/SKILL.md) into atomic, executable tickets with frozen inputs, disjoint write scopes, anti-cheat verification gates, and targeted independent review.

## Prerequisite Gate

Require an operator-approved [spec](../spec/SKILL.md). If the spec is missing or still `DRAFT`, report the gap and **stop**—never invent acceptance gates or plan from an unapproved draft.

## Preflight Discovery

Master reads the approved `SPEC`, `RESEARCH.md`, and short canonical docs (`DATA.md`, `ARCH.md`, `EVAL.md`) when present, plus 1–2 short code files directly when sufficient. If `CODEBASE.md` is present, read it for orientation and check its `Indexed @ <short-sha>` header against live `HEAD` (`git diff --name-only <short-sha>..HEAD` directly in standalone mode, or delegated to `code-worker` when a Master guard restricts shell/git); delegate an incremental refresh—or initial creation from `../../assets/project-template/CODEBASE.md` on an unfamiliar existing, handed-over, or multi-module repo—to `code-worker` rather than scanning blindly in Master context (keeping `CODEBASE.md` optional on empty greenfield repos and distinct from `research/ARCH.md`). Dispatch only the discovery workers whose work applies—read-only **`code-explorer`** when locking concrete paths, entry points, or configs requires a multi-file interface/config map with `file:line` pointers, and **`data-worker`** when dataset/data probes are needed for verified empirical counts, splits, and edge cases—**in parallel when both apply** before drafting the plan (pure software plans with no dataset omit `data-worker`). Never pull dozens of raw code files or shell data probes into Master context; spot-check only specific `file:line` slices as needed.

## Mode & Artifacts

- **Software mode:** Write `tasks/plan.md` (header, Ticket Board, architecture, waves, risks, ticket cards) **and** `tasks/todo.md` (executable `[ ]`/`[x]` checklist queue synchronized with ticket IDs). Keep it lightweight (default `CPU`; omit research-only fields).
- **Research mode:** Write `research/PLAN.md` (linked spec/protocol, top Ticket Board, waves, research checkpoints, atomic ticket cards, and concise completion/amendment pointers). Keep verbose run logs, checksums, and VRAM/metric tables in canonical reports or manifests (e.g., `research/REPRODUCTION.md`, run JSONs)—never bloat `PLAN.md` into an execution audit dump.
- Reuse existing active plans and checklists. When revising, preserve active and accepted entries. Delegate needed discovery and any plan edits outside the Master's allowed paths.

## Decomposition Rules

- **Atomic tickets, not epics:** Split work into small, independently verifiable tickets (thin end-to-end slices in software; isolated infra, data, code, single-stage train/eval, and synthesis tickets in research). Never bundle independent GPU jobs or combine data/infra staging with scientific analysis inside one ticket.
- **Minimal dependencies & parallelism:** Add a dependency only when an output, shared interface, or overlapping file write requires ordering. Keep independent tickets parallelizable with disjoint `Write Scope`.
- **Two-layer verification (anti-cheat & anti-greenwash):**
  - Separate **Execution Validity (`Execution Gate`)** from **Scientific / Metric Outcome (`Scientific Target`)**. A valid experiment that misses a benchmark threshold or refutes a hypothesis **passes `Execution Gate`** (`VALID`) and records `FALSIFIES` (or `NOT_REPRODUCED` in reproduction playbooks) truthfully—never tie ticket `PASS/FAIL` to hitting a numerical target, which incentivizes workers to chase numbers.
  - Lock concrete `Inputs`, `Deliverables`, and `Verify Command`—forbid `<placeholder>` paths in ready tickets. If a path is unknown until an earlier task completes, have that upstream ticket write a deterministic manifest path or mark the downstream ticket `BLOCKED_ON_INPUT`.
  - Pair every reviewed ticket with an explicit **`Review Attack Focus`** naming the concrete shortcut, cheat vector, or silent failure mode the independent reviewer must probe on real artifacts.
- **Tiered routing & review:** Assign worker and reviewer model profiles from [model policy](../../assets/model-policy.json) (`complex_implementation` vs `simple_implementation`; `complex_review` vs `routine_review`) and match specialist reviewers to risk (`code-reviewer`, `scope-reviewer`, `reproducibility-reviewer`, and in research `biology-reviewer`, `evaluation-reviewer`).
- **Staged verification:** Use `T0`–`T3` for inner-loop task checks (`T0` static/schema, `T1` targeted unit/TDD, `T2` impacted integration, `T3` small smoke). Reserve `T4` (full software suite) for phase/merge gates and `T5` (full scientific protocol) for frozen experiment tasks. See [dispatch contract](../research-engineering-mode/references/task-contract.md).

## Plan Structure

Include these top-level sections in `tasks/plan.md` or `research/PLAN.md`:

1. **Header:** Link the approved spec, declare `Mode: software | research`, and record status (`DRAFT` | `APPROVED`).
2. **Ticket Board:** Scannable summary table (`ID | Type | Status | Owner | Depends | Checkpoint | Verify Tier | Reviewers | Evidence`) updated concisely as tickets complete (keep `Completed` notes to 1–2 lines pointing to canonical reports/manifests).
3. **Architecture & Interface Decisions:** Locked design choices, shared schemas/interfaces, and invariants.
4. **Dependency Graph & Parallel Waves:** Ordered waves showing parallel dispatch slots and synchronization barriers.
5. **Risks, Blast Radius & Rollback:** High-risk boundaries, impacted callers/artifacts, and rollback or invalidation strategy.
6. **Ticket Breakdown:** Atomic ticket cards using the template below (plus synchronized `[ ] <ID> — <title>` queue in `tasks/todo.md` for software mode; in research mode also include **Research Checkpoints** and concise **Completed & Amendments** pointers).

## Standard Ticket Template

Use this structure for every executable ticket in `tasks/plan.md` and `research/PLAN.md`:

```markdown
### <ID>: <Short imperative title>
- **Spec Ref:** <Spec path + section/criterion>
- **Owner / Profile:** `<role>` / `complex_implementation | simple_implementation`
- **Depends / Wave:** `<ID, ... | None>` | Wave `<N>` *(Research: add **After Checkpoints:** `["<R1>"]` if gated)*
- **Write Scope:** `<explicit files/dirs>`
- **Inputs:** `<exact frozen files, commits, configs, or upstream manifests — no placeholders in ready tickets>`
- **Steps:**
  - <Concrete action 1>
  - <Concrete action 2>
- **Deliverables:** `<exact output file paths + required schema/columns/fields>`
- **Budget & Do Not:** `<CPU|GPU|MIXED|EXTERNAL>`, `<walltime/compute cap>`; Do not `<specific forbidden shortcuts, mocks, or boundary violations>`
- **Verify Command & Tier:** `<exact runnable command verifying real artifact content>` (`T0`–`T5`)
- **Execution Gate:** `VALID:` <deliverables, schema, and invariants verified> | `INVALID:` <crash, missing output, or contract violation> | `INCONCLUSIVE:` <infra/timeout/env block>
- **Independent Review:** `<reviewer role(s)>` (`routine_review | complex_review`) — or operator-approved `NONE` with recorded rationale
- **Review Attack Focus:** `<specific cheat vector, shortcut, leakage, or silent failure mode the reviewer must inspect on real artifacts>`
```

**Scientific / Experiment Tickets only (Research mode):** Add these two fields **only** on experiment, evaluation, or scientific analysis tickets—omit them on software tickets and on non-scientific infra, environment, data-staging, or tooling tickets:

- **Scientific Claim:** `<one-sentence claim + assay/representation boundary>`
- **Scientific Target:** `SUPPORTS:` `<comparison + threshold + uncertainty>` | `FALSIFIES:` `<refuting observation>` | `INCONCLUSIVE:` `<undecidable condition>` *(evaluated after `Execution Gate: VALID`; a valid negative or inconclusive outcome completes the ticket)*

## Research-Mode Rounds & Checkpoints

When `Mode: research`:

- Group one or more modules into a question-driven round (e.g., `R1`) with a frozen train/eval protocol, explicit compute budget, and concrete input/output file paths for fingerprinting (kept separate from mutable plan trackers).
- End each round with a reviewed report ticket (`<ROUND>-REPORT`) assigned a checkpoint ID (e.g., `R1`) and record the exact scientific or engineering decision the report must inform.
- Tag all later-round tickets (e.g., `R2-*`) with `After Checkpoints: ["R1"]` so execution stops after `<ROUND>-REPORT` even if all execution gates pass.
- Follow [research checkpoints](../research-engineering-mode/references/research-checkpoints.md) for bridge fields, fingerprinting, and amendment rules.

## Pre-Approval Interrogation Gate

Before presenting a **protocol-locking, compute-heavy, or multi-wave plan** to the operator, run a focused [research-interrogate](../research-interrogate/SKILL.md) check (1–2 independent reviewers) attacking the ticket set for:

- Weak or gameable `Verify Command` checks (e.g., file existence or self-written trivial tests without real artifact/behavior assertions).
- Unresolved `<placeholder>` inputs/paths or vague prose deliverables.
- Conflated `Execution Gate` vs `Scientific Target` that could incentivize chasing metrics.
- Missing `Budget & Do Not` guardrails or epic-sized tickets that should be split.

Resolve fatal loopholes before requesting operator approval. Routine low-risk single-wave software plans may skip external interrogation with a direct self-check.

## Exit Gate

Present the plan (and `tasks/todo.md` in software mode), highlighting the Ticket Board, parallel waves, `research-interrogate` findings resolved (or open), review coverage, and any risks or research checkpoints. **Stop and wait for explicit operator approval** before [building](../build/SKILL.md).
