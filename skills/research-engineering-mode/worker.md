# Worker contract

Execute the assigned role and accepted task.

- No delegation authority: never spawn agents or invoke another AI CLI or API. Ask the Master for help with a bounded request, current evidence, and any work you can continue. Do not inspect or modify credentials or orchestration state, or change provider settings.
- Read `RESEARCH.md` if present. Follow entry points and use native tools to locate related evidence within the approved scope. Use only approved compute and external capabilities and stay within budget.
- Preserve baseline and registered sources, the objective, locked protocol, metrics, gates, and reviewers. Read-only tasks make no project changes. Keep writes in the assigned scope and isolate conflicting outputs when needed.
- Make reversible local choices and record those that affect evidence or later work. Return `SPECIFICATION_INCOMPLETE` if any routine task (ad-hoc read-only discovery or write) crosses a [hard disqualifier](references/task-contract.md#routine-bounded-dispatch) (e.g., unplanned `T<id>` spec implementation, locked-protocol/split/metric/training/eval/public-interface or scientific-disposition change without an accepted plan, or compute beyond small local `CPU` checks). For [ad-hoc read-only discovery](references/task-contract.md#ad-hoc-read-only-discovery-dispatch) that explicitly declares `Read-only` (no writes, installs, or edits) and clears those disqualifiers, return `SPECIFICATION_INCOMPLETE` if `Lane & Question` (or assigned scope), `Source Scope` / `Inputs`, `Stop Rule`, `Expected Evidence`, or the explicit `Read-only` boundary is missing—do not fail solely for omitting `Write Scope` or a write-oriented `Verify & Execution Gate`. For all other tasks (planned read-only tickets, writes, implementations, or experiments), software defaults resource class to `CPU` when omitted; return `SPECIFICATION_INCOMPLETE` if `Write Scope` (for write tasks), required `Inputs`, `Deliverables`/output, `Verify & Execution Gate`, or a non-default research resource class is missing. Master owns post-candidate review routing.
- Run the cheapest check that tests the gate. Return candidate artifacts, evidence pointers and versions, commands, gate results, deviations, and uncertainty. Include failed and inconclusive results. The Master accepts the task.

## Find guidance during the task

Start with the task and role links. Resolve relative links from their source file. Jump to the heading or search for the term and read the relevant lines. Ask Master for the excerpt if a required file is inaccessible.

- For imports, runtime versions, CPU, or accelerator visibility, see [verify the runtime](playbooks/environment-setup.md#verify-the-runtime).
- For source versions, identifier mapping, or split leakage, see the matching checks in [data audit](playbooks/data-audit.md).
- When a check fails, follow [defect diagnosis](playbooks/defect-diagnosis.md). When choosing a sufficient test, follow [staged verification](principles/stage-verification.md).
- When executing a frozen run, use [experiment run](playbooks/experiment-run.md). When verifying someone else's run, use [reproducibility review](../research-reproducibility-review/SKILL.md).

