---
name: build
description: Execute an approved spec-driven plan through parallel delegated implementation, independent review, and bounded revision, stopping research at each reviewed checkpoint.
---

# Build

Execute an approved [plan](../plan/SKILL.md) under the [Master workflow](../research-engineering-mode/SKILL.md). Master orchestrates, dispatches, reviews, and accepts; workers implement and verify without self-accepting.

## Prerequisite & Preflight Gate

1. Verify an operator-approved [spec](../spec/SKILL.md) and approved [plan](../plan/SKILL.md) exist. If either is missing or unapproved, report the gap and **stop**—never improvise tasks or gates.
2. Check repository/runtime state, reconcile any existing or interrupted attempts before resuming, and verify a clean starting state.
3. Read the plan's mode (`software` | `research`) and any operator scope restriction. Identify all ready independent tasks in the current wave.

## Per-Task Execution Loop

1. **Route & Budget.** Select each ready task's worker role and within-provider model/effort tier (`complex_implementation` or `simple_implementation` from [model policy](../../assets/model-policy.json)). Dispatch all ready independent tasks with disjoint write scopes in parallel before waiting.
2. **Dispatch with Verbatim Contract.** Use the [worker dispatch prompt](../research-engineering-mode/references/task-contract.md#worker-dispatch-prompt) quoting the original task ID, task file, write scope, biological/scientific claim (only when present in the plan), task-specific prohibitions, and acceptance/verification gates verbatim. Require staged verification (`T0`/`T1` deterministic/TDD checks before heavier suites).
3. **Independent Review & Bounded Revise.** When candidate evidence returns, build a **Review Packet** (task ID, contract, biological/scientific claim when present, verbatim gates, `git diff`, worker evidence, and targeted blast-radius pointers) and dispatch the assigned reviewer(s) using `routine_review` or `complex_review` (fail-closed turn budget; trace callers, boundaries, and silent domain, math, or architectural failures outside the diff — including ML/bio invariants in research code).
   - Prefer `compio review-loop` (or an equivalent bounded `<= 2`-round revise loop within the locked contract and write scope) so mechanical fixes do not waste Master turns.
   - Escalate immediately on `BLOCK`, `INCONCLUSIVE (REVIEW_BUDGET_EXCEEDED)`, or `> 2` revise rounds.
4. **Master Acceptance & Tracker Update.** Inspect candidate evidence and reviewer verdicts—**Master alone owns acceptance** (workers and reviewers never self-accept). Record acceptance, then update the tracker:
   - **Software:** Mark the task `[x]` with evidence pointer in `tasks/todo.md`.
   - **Research:** Move the task to Completed with evidence pointer in `research/PLAN.md`.
   - If one branch is blocked, continue eligible unblocked work in parallel waves.

## Mode-Specific Execution & Completion

### Software Mode

- Execute the approved task graph wave-by-wave to completion **without asking routine per-task confirmation**.
- Keep each vertical slice clean and verified; run the phase-gate `T4` verification suite at completion.
- Report accepted tasks, exact verification commands/results, changed files, review dispositions, and any blockers or deferred risks.

### Research Mode

- Execute **ONLY the current approved round** through module implementation, frozen train, frozen eval, independent specialist verification (`biology-reviewer`, `evaluation-reviewer`, `reproducibility-reviewer` as assigned), and `<ROUND>-REPORT`.
- **Hard stop at the research checkpoint for operator discussion even when the plan already lists later rounds and all execution gates pass.**
- Report execution validity, baseline vs candidate metrics (with signed difference, uncertainty, statistical unit/repeats, meaningful-effect threshold, and gate outcome—never delta-only), error analysis, alternative explanations, and the decision the evidence supports.
- Before starting any later round, apply [research checkpoint and amendment rules](../research-engineering-mode/references/research-checkpoints.md): present the exact operator-terminal `compio checkpoint` command, record the operator's decision, and apply any approved plan or spec amendments (invalidating only dependent evidence).

## Hard Stop & Escalation Triggers (Both Modes)

Stop the affected branch and escalate to the operator immediately if a task or fix requires:

- Changing the approved spec, public interface/architecture, or a `Never` boundary.
- Altering a locked scientific protocol, split, metric, threshold, immutable baseline/source, or material compute budget.
- Exceeding `2` revise rounds, or receiving `BLOCK` or `INCONCLUSIVE (REVIEW_BUDGET_EXCEEDED)` from an independent reviewer.
