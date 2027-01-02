# Optional provider bridge

> **Temporarily locked (standalone-only mode):** The optional cross-provider bridge (`scripts/compio.py`) is soft-locked by default and exits with `CROSS_PROVIDER_DISABLED` unless `COMPIO_ENABLE_BRIDGE=1` is set. In standalone sessions, delegate via native subagents and use [handoff](../../handoff/SKILL.md) across providers or sessions.

Use [installation and qualification](../../../docs/INSTALLATION.md) to configure the bridge. Run [compio.py](../../../scripts/compio.py) from the installed package.

## Authority and routing

- Use the launcher-issued command prefix with `--master-session` and verify authority with `verify-master`. Keep the prefix and registry capability private. The operator changes Master with `master PROVIDER --takeover`. Standalone native routes require their own qualified worker restrictions.
- Run `status --summary` at startup and before dispatch. Use `--probe` for current provider observations and full `status` for history. Check unresolved attempts, qualified capabilities, workload, and quota. The runtime rechecks eligibility and write conflicts when reserving an attempt. Native sessions appear only if registered.
- Choose a qualified provider, pinned model, and effort using the [model policy](../../../assets/model-policy.json), required tools, evidence needs, and budget. Tasks may set optional `model_profile` (`complex_implementation`, `simple_implementation`, `review`, `routine_review`, or `complex_review`) to resolve from `assets/model-policy.json` `role_defaults`, while explicit provider-keyed `models` and `efforts` still override. Record preferences in those fields and the rationale in the existing contract. Confirm effective execution from native evidence where available. Keep the approved data-sharing boundary.

## Dispatch and review

- Use one [task JSON](../../../assets/task-example.json) per assignment. Put the [spec-driven kickoff](task-contract.md#worker-dispatch-prompt) in `contract` when appropriate. Give the worker project paths in `inputs` and optional [guidance pointers](task-contract.md#guidance-for-subagents) in `guides`. Named input files outside writable paths are frozen. Directory inputs are navigation hints.
- Declare `workspace`, `write_paths`, approved `external` capabilities, and any `timeout_s` needed by the task budget. Use disjoint outputs for concurrent writes. Omitted write paths reserve the whole workspace. Separate worktrees or run directories where isolation is useful.
- Each `dispatch` waits for its worker. Start ready independent dispatches in separate background-capable tool sessions before waiting. A qualified provider can run multiple workers. Investigate unresolved attempts before issuing another dispatch for the same task.
- Dispatch review from candidate evidence and fingerprints in the approved workspace. Review tasks start before producer acceptance, so the unaccepted producer cannot be listed in the bridge's `dependencies`. Keep registry paths private. Inspect candidate outputs and required review before `accept --evidence`. Record the verdict and observed evidence, including valid negative results.
- Use `compio review-loop` to run `Worker -> deterministic checks -> parallel specialist reviewers -> bounded REVISE (<= 2 rounds)` without waking the Master LLM between mechanical fix cycles. It escalates immediately on `BLOCK`, `INCONCLUSIVE`, or max rounds, and always leaves final `accept` to Master.

## Resume

Explicit quota failure on a read-only attempt can fall back to another approved route. If a worker needs help, the Master delegates the missing work and reviews the result. For interrupted or partial work, inspect processes, checkpoints, and outputs before resuming. Use `dispatch --retry --resume-evidence` with the same spec and frozen inputs, and select an eligible route with `--provider`, `--model`, or `--effort` when needed. A change to locked protocol or inputs requires a revised task.
