# Compio implementation plan

Status: phases 0-8 implemented as the research-core foundation. Version 0.2 adds an optional local multi-provider bridge; live provider qualification remains a release gate.

## Goal

Build a portable research-engineering plugin for computational biology and bioinformatics. The Master acts as the operator's research collaborator and orchestrator. Workers perform technical tasks. The framework must support evidence-grounded investigation, clean reimplementation, literature review, hypothesis and experiment design, reviewed engineering execution, expensive ML runs, interruption, and unattended work.

## Source constraints

- Use pstack as the workflow reference, not as text to copy.
- Keep the portable Agent Skills format as the canonical skill format.
- Package skills under `skills/` with a root portable `plugin.json`.
- Add `.claude-plugin/plugin.json` and Claude agents for Claude Code.
- Add OpenAI metadata without duplicating the portable skill bodies.
- Keep project-specific state in `RESEARCH.md` and `research/`, not in the plugin.

## Phase 0. Inventory and architecture

Deliverables:

- [Compio capability map](docs/COMPIO_CAPABILITY_MAP.md) of upstream pstack features with `port`, `adapt`, `replace`, or `omit` decisions.
- Portable plugin layout.
- Naming and dependency rules.

Gate:

- Every pstack skill, playbook, principle, agent, and setup surface has a recorded disposition.
- No Cursor-only mechanism remains without an adapter or an explicit omission reason.

## Phase 1. Core control plane and project bootstrap

Deliverables:

- `research-engineering-mode` Master skill.
- Worker contract.
- Project setup skill.
- `RESEARCH.md` and canonical artifact templates.
- Evidence, writing, context-budget, representation-state, metric, and staged-verification principles.

Gate:

- A new project can bootstrap without modifying immutable baseline material.
- The Master can route a baseline question, delegate work, synthesize evidence, and return a readiness state.

## Phase 2. Baseline understanding and reproduction

Deliverables:

- Investigation, data audit, architecture trace, claim audit, evaluation audit, reproduction, defect diagnosis, runtime forensics, trace forensics, refactoring, prototype, and performance playbooks.
- Direct skills for how, why, teach, recall, reframe, and plain-language restatement.

Gate:

- A baseline can move from immutable sources to an evidence-backed reproduction specification.
- Paper, code, data, and metric contradictions remain visible.
- Implementation checks are separated from full scientific runs.

## Phase 3. Literature, hypotheses, and experimental design

Deliverables:

- Literature review across in-domain, outer-domain, and cross-domain sources.
- Incremental study of supplied reference papers and pinned code snapshots without rerunning baseline investigation.
- Idea cards, evidence grading, premise attack, hypothesis design, experiment design, ablation design, interpretability, and metric-selection workflows.
- Arena, swarm, and a dedicated research red-team gate for novelty, mechanism, evaluation validity, falsification, and value.

Gate:

- Each accepted idea names its mechanism, evidence, transfer risk, falsifying observation, controls, metrics, uncertainty, resource budget, and smallest informative experiment.
- A novelty-bearing idea has an independent red-team disposition before protocol or plan commitment.

## Phase 4. Spec-driven engineering and review

Deliverables:

- Multi-phase planning, research feature, pipeline defect, refactor, environment setup, data preparation, model implementation, evaluation implementation, and experiment-execution playbooks.
- Task schema with CPU/GPU/mixed resource class, dependencies, pass/fail/inconclusive gates, verification tier, and evidence invalidation.
- Code, scope, biology, evaluation, and reproducibility reviewers.

Gate:

- Workers cannot accept their own work.
- The Master dispatches independent review for worker candidates. Any operator-approved `NONE` requires a recorded rationale and must respect the locked plan and protocol.
- Full suites and full experiments do not run in inner loops.
- The Master accepts only evidence packages tied to the current code, data, config, and checkpoint fingerprints.

## Phase 5. Long-running orchestration

Deliverables:

- Autonomous run, research autopilot, experiment babysit, session pickup, pause safely, urgent plan amendment, and multi-project orchestration playbooks.
- Append-only decision log and unattended-authority policy.
- Idempotent resume and evidence-invalidation rules.

Gate:

- An interrupted run resumes without repeating accepted work or trusting stale evidence.
- When the operator is absent, the Master stays inside delegated scientific, compute, and external-action boundaries.
- Urgent work enters through an explicit plan amendment with blast-radius analysis.

## Phase 6. Utilities, correction, and verification maintenance

Deliverables:

- Help, prompt sharpening, task playback, catch-up, reflect, recurring-correction, verification-map creation and maintenance, decision logging, technical writing, and prose cleanup skills.
- Research-adapted principles covering design, execution, verification, concurrency, and meta-learning.

Gate:

- Repeated mistakes are encoded at the strongest practical layer.
- Verification maps identify the cheapest direct check for each behavior and its cost.
- Help routes users without starting expensive work.

## Phase 7. Claude Code and Codex packaging

Deliverables:

- Root portable `plugin.json`.
- Claude `.claude-plugin/plugin.json` and `agents/` definitions.
- OpenAI-compatible metadata and onboarding skill.
- `CLAUDE.md` and `AGENTS.md` project bootstrap templates.
- Installation and validation instructions derived from official documentation.

Gate:

- Every `SKILL.md` passes frontmatter and link validation.
- Claude plugin paths use the official plugin layout.
- OpenAI portable paths stay inside the plugin root and use `skills/` discovery.
- Platform adapters contain no duplicated research workflow logic.

## Phase 8. Behavioral verification

Deliverables:

- Static validator for manifests, skill frontmatter, links, dependencies, artifact references, and forbidden placeholders.
- Activation and behavior eval cases for every skill family.
- End-to-end dry runs for baseline investigation, reproduction planning, literature-to-experiment design, reviewed implementation, interruption/resume, and unattended execution.
- Traceability matrix from agreed requirement to skill, playbook, principle, template, or test.

Gate:

- Direct, indirect, incomplete, negative-trigger, and edge-case evals exist for each user-facing skill.
- No eval relies only on keyword matching.
- The framework never claims scientific proof from a software check or reports a metric delta without its required context.

## Execution order

Complete phases in order. Parallelize independent files only within a phase. Do not begin the next phase until the current gate passes. Record deliberate omissions in the capability map rather than silently dropping pstack behavior.


## Phase 9. Provider-agnostic extension (0.2 pilot)

Accepted design: native interface, lightweight optional runtime, unified task management, centralized delegation, no recursive delegation, one switchable active Master. Preserve scientific integrity and proportional verification. No new scientific artifacts or unnecessary agent roles.

1. Qualify each official CLI, exact subscription configuration and worker restrictions on synthetic fixtures; block unqualified modes.
2. Update role entrypoints, constraints and task/worker contracts without rewriting scientific workflows.
3. Implement the local bridge as a control plane: task/role instructions and workspace pointers, provider probes, atomic task reservations without a per-provider slot cap, declared-output conflict detection, native task-authorized execution (including external research and long-running work), state/status, quota-aware fallback, evidence-gated continuation, and token-authorized Master transfer. Never make task workflows conform to an artificial adapter capability restriction.
4. First audit the bridge against the existing role contracts and playbooks: native file investigation, data/implementation verification, external literature, isolated run units, independent parallel tasks, assistance requests, partial-work continuation and long-running execution. Only then validate deterministic fake CLI regressions, actual native profile qualification and end-to-end research workflows. Do not claim live readiness from static/mocked checks.

Deferred: automatic Master supervisor, distributed scheduler, new database, dashboard, cross-provider native session synchronization and an independent GPU scheduler. Existing task-authorized native shell, scientific tools, remote/GPU execution paths and workflows are not removed; qualify the needed provider capability before dispatch. Expand orchestration only after pilot evidence.
