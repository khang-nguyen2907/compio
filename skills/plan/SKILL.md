---
name: plan
description: Turn an approved specification into atomic, independently verifiable tasks, parallel waves, model/review assignments, and research checkpoints.
---

# Plan

Decompose an operator-approved [spec](../spec/SKILL.md) into an executable, reviewable plan with stable task IDs, disjoint write scopes, and deterministic verification gates.

## Prerequisite Gate

Require an operator-approved [spec](../spec/SKILL.md). If the spec is missing or still `DRAFT`, report the gap and **stop**—never invent acceptance gates or plan from an unapproved draft.

## Mode & Artifacts

- **Software mode:** Write `tasks/plan.md` (architecture, locked decisions, dependency graph, risks, full task breakdown) **and** `tasks/todo.md` (executable `[ ]`/`[x]` checklist queue synchronized with task IDs). Keep it clean and lightweight (default `CPU`; omit research-only fields).
- **Research mode:** Write `research/PLAN.md` (linked spec/protocol, question-driven rounds, dependency graph, research checkpoints, and active/completed task ledger).
- Reuse existing active plans and checklists. When revising, preserve active and accepted entries. Delegate needed discovery and any plan edits outside the Master's allowed paths.

## Decomposition Rules

- **Atomic vertical slices:** Split work into small, independently verifiable units (thin end-to-end slices in software; isolated data, model, eval, train, and report units in research) so each task leaves the repository clean, testable, and rollback-friendly.
- **Minimal dependencies & parallelism:** Add a dependency only when an output, shared interface, or overlapping file write requires ordering. Keep independent tasks parallelizable with disjoint `Write Scope`.
- **Tiered routing & review:** Assign worker and reviewer model profiles from [model policy](../../assets/model-policy.json) (`complex_implementation` vs `simple_implementation`; `complex_review` vs `routine_review`) and match specialist reviewers to risk (`code-reviewer`, `scope-reviewer`, `reproducibility-reviewer`, and in research `biology-reviewer`, `evaluation-reviewer`).
- **Staged verification:** Use `T0`–`T3` for inner-loop task checks (`T0` static/schema, `T1` targeted unit/TDD, `T2` impacted integration, `T3` small smoke). Reserve `T4` (full software suite) for phase/merge gates and `T5` (full scientific protocol) for frozen experiment tasks. See [dispatch contract](../research-engineering-mode/references/task-contract.md).

## Plan Structure

Include these top-level sections in `tasks/plan.md` or `research/PLAN.md`:

1. **Header:** Link the approved spec, declare `Mode: software | research`, and record status (`DRAFT` | `APPROVED`).
2. **Architecture & Interface Decisions:** Locked design choices, shared schemas/interfaces, and invariants.
3. **Dependency Graph & Parallel Waves:** Ordered waves showing which tasks can dispatch in parallel and where synchronization occurs.
4. **Risks, Blast Radius & Rollback:** High-risk boundaries, impacted callers/artifacts, and rollback or invalidation strategy.
5. **Task Breakdown:** Complete task entries using the template below (plus synchronized `[ ] <ID> — <title>` queue in `tasks/todo.md` for software mode).

## Standard Task Entry Template

Use this structure for every executable task in `tasks/plan.md` and `research/PLAN.md` (keep `tasks/todo.md` as the synchronized `[ ] <ID> — <title>` checklist queue):

```markdown
### <ID>: <Short imperative title>
- **Spec Ref:** <Spec path + section/criterion>
- **Owner Role / Model Profile:** `<role>` / `complex_implementation | simple_implementation`
- **Dependencies:** `<ID, ...>` or `None` *(Research: add **After Checkpoints:** `["<R1>"]` if gated)*
- **Parallelizable:** `yes | no`
- **Resource Class:** `CPU` *(default for software)* | `GPU` | `MIXED` | `EXTERNAL`
- **Write Scope:** `<explicit files/dirs>`
- **Expected Output:** `<concrete files, artifacts, or state changes>`
- **Acceptance Gate:** `PASS:` <condition> | `FAIL:` <condition> | `INCONCLUSIVE:` <condition>
- **Exact Verify Command & Tier:** `<exact runnable command>` (`T0`–`T5`)
- **Independent Reviewer(s) & Profile:** `<reviewer role(s)>` (`routine_review | complex_review`) — or operator-approved `NONE` with recorded rationale
```

In research mode, add **Biological/Scientific Claim:** `<one-sentence claim + boundary>` (and **After Checkpoints:** `["<R1>"]` when checkpoint-gated). Omit both in software mode.

## Research-Mode Rounds & Checkpoints

When `Mode: research`:

- Group one or more modules into a question-driven round (e.g., `R1`) with a frozen train/eval protocol, explicit compute budget, and concrete input/output file paths for fingerprinting (kept separate from mutable plan trackers).
- End each round with a reviewed report task (`<ROUND>-REPORT`) assigned a checkpoint ID (e.g., `R1`) and record the exact scientific or engineering decision the report must inform.
- Tag all later-round tasks (e.g., `R2-*`) with `after_checkpoints: ["R1"]` so execution stops after `<ROUND>-REPORT` even if all execution gates pass.
- Follow [research checkpoints](../research-engineering-mode/references/research-checkpoints.md) for bridge fields, fingerprinting, and amendment rules.

## Exit Gate

Present the plan (and `tasks/todo.md` in software mode), highlighting parallel waves, review coverage, and any risks or research checkpoints. **Stop and wait for explicit operator approval** before [building](../build/SKILL.md).
