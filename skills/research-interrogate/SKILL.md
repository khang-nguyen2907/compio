---
name: research-interrogate
description: Adversarially challenge a spec, plan, deliverable, metric, or biological conclusion using independent reviewers to catch shortcuts, greenwashing, leakage, and weak evidence.
---

# Research interrogate

Run a structured adversarial challenge with independent reviewers whenever a green gate, draft plan, or scientific conclusion could hide shortcuts, silent failures, or ungrounded claims.

Use [research-red-team](../research-red-team/SKILL.md) instead when the primary decision is whether a **new research idea's** novelty, mechanism, evaluation validity, or value survives attack before entering a spec or plan.

## When to Invoke

1. **Pre-Approval (`spec` / `plan`):** Before locking a high-risk architecture, scientific protocol, reproduction/benchmark contract, or compute-heavy/multi-wave ticket plan.
2. **High-Risk Deliverable (`build`):** When a delegated ticket has high cheat or greenwash surface (custom metrics, splits, evaluation scripts, complex refactors, or suspiciously clean numbers).
3. **Research Checkpoint (`<ROUND>-REPORT`):** Before presenting round conclusions, dispositions, or next-round recommendations to the operator.

## Interrogation Protocol

1. **Freeze a neutral packet.** Give reviewers the exact artifact(s), verbatim acceptance/execution contract, `Inputs`, `Review Attack Focus`, and actual output/log paths—**never** pass the author's preferred conclusion or desired verdict. Keep the author out of all reviewer roles.
2. **Select 1–3 risk-matched lenses.** Choose only the independent roles that match the risk (`code-reviewer`, `scope-reviewer`, `evaluation-reviewer`, `reproducibility-reviewer`, `biology-reviewer`) to protect token budget without lowering rigor.
3. **Attack concrete failure & anti-cheat vectors.** Instruct reviewers to verify real files, diffs, and logs (never worker summaries alone) for:
   - **Green-gate illusions:** tautological or self-authored trivial tests, mocked-away real behavior, checks that test file presence rather than content/schema, or silent filtering of NaNs/outliers/failing rows.
   - **Provenance & contract cheats:** reading stale/cached/wrong inputs, unmodified baseline weights reported as newly trained, unresolved `<placeholder>` paths, or unauthorized edits to immutable sources/thresholds.
   - **Scientific & evaluation validity:** split or homology leakage, unnormalized or mismatched metrics, cherry-picked subsets, missing uncertainty or wrong statistical unit, confounders/alternative explanations, or claims exceeding assay/representation boundaries.
   - **Spec/plan loopholes (pre-approval):** conflating `Execution Gate` with `Scientific Target`, epic-sized tickets hiding unverified steps, or missing `Budget & Do Not` guardrails.
4. **Require evidence-bound findings only.** Discard performative criticism or speculation. Every kept finding must cite a file/line, artifact value/hash, diff hunk, or runnable check, classified as:
   - `FATAL`: invalidates approval, acceptance, or conclusion (must fix or reject) -> emit `VERDICT: BLOCK`.
   - `REPAIRABLE`: bounded defect with a concrete fix within scope -> emit `VERDICT: REVISE`.
   - `UNVERIFIED`: required evidence is missing or reviewer budget was exhausted (fail closed; never emit `PASS`) -> emit `VERDICT: INCONCLUSIVE`.
   - No kept findings -> emit `VERDICT: PASS`.
5. **Master adjudication.** Every reviewer ends with an explicit terminal `VERDICT:` line (`PASS`, `REVISE`, `BLOCK`, or `INCONCLUSIVE`). Master resolves reviewer conflicts, rejects ungrounded nitpicks, assigns bounded revisions for `REPAIRABLE` defects, and blocks or escalates `FATAL` / protocol-level conflicts to the operator.
