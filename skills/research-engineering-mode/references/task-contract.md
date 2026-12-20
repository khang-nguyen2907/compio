# Task contract

## Worker dispatch prompt

For spec-driven implementation, use an existing task ID from the accepted plan. If it is missing, report the gap and skip implementation. Use this kickoff for native dispatch or the bridge's `contract`.

```text
Read <path to accepted task file> and do task <id> only.
Accept/Verify: <quote the task's acceptance and verification gates verbatim>.
Guidance: <optional links to the relevant skills and playbook sections>.
Do not <the specific thing that would waste the run>.
Stop at the verification gate and return candidate evidence to Master.
Report FAIL or INCONCLUSIVE if the gate does not pass.
Do not choose the next lever.
```

Include `Biological/scientific claim: <one sentence from the plan>.` only in research mode when the plan declares one (omit in software mode).

For bridge tasks, list the task file in `inputs` so the bridge fingerprints it. Give independent reviewers a **Review Packet** containing the original task ID, task contract, biological/scientific claim (when applicable), quoted verbatim gates, `git diff`, worker evidence, and targeted blast-radius pointers (callers, interfaces, manifests, or configs).

## Review efficiency, profiles, and bounded revise loop

- **Diff-first, NOT diff-only:** reviewers start from the Review Packet and batch targeted reads in parallel, tracing callers, module boundaries, and silent domain, math, or architectural failure modes outside the diff (including ML/bio invariants in research code).
- **Review model profiles (`assets/model-policy.json`):**
  - `routine_review`: docs, skill prose, simple scope checks, and small mechanical re-verifications (target `4–6` tool steps).
  - `complex_review`: ML/math/tensor/training code, `biology-reviewer`, `evaluation-reviewer`, `reproducibility-reviewer`, and security or architecture changes (target `8–12` tool steps; full blast-radius tracing).
- **Fail-closed budget:** if a reviewer exhausts its turn budget before verifying required evidence, it must return `VERDICT: INCONCLUSIVE` (`REVIEW_BUDGET_EXCEEDED`) listing checked vs unchecked items—never relax standards or emit `PASS`.
- **Bounded code-mediated revise loop:** mechanical fixes within a locked contract and write scope may run up to `<= 2` `REVISE` rounds before escalating; escalate immediately to Master on `BLOCK`, `INCONCLUSIVE`, protocol/architecture/hypothesis issues, or max rounds. Master always owns final acceptance.

## Guidance for subagents

Preload the role's default `skills`. Share project files by path. Link to task-specific guidance so subagents can [read it on demand](../worker.md#find-guidance-during-the-task).

- **Native:** Include the role and worker contract source paths for relative links.
- **Bridge:** Optionally set `guides` with package-relative pointers, such as `skills/research-engineering-mode/playbooks/environment-setup.md#verify-the-runtime`. The bridge supplies the source paths.
- **Scientific MCPs and domain skills:** Before dispatching external research roles (`literature-worker`, `novelty-reviewer`, `biology-reviewer`), check which scientific MCP servers and domain search skills are available in the active host session (Claude Code, Codex, or Antigravity — e.g., Consensus, PubMed, OpenAlex, UniProt, ClinVar) and name the approved ones explicitly in the dispatch prompt. Keep offline code, scope, data, evaluation, and reproducibility roles free of unapproved external calls.

## Required task details

Every executable task declares:

- ID, objective, type, owner, and dependencies.
- Resource class: `CPU`, `GPU`, `MIXED`, or `EXTERNAL`.
- Inputs and immutable fingerprints.
- Expected outputs and canonical artifact locations.
- Pass, fail, and inconclusive gates.
- Verification tier and expected runtime.
- Independent reviewers and their gates, or an operator-approved `NONE` with a recorded rationale.
- Evidence invalidated by a change.
- Time, token, compute, storage, and external-service budget.
- Decisions the worker may make without the operator.

Verification tiers:

- `T0`: syntax, import, schema, and static checks.
- `T1`: targeted deterministic unit checks.
- `T2`: impacted integration checks.
- `T3`: small end-to-end smoke on representative data.
- `T4`: full relevant software suite at a phase or merge gate.
- `T5`: full accepted scientific protocol.

Do not use `T4` or `T5` as an inner-loop check. A task is not ready when a required field is absent.

Select review by consequence. Use code and scope for material changes, biology for biological interpretation, evaluation for metrics or splits, reproducibility for releases or scientific runs, and novelty review for novelty claims. Routine review can use one targeted check. Review exceptions must respect the locked plan and protocol.


## Provider-independent execution

Keep the same role, task ID, specification, and frozen inputs across provider attempts. Changing an objective, frozen input, gate, or protocol requires a revised task. A model switch changes the specification only when the protocol fixes the model.

Within the active provider, match each task to its `role_defaults` tier in `assets/model-policy.json` (`complex_implementation`, `simple_implementation`, `review`, `routine_review`, or `complex_review`) rather than letting lighter subagents inherit the Master's heavier model/effort. Bridge tasks can pass optional `model_profile` in the task JSON (overridable by explicit `models` or `efforts`), and the Master should verify effective subagent model/effort on quota-sensitive runs.

Use the existing [bridge reference](provider-orchestration.md) for routing, scopes, and retries. Keep scientific claims, evidence, and decisions in the project artifacts.
