# Task contract

## Worker dispatch prompt

For spec-driven implementation, use an existing task ID from the accepted plan. If it is missing, report the gap and skip implementation. Use this kickoff for native dispatch or the bridge's `contract`.

```text
Read <path to accepted task file> and do task <id> only.
Biological claim: <one sentence from the plan, or N/A>.
Accept/Verify: <quote the task's acceptance and verification gates verbatim>.
Guidance: <optional links to the relevant skills and playbook sections>.
Do not <the specific thing that would waste the run>.
Stop at the verification gate and return candidate evidence to Master.
Report FAIL or INCONCLUSIVE if the gate does not pass.
Do not choose the next lever.
```

For bridge tasks, list the task file in `inputs` so the bridge fingerprints it. Give independent reviewers the original task ID, quoted gates, and candidate evidence pointers.

## Guidance for subagents

Preload the role's default `skills`. Share project files by path. Link to task-specific guidance so subagents can [read it on demand](../worker.md#find-guidance-during-the-task).

- **Native:** Include the role and worker contract source paths for relative links.
- **Bridge:** Optionally set `guides` with package-relative pointers, such as `skills/research-engineering-mode/playbooks/environment-setup.md#verify-the-runtime`. The bridge supplies the source paths.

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

Use the existing [bridge reference](provider-orchestration.md) for routing, scopes, and retries. Keep scientific claims, evidence, and decisions in the project artifacts.
