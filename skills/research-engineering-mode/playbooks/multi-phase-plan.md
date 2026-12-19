# Multi-phase research plan

1. Outline the intended outcome, current evidence, and consequential open decisions. Ask the operator focused questions and incorporate answers until the objective, scope, acceptance criteria, and applicable protocol or resource boundaries are clear. Delegate authorized discovery that informs those decisions.
2. Split the work into investigation, design, implementation, scientific execution, analysis, and handoff phases as needed.
3. Build a dependency graph. For each prerequisite, name the output or resource the downstream task needs. Mark ready independent tasks for concurrent dispatch before any result wait.
4. Write every executable task with `references/task-contract.md`.
5. Put design and reviewer gates before expensive runs.
6. Define phase exit states, evidence invalidation, pause points, and recovery paths.
7. Plan independent review for worker outputs and the final result. Choose scope, biology, evaluation, and reproducibility review according to the decisions and artifacts involved. Require an accepted red-team disposition for any novelty-bearing idea.

The operator accepts project-shaping decisions. Record those decisions and the task graph in the active plan before dispatching dependent work. The Master owns worker and reviewer dispatch, acceptance, and reporting.

