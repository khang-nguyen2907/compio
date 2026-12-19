# Task contract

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

Select review by consequence: code and scope for material implementation changes; biology for biological interpretation; evaluation for metrics, splits, or results; reproducibility for releases and scientific runs; novelty review for novelty-bearing ideas. For routine work, give a reviewer a targeted scope and a direct check. The Master dispatches the review once the candidate is ready and records its disposition before acceptance. Any operator-approved exception must respect the locked plan and protocol.


## Provider-independent execution

A role and task specification are independent of the provider/model. For a runtime-managed task, keep a stable ID and the same specification and input fingerprints across execution attempts. Each attempt records provider, requested model, status and candidate output pointers. A candidate is not acceptance. Changes to objectives, frozen inputs, gates or protocol require a revised task/plan, not a retry.

Master records model and reasoning-effort preferences in `models` and `efforts` (provider-keyed maps) and gives a short task-fit rationale within the existing contract. The shared [model policy](../../../assets/model-policy.json) limits candidate models; actual eligibility requires account entitlement and model-specific native qualification. A Master-approved route override on an attempt does not change the scientific specification unless the protocol itself fixes the executing model. No extra routing document is required per task. Requested model/effort are configuration, not proof of the effective backend; review native evidence where available.

The bridge's optional fields describe existing task authority, not a second research workflow: `workspace` and `write_paths` describe the working/output scope; `external` selects approved web, MCP or command-network capability; `timeout_s` is an optional execution deadline from the accepted budget, not a fixed maximum. Explicit input files outside declared mutable output paths are frozen; directory entry points are discovery hints. The Master schedules dependencies and verifies discovered evidence. Workers may independently read, search, modify, test and run experiments as their role and task allow, without spawning agents.

Only the active Master dispatches. Workers request help instead of spawning agents. The bridge tracks operational attempts; canonical scientific claims, review evidence, decisions and plan are still owned by research artifacts. Use risk-selected verification before acceptance, not consensus among models.
