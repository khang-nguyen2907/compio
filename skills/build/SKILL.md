---
name: build
description: Execute an approved spec-driven plan through parallel delegated implementation, adversarial independent review, and bounded revision, stopping research at each reviewed checkpoint.
---

# Build

Execute an approved [plan](../plan/SKILL.md) under the [Master workflow](../research-engineering-mode/SKILL.md). Master orchestrates, dispatches, reviews, and accepts; workers implement and verify without self-accepting.

## Prerequisite & Preflight Gate

1. Verify an operator-approved [spec](../spec/SKILL.md) and approved [plan](../plan/SKILL.md) exist. If either is missing or unapproved, report the gap and **stop**—never improvise tickets or gates.
2. Check repository/runtime state, reconcile any existing or interrupted attempts before resuming, and verify a clean starting state.
3. Read the plan's mode (`software` | `research`) and any operator scope restriction. Confirm ready tickets in the current wave have concrete `Inputs`, `Deliverables`, and `Verify Command` (no unresolved `<placeholder>` paths).

## Per-Task Execution Loop

1. **Route & Budget.** Select each ready ticket's worker role and within-provider model/effort tier (`complex_implementation` or `simple_implementation` from [model policy](../../assets/model-policy.json)). Dispatch all ready independent tickets with disjoint write scopes in parallel before waiting.
2. **Dispatch with Verbatim Contract.** Use the [worker dispatch prompt](../research-engineering-mode/references/task-contract.md#worker-dispatch-prompt) quoting the ticket ID, task file, `Write Scope`, `Inputs`, `Deliverables`, `Budget & Do Not`, `Verify Command`, `Execution Gate`, and (only when present on the ticket) `Scientific Claim` and `Scientific Target` verbatim. Require staged verification (`T0`/`T1` deterministic/TDD checks before heavier suites).
3. **Adversarial Independent Review & Bounded Revise.** **A green verify command from the worker is necessary, never sufficient**—workers can pass weak tests, mock real behavior, read stale inputs, or silently drop failing rows.
   - Build a **Review Packet** containing the ticket ID, verbatim contract, `Review Attack Focus` (sent to reviewers only—never leaked into the worker prompt), `Scientific Claim` / `Scientific Target` (when applicable), `git diff`, actual generated artifact/log paths (never worker prose summaries alone), and targeted blast-radius pointers.
   - Dispatch the assigned independent reviewer(s) using `routine_review` or `complex_review` (fail-closed turn budget; inspect real artifacts/diffs against the `Review Attack Focus`, tracing callers, boundaries, and silent domain, math, leakage, or architectural failure modes outside the diff).
   - For high-risk deliverables, contested findings, or suspiciously clean metrics, escalate to [research-interrogate](../research-interrogate/SKILL.md) across multiple independent lenses.
   - Prefer `compio review-loop` (passing `Review Attack Focus` in the reviewer contract) or an equivalent native `<= 2`-round revise loop within the locked contract and write scope for mechanical defects. **Never trigger `REVISE` merely because a valid experiment missed a `Scientific Target`** (`Execution Gate: VALID` with `Scientific Target: FALSIFIES` or `INCONCLUSIVE` is a valid scientific outcome, not a worker defect).
   - Escalate immediately on `BLOCK`, `INCONCLUSIVE (REVIEW_BUDGET_EXCEEDED)`, cheat/contract violation, or `> 2` revise rounds.
4. **Master Acceptance & Tracker Update.** Inspect candidate evidence and reviewer verdicts—**Master alone owns acceptance** (workers and reviewers never self-accept). Record acceptance, then update the tracker concisely:
   - **Software:** Mark the ticket `[x]` with evidence pointer in `tasks/todo.md` and update the Ticket Board status in `tasks/plan.md`.
   - **Research:** Update the Ticket Board status in `research/PLAN.md` with a concise 1-line link to canonical evidence (`REPRODUCTION.md`, metrics JSON, or finding report)—keep verbose logs and checksum tables out of `PLAN.md`.
   - If one branch is blocked, continue eligible unblocked work in parallel waves.

## Mode-Specific Execution & Completion

### Software Mode

- Execute the approved ticket graph wave-by-wave to completion **without asking routine per-task confirmation**.
- Keep each vertical slice clean and verified; run the phase-gate `T4` verification suite at completion.
- Report accepted tickets, exact verification commands/results, changed files, review dispositions, and any blockers or deferred risks.

### Research Mode

- Execute **ONLY the current approved round** through implementation, frozen train/eval, independent specialist review (`biology-reviewer`, `evaluation-reviewer`, `reproducibility-reviewer` as assigned), and `<ROUND>-REPORT`.
- **Checkpoint Interrogation:** Before closing `<ROUND>-REPORT` and presenting round conclusions to the operator, run [research-interrogate](../research-interrogate/SKILL.md) across relevant independent lenses to test confounders, alternative explanations, provenance integrity, and whether green metrics actually support the proposed decision.
- **Hard stop at the research checkpoint for operator discussion even when the plan already lists later rounds and all execution gates pass.**
- Report execution validity, baseline vs candidate metrics (with signed difference, uncertainty, statistical unit/repeats, meaningful-effect threshold, and `Scientific Target` outcome—never delta-only), error analysis, alternative explanations, interrogation findings, and the decision the evidence supports.
- Before starting any later round, apply [research checkpoint and amendment rules](../research-engineering-mode/references/research-checkpoints.md): record the operator's decision in the plan/decision log (and for bridge runs, present the exact operator-terminal `compio checkpoint` command), then apply any approved plan or spec amendments (invalidating only dependent evidence).

## Hard Stop & Escalation Triggers (Both Modes)

Stop the affected branch and escalate to the operator immediately if a task or fix requires:

- Changing the approved spec, public interface/architecture, or a `Never` boundary.
- Altering a locked scientific protocol, split, metric, threshold, immutable baseline/source, or material compute budget.
- Resolving suspected shortcutting, fabricated evidence, or a `Do Not` contract breach.
- Exceeding `2` revise rounds, or receiving `BLOCK` or `INCONCLUSIVE (REVIEW_BUDGET_EXCEEDED)` from an independent reviewer.
