# Compio user guide

## 1. Mental model

You work with one Master. The Master has two inseparable roles:

1. **Research collaborator:** discusses the scientific question, teaches concepts, challenges assumptions, explains evidence, and helps you make project-shaping decisions.
2. **Orchestrator:** selects workflows, dispatches bounded work to subagents, requests independent review, inspects evidence, and decides whether a task is accepted.
         
The Master starts with a quick planning pass. For routine execution, it presents a short plan and dispatches ready independent tasks before waiting for results. For larger work, it asks focused questions until consequential decisions are clear and records the full plan. As workers return candidates, the Master dispatches independent reviewers, collects their findings, and reports accepted results to you. Only the active Master may spawn agents; workers and reviewers report back to it.

Compio ships as one unified package (`54` skills, `12` agents) organized into two logical layers so general software projects do not carry computational biology boilerplate:

| Layer | Agents | Skill families | Key artifacts |
|---|---|---|---|
| **Core Engineering Engine** (5 agents) | `code-worker`, `code-explorer`, `code-reviewer`, `scope-reviewer`, `reproducibility-reviewer` | `spec-driven-development` (`spec`, `plan`, `build`), control plane & handoff (`research-engineering-mode`, `research-help`, `customize-research-mode`, `handoff`), explanation, design & challenge (except `research-red-team`), core review (`research-code-review`, `research-scope-review`, `research-reproducibility-review`, `research-constraint-review`), verification/TDD, writing | `SPEC.md`, `tasks/plan.md`, `tasks/todo.md`, `HANDOFF.md`, optional `CODEBASE.md` |
| **CompBio Research Domain Pack** (7 agents) | `biology-reviewer`, `data-worker`, `evaluation-reviewer`, `experiment-worker`, `literature-worker`, `novelty-reviewer`, `paper-analyst` | `research-setup`, `scientific-investigation` (13 skills), `research-red-team`, `research-biology-review`, `research-evaluation-review` | `RESEARCH.md`, `research/sources/SOURCES.tsv`, `research/SPEC.md`, `research/PLAN.md`, checkpoints, optional `CODEBASE.md` |

Within those layers, execution guidance has three depths:

| Layer | What it contains | Who selects it | What you need to remember |
|---|---|---|---|
| Skills | User-facing capabilities such as `spec`/`plan`/`build`, teaching, data audit, reproduction, and experiment design | You or the Master | Call one directly when you know the operation; otherwise describe the goal |
| Playbooks | Ordered internal workflows for a project state | Master | You normally do not call these by filename |
| Principles | Small conditional rules for evidence, metrics, shapes, budgets, testing, and execution | Master | They load only when their trigger applies |

`RESEARCH.md` is the project index in research mode (omitted in ordinary software projects). It routes the Master to canonical artifacts without forcing every artifact into context. Both modes also support an optional, SHA-stamped `CODEBASE.md` (`<= 120` lines target, created and incrementally refreshed via `git diff --name-only <short-sha>..HEAD` by a delegated `code-worker` for existing, handed-over, or multi-module repos; never auto-scaffolded on empty greenfield repos, and distinct from `research/ARCH.md`).

The optional local bridge enables cross-provider dispatch using the same agent role and task contract. Inspect registered state before dispatch and select eligible providers; the bridge reserves a slot and records results. Use [installation and qualification](INSTALLATION.md) to enable it. Standalone mode needs no bridge. A native worker is not a Master even if it is the root of a CLI session.

## 2. Quick start

### Start a new project (two paths)

Install the plugin first using [INSTALLATION.md](INSTALLATION.md), then pick the path that matches your project:

**Software project (Core Engineering Engine):**

1. Skip `research-setup` and `RESEARCH.md` (add optional `CODEBASE.md` via a delegated `code-worker` when onboarding an existing or multi-module repo).
2. Run `spec` in the Master session and approve `SPEC.md`.
3. Run `plan` and approve `tasks/plan.md` and `tasks/todo.md`.
4. Run `build` to execute the approved task graph with independent review to completion.

**Research project (CompBio Research Domain Pack):**

1. Invoke `research-setup` once.
2. Record the project goal, codebase configuration (`immutable_baseline_plus_new_code`, `immutable_baseline_plus_mutable_code`, or `mutable_handed_over_no_baseline`), and any immutable paper, code, supplement, checkpoint, and data paths in `RESEARCH.md` (and `research/sources/SOURCES.tsv` for frozen baselines; never register mutable working or handed-over project code as `B001`).
3. Begin with `research-engineering-mode` to investigate the baseline, or run `spec` → `plan` → `build` (which stops at each reviewed research checkpoint).

Example (research mode):

> Use research-engineering-mode. The baseline sources are listed in RESEARCH.md. Help me understand the paper before we decide whether it is ready for reproduction.

### Resume a session

Start from `HANDOFF.md` first and reconcile it against live git/disk state (run `compio status --summary` when `.compio/` bridge state is active, and delegate needed git/process checks to a worker in guarded bridge sessions). Do not read `handoffs/` archives by default; search `handoffs/INDEX.tsv` only for specific historical context. If `CODEBASE.md` is present, verify `Indexed @ <short-sha>` with `git diff --name-only <short-sha>..HEAD` plus `git status --short` (delegated to `code-worker` when Master shell/git is guarded) before relying on it, then open only the `RESEARCH.md`, `SPEC.md`, `PLAN.md`, or recent `DECISIONS.tsv` slices needed for the resume point.

### Ask a focused question

You do not need to name a skill:

> After mean pooling, what does each output dimension represent, what biological information is removed, and what consequence does that have for MHC-II prediction?

The Master should route this to `research-how` and the representation-state principle, then answer overview-first.

### Start executable work

Executable work requires a task contract with the objective, dependencies, resource class, inputs, outputs, gates, verification tier, review assignments, invalidation rules, budgets, and delegated authority. A clear routine request authorizes work within its stated scope. Project-shaping decisions need operator agreement.

For spec-driven implementation, the Master uses the [worker dispatch prompt](../skills/research-engineering-mode/references/task-contract.md#worker-dispatch-prompt) to point one worker to one task in the accepted plan. It quotes the gate verbatim and owns the review and next-task decision. Implementation waits for an accepted plan entry.

Use `spec`, then `plan`, then `build` in the active Master session. Approve the spec and plan before build. Software mode runs the approved task graph. Research mode runs through the current train, eval, and reviewed report, then pauses. After discussion, the operator approves continuation from a separate terminal. [Research checkpoints](../skills/research-engineering-mode/references/research-checkpoints.md)

> Create a reviewed plan to reproduce the baseline. Separate CPU and GPU tasks, define pass/fail/inconclusive gates, and do not run training yet.

Discussion, brainstorming, or a proposed idea does not authorize implementation or an experiment.

### Add one reference paper

Use `research-paper-study` for a supplied paper and optional code. It registers immutable sources, creates one paper card, maps the evidence to the baseline, and returns `REFERENCE_ONLY`, `IDEA_CREATED`, `CONTRADICTION_FOUND`, `NEEDS_MORE_EVIDENCE`, or `NOT_RELEVANT`. It does not require every paper to produce an idea.

## 3. User-facing skills

These skills may be invoked directly. When `research-engineering-mode` is active, the Master can route to them automatically.

### Control plane and project use

| Skill | Function | Typical use |
|---|---|---|
| `research-engineering-mode` | Runs the Master research-collaboration and orchestration contract | Any non-trivial research or engineering project work |
| `research-setup` | Creates core project state and source boundaries; entity artifacts appear only when real entities exist | Once at the start of a project |
| `research-help` | Identifies the appropriate skill, playbook, principle, or setup step without starting expensive work | When you do not know what to call |
| `customize-research-mode` | Encodes durable workflow preferences and repeated corrections into the framework | When your working style or framework rules change |
| `spec` | Turns a request into an approved software or research specification | Before planning non-trivial software or research work |
| `plan` | Breaks an approved spec into verifiable tasks, reviewers, resource classes, and research checkpoints | After spec approval, before building |
| `build` | Dispatches approved plan tasks to workers and independent reviewers, stopping at research checkpoints | Execute an operator-approved plan |
| `handoff` | Standalone 3-layer session handoff (`HANDOFF.md` rolling snapshot, `handoffs/INDEX.tsv` index, and `handoffs/*.md` archives) without requiring the bridge | Resetting a long Master session or switching providers (Claude Code, Codex, Antigravity) on software or research projects |

### Understanding and communication

| Skill | Function | Typical use |
|---|---|---|
| `research-how` | Explains mechanism, data flow, tensor states, operations, and consequences from evidence | “How does this module work?” |
| `research-why` | Recovers recorded rationale, tradeoffs, and design history | “Why did the authors choose this split or loss?” |
| `research-teach` | Teaches at progressive depth by combining only the needed how and why | Learn an unfamiliar biological, mathematical, or ML concept |
| `research-plain-language` | Rewrites the last technical explanation in concrete plain English without losing precision | When an explanation is too dense |
| `research-in-your-own-words` | Restates your goal, constraints, and success condition before work begins | Detect misunderstanding before planning |
| `research-recall` | Checks `HANDOFF.md` first (reconciled against live state), verifies optional `CODEBASE.md` freshness, and loads only needed artifact slices | Resume a project after time away |
| `research-catchup` | Reports what changed, why it matters, failures, decisions, and items waiting for you | Return after agents worked unattended |
| `research-reframe` | Supplies precise domain language and rewrites an informal problem statement | Turn a rough idea into technical language |
| `research-sharpen` | Makes a task more testable and technically precise without expanding its objective | Improve a vague research request |

### Baseline investigation and scientific work

| Skill | Function | Typical use |
|---|---|---|
| `research-data-audit` | Audits provenance, biological and statistical units, identifiers, preprocessing, splits, leakage, bias, and missingness | Before trusting or reproducing a dataset |
| `research-claim-audit` | Traces a claim to paper, code, data, and experiments and separates evidence from inference | Test whether a paper supports what it says |
| `research-evaluation-audit` | Audits metrics, implementations, splits, uncertainty, checkpoint rules, and claim alignment | Before trusting reported performance |
| `research-reproduce` | Reimplements and evaluates a baseline under a frozen reproduction specification | After baseline readiness is accepted |
| `research-paper-study` | Studies one supplied paper and optional pinned code, then maps its evidence and consequence to the baseline | Daily incremental paper reading |
| `research-literature-review` | Searches in-domain, outer-domain, and cross-domain evidence for a bounded decision | Find methods that address a known failure |
| `research-hypothesis-design` | Converts an observed failure and evidence into a falsifiable mechanism hypothesis | Before designing an experiment |
| `research-experiment-design` | Locks intervention, controls, metrics, uncertainty, gates, compute budget, and falsifier | Before any scientific run |
| `research-run-experiment` | Executes an already frozen experiment using isolated, fingerprinted units | Run accepted folds, seeds, or conditions |
| `research-interpretability` | Analyzes model interpretations while preserving association, attribution, counterfactual, and causal boundaries | Inspect attention, attribution, embeddings, or perturbations |
| `research-error-analysis` | Finds failure patterns and converts them into bounded mechanism hypotheses | After trustworthy predictions exist |
| `research-model-improvement` | Runs controlled hypothesis loops against a frozen baseline and meaningful-effect threshold | Improve one accepted target metric |
| `research-metric-audit` | Validates a number before it is reported or used for a decision | Check baseline, candidate, uncertainty, unit, threshold, and outcome |

### Design, challenge, and parallel exploration

| Skill | Function | Typical use |
|---|---|---|
| `research-architect` | Settles data contracts, representation states, interfaces, ownership, and verification boundaries | Before non-trivial implementation |
| `research-arena` | Compares independent candidate designs or hypotheses under one evidence contract | Choose among credible alternatives |
| `research-swarm` | Fans out independent workstreams and reconciles them into one evidence report | Parallel literature lanes or independent investigations |
| `research-interrogate` | Adversarially challenges a claim, protocol, plan, implementation, or interpretation | Stress-test a consequential decision |
| `research-red-team` | Tries to defeat an idea's novelty, mechanism, evaluation validity, and value before commitment | Before a novelty-bearing idea enters experiment design or planning |
| `research-blast-radius` | Finds code, data, experiments, artifacts, and conclusions invalidated by a proposed change | Before changing a shared contract |
| `research-figure-it-out` | Designs an auditable workflow when no existing playbook fits | Large unusual task with unclear method |
| `research-protocol-statechart` | Models legal task, experiment, or evidence transitions and recovery paths | Complex ordering, retry, resume, or invalidation logic |

### Independent review

| Skill | Function | Typical use |
|---|---|---|
| `research-code-review` | Reviews correctness, maintainability, boundaries, hidden state, and verification gaps | Candidate code change |
| `research-scope-review` | Detects missing required work and unauthorized expansion | Every accepted implementation task |
| `research-biology-review` | Reviews biological identities, assumptions, controls, interpretations, and claims | Biology-bearing changes or conclusions |
| `research-evaluation-review` | Reviews split, unit, metrics, uncertainty, controls, and claim alignment | Evaluation or result changes |
| `research-reproducibility-review` | Checks whether code or an experiment can be rerun from recorded fingerprints and commands | Reproduction, milestone, or scientific run |
| `research-constraint-review` | Finds comments or checks that merely state unverified constraints instead of enforcing them | Code and artifact quality review |

Reviewers return `PASS`, `REVISE`, or `BLOCK`. A reviewer does not accept the task. The Master makes the acceptance decision after inspecting the evidence and all required reviews.

Review depth follows the consequence of the task. Routine candidates receive a targeted independent check. Material code, biological claims, evaluation results, releases, scientific runs, and novelty claims use matching independent reviewers. An exception requires the operator's approval and a rationale in the accepted plan.

### Verification, correction, and durable learning

| Skill | Function | Typical use |
|---|---|---|
| `research-tdd` | Uses a direct deterministic failing test before a research-software fix (avoiding redundant full-suite reruns without weakening coverage) | Regressions and deterministic behaviors, not scientific hypotheses |
| `create-research-verification` | Creates a map from behaviors and scientific contracts to the most direct decisive checks | Establish project verification strategy |
| `maintain-research-verification` | Updates that map after code, data, protocol, or artifact changes | Prevent stale verification |
| `create-invariant-verification` | Creates a stronger project-local check for a costly invariant ordinary examples cannot cover | High-risk state, schema, or protocol invariant |
| `maintain-invariant-verification` | Reconciles invariant checks after structural or protocol changes | Keep formal checks aligned |
| `research-correct` | Converts repeated agent errors into structural prevention | Same failure has recurred |
| `research-reflect` | Extracts durable lessons and selects the smallest justified framework edit | After a meaningful completed task |
| `research-decision-log` | Records evidence-linked consequential decisions in append-only form | Long, interrupted, or unattended work |

### Writing

| Skill | Function | Typical use |
|---|---|---|
| `research-technical-writing` | Writes technical artifacts, specifications, plans, and review reports with concrete decision value | Any canonical research artifact |
| `research-unslop` | Removes filler, repetition, vague claims, and abstract AI language without changing evidence | Final pass on substantive prose |

## 4. Internal principles

Principles are internal reference documents under `skills/research-engineering-mode/principles/` (not top-level skills) and are not phases. The Master loads a principle only when its trigger applies.

### Core reasoning principles

| Principle | Trigger and effect |
|---|---|
| `principle-evidence-grounding` | An answer or judgment needs evidence; label source evidence, local observation, inference, hypothesis, and unknown separately |
| `principle-progressive-disclosure` | A complete analysis would overload you; answer directly, give the mental model and consequence, then expose deeper branches |
| `principle-guard-the-budget` | Context, tokens, attention, or compute can grow without changing a decision; eliminate mechanical waste (blind/redundant reads, duplicate sweeps), never substantive depth, and keep `master-readonly-fast-path` for orientation and targeted `file:line` anti-cheat spot-checks |
| `principle-minimal-change` | Scope is expanding; keep the smallest change or experiment that answers the accepted question |
| `principle-foundational-thinking` | Entities, units, states, or ownership are undecided; define them before building on them |
| `principle-attack-the-premise` | Repeated attempts sharing one assumption fail; challenge that assumption before another retry |
| `principle-subtract-before-you-add` | A new path or compatibility layer is proposed; remove obsolete complexity first |
| `principle-minimize-reader-load` | Hidden state makes code or artifacts hard to understand; make relevant state and consequence local |
| `principle-usefulness-first` | Convenience conflicts with scientific value, interpretability, or operator understanding; optimize for useful decisions |
| `principle-exhaust-the-design-space` | A novel method lacks precedent; compare credible alternatives and evidence before committing |
| `principle-build-the-lever` | Work will repeat; create the smallest reusable check, transformation, or tool that pays back |
| `principle-encode-lessons-in-structure` | A correction repeats or a high-risk rule is mechanical; enforce it in schema, test, validator, or workflow |

### Scientific principles

| Principle | Trigger and effect |
|---|---|
| `principle-trace-representation-state` | Data crosses a boundary; state input, operation, output, dimension meaning, math, ML role, biological meaning, preserved/lost information, and consequence |
| `principle-explain-the-number` | A number may influence a decision; keep baseline, candidate, signed difference, uncertainty type, repeats/unit, threshold, and gate outcome together |
| `principle-protocol-before-results` | An experiment is being designed; lock evaluation before seeing the result |
| `principle-controlled-comparison` | A change is attributed to an intervention; hold other decision-relevant factors fixed or expose the confounder |
| `principle-scientific-claim-boundary` | Computation is becoming a biological statement; do not promote association or prediction into mechanism or causality |
| `principle-model-the-domain` | Biological entities or evidence states recur across files; represent them explicitly and consistently |
| `principle-boundary-discipline` | External data, APIs, configs, or checkpoints enter the system; validate them at entry rather than spreading assumptions inward |

### Execution principles

| Principle | Trigger and effect |
|---|---|
| `principle-stage-verification` | A check must be selected; use the most direct decisive check (avoiding redundant full-suite reruns without downgrading behavioral coverage) and reserve full suites or experiments for phase gates |
| `principle-fix-root-causes` | A defect or discrepancy appears; trace the first incorrect state rather than patching the final symptom |
| `principle-prove-the-artifact` | Completion is claimed; require evidence tied to current code, data, config, environment, and checkpoint fingerprints |
| `principle-sequence-verifiable-units` | Work has dependencies; parallelize independent units and leave a verifiable state after each dependent unit |
| `principle-test-behavior-not-implementation` | A deterministic test is added; protect observable contract rather than incidental internal structure |
| `principle-idempotent-operations` | Work can retry or resume; repeated execution must not corrupt or duplicate state |
| `principle-separate-shared-state` | Workers or runs may collide; isolate outputs before reconciliation |
| `principle-outcome-oriented-execution` | A multi-phase target is accepted; track evidence-backed target state rather than activity volume |
| `principle-redesign-from-first-principles` | A requirement conflicts with foundational assumptions; redesign the model instead of stacking exceptions |
| `principle-migrate-then-delete` | A schema or API changes; migrate consumers and verify them before removing the old path |
| `principle-type-discipline` | Identifiers, units, records, configs, or states are designed; make invalid combinations difficult to represent |
| `principle-never-block-on-the-human` | A reversible choice is inside accepted boundaries; proceed and log it instead of interrupting the operator |

## 5. Playbooks

Playbooks are selected by the Master according to project state. They are not independent agents and usually are not invoked directly.

### Understand and establish trust

| Playbook | Function | Main output or exit |
|---|---|---|
| `baseline-investigation` | Read-only synthesis of paper, supplement, code, data, evaluation, and claims | `READY_FOR_REPRODUCTION`, unresolved contradictions, or `BLOCKED_BY_MISSING_EVIDENCE` |
| `data-audit` | Traces immutable source records through normalization, examples, and splits | `VALID_FOR_PROTOCOL`, `REQUIRES_CORRECTION`, or `BLOCKED_BY_PROVENANCE` |
| `claim-audit` | Maps a claim to actual evidence and tests alternative explanations | Claim state, limits, contradictions, and required verification |
| `evaluation-audit` | Locks and audits population, split, statistical unit, metrics, uncertainty, and checkpoint rules | Trusted evaluation contract or blocking defect |
| `paper-parity` | Compares intermediate states and outputs under matched paper conditions | Matched, explainably deviated, or unresolved parity |

### Reproduce, diagnose, and restructure

| Playbook | Function | Main output or exit |
|---|---|---|
| `reproduction` | Independently implements a frozen paper target and evaluates parity | `REPRODUCED_WITHIN_TOLERANCE`, `PARTIALLY_REPRODUCED`, `NOT_REPRODUCED`, or `INCONCLUSIVE` |
| `defect-diagnosis` | Reproduces the symptom and finds the first incorrect state | Root-cause evidence and bounded repair task |
| `runtime-forensics` | Instruments live training or inference failures and resource behavior | Measured failure mechanism, not a guessed fix |
| `trace-forensics` | Interprets profiler, memory, and trace artifacts against the actual workload | Critical path, bottleneck, or invalid trace finding |
| `refactoring` | Changes structure while preserving declared behavior, data contracts, and scientific outputs | Smaller design with protected invariants |
| `prototype` | Builds the smallest real comparison that settles one design decision | Evidence for selecting, rejecting, or refining a candidate |
| `compute-performance` | Measures end-to-end workload and one limiter before optimization | Verified resource or latency improvement with noise context |

### Discover and test ideas

| Playbook | Function | Main output or exit |
|---|---|---|
| `literature-review` | Searches three transfer distances with inclusion, exclusion, and stop rules | Evidence table and bounded idea cards |
| `reference-paper-study` | Registers and studies one supplied paper/code source without forcing an idea | Paper card plus a bounded paper outcome |
| `hypothesis-design` | Connects failure evidence to a biological or computational mechanism and discriminating prediction | Falsifiable hypothesis or insufficient-evidence state |
| `idea-red-team` | Runs independent prior-art, novelty, biology, ML/statistics, data/evaluation, falsification, and value attacks | `PROCEED`, `REVISE_AND_REVIEW`, `REJECT`, or `NEED_MORE_EVIDENCE` |
| `experiment-design` | Freezes the complete decision protocol before execution | Accepted experiment specification |
| `interpretability` | Selects an interpretation method matching the allowed claim strength | Bounded interpretation plus validation requirements |
| `error-analysis` | Stratifies trustworthy errors by meaningful factors | Prioritized failure mechanisms and tests |
| `model-improvement` | Repeats one-hypothesis controlled improvement loops | Keep, reject, or inconclusive decision against a meaningful-effect threshold |

### Build the research system

| Playbook | Function | Main output or exit |
|---|---|---|
| `multi-phase-plan` | Converts the accepted outcome into dependency-aware, resource-labelled tasks and gates | Executable plan with phase exits and recovery paths |
| `research-feature` | Implements one research behavior while tracing affected contracts and consumers | Reviewed bounded feature |
| `environment-setup` | Locks runtime, packages, accelerators, and installation path | Rebuildable environment evidence |
| `data-preparation` | Implements deterministic transformations from immutable sources | Validated data artifacts and manifests |
| `model-implementation` | Implements accepted mathematical, representation, mask, dtype, and interface contracts | Targeted software evidence, not scientific success |
| `evaluation-implementation` | Implements locked score semantics, grouping, aggregation, uncertainty, and reporting | Verified metric behavior on independent fixtures |
| `experiment-run` | Executes frozen folds, seeds, and conditions in isolated idempotent units | Valid raw predictions, per-run metrics, and run manifest |

### Operate long-running work

| Playbook | Function | Main output or exit |
|---|---|---|
| `autonomous-run` | Advances an accepted task graph inside authority and budget boundaries | Accepted tasks, logged decisions, or explicit boundary block |
| `autopilot-parallel` | Runs independent tasks with isolated state and reconciles results | Parallel accepted evidence without shared-write corruption |
| `autopilot-stack` | Runs a dependent chain only after each upstream gate is accepted | Verifiable ordered progress |
| `run-babysit` | Watches meaningful run state, applies declared retry policy, and preserves failures | Completion, declared recovery, or escalated failure |
| `session-pickup` | Starts from `HANDOFF.md` and live state, checks optional `CODEBASE.md` freshness, loads needed slices only, and classifies accepted, candidate, stale, partial, failed, and unknown work | Safe resume point and next task |
| `pause-safely` | Stops dispatch, finishes or terminates atomic work, and records recoverable state | Durable handoff without ambiguous partial evidence |
| `urgent-plan-amendment` | Inserts urgent work through blast-radius and integration analysis | Isolated amendment or rejected insertion |

### Deliver and maintain the framework

| Playbook | Function | Main output or exit |
|---|---|---|
| `milestone-shipping` | Freezes a milestone and audits all evidence, reviews, risks, and phase gates | Accepted milestone or explicit unresolved blockers |
| `open-pr` | Packages one accepted change with scope, evidence, verification, and scientific consequences | Focused reviewable pull request |
| `workspace-cleanup` | Classifies worktrees, caches, checkpoints, predictions, and partial runs before removal | Preserved evidence and safely removable state |
| `skill-authoring` | Adds or changes a skill with trigger, non-trigger, output, stop condition, and evals | Validated focused skill |
| `workflow-evaluation` | Tests routing and behavior with direct, indirect, incomplete, negative, and adversarial cases | Evidence-backed framework comparison |

## 6. State diagram

This diagram describes the normal project lifecycle. A task-review `PASS` and a scientific result are separate states.

```mermaid
stateDiagram-v2
    [*] --> Setup
    Setup --> BaselineInvestigation: project index and immutable baseline ready

    BaselineInvestigation --> MissingEvidence: required source or provenance missing
    MissingEvidence --> BaselineInvestigation: evidence supplied
    BaselineInvestigation --> ReproductionReady: baseline gate accepted

    ReproductionReady --> Reproduction
    Reproduction --> BaselineTrusted: reproduced within tolerance
    Reproduction --> BaselineLimited: partial, failed, or inconclusive

    BaselineTrusted --> ReferencePaperStudy: supplied paper or code
    ReferencePaperStudy --> BaselineTrusted: REFERENCE_ONLY or NOT_RELEVANT
    ReferencePaperStudy --> HypothesisDesign: IDEA_CREATED
    ReferencePaperStudy --> LiteratureReview: NEEDS_MORE_EVIDENCE
    ReferencePaperStudy --> ErrorAnalysis: CONTRADICTION_FOUND

    BaselineTrusted --> ErrorAnalysis
    BaselineLimited --> ErrorAnalysis
    ErrorAnalysis --> LiteratureReview: failure or weakness characterized
    LiteratureReview --> HypothesisDesign
    HypothesisDesign --> IdeaRedTeam: novelty or transfer claim is decision-relevant
    IdeaRedTeam --> HypothesisDesign: REVISE_AND_REVIEW
    IdeaRedTeam --> LiteratureReview: NEED_MORE_EVIDENCE
    IdeaRedTeam --> IdeaRejected: REJECT
    IdeaRejected --> LiteratureReview: materially new idea or evidence
    IdeaRedTeam --> ExperimentDesign: PROCEED
    HypothesisDesign --> ExperimentDesign: no novelty-bearing claim
    ExperimentDesign --> Planning: protocol accepted

    BaselineTrusted --> Planning: engineering objective already clear
    Planning --> WorkerExecution: ready task dispatched
    WorkerExecution --> IndependentReview: candidate plus evidence package
    IndependentReview --> WorkerExecution: REVISE
    IndependentReview --> Blocked: BLOCK
    IndependentReview --> MasterAcceptance: reviewers PASS
    MasterAcceptance --> WorkerExecution: Master rejects evidence
    MasterAcceptance --> Planning: task accepted; more tasks remain
    MasterAcceptance --> ScientificRun: accepted experiment task

    ScientificRun --> ResultAudit: run valid and outputs preserved
    ResultAudit --> ExperimentDesign: negative or inconclusive; revise hypothesis or protocol
    ResultAudit --> Planning: result changes engineering work
    ResultAudit --> MilestoneReview: accepted result supports milestone gate

    Planning --> Paused: operator pause or safe stop
    WorkerExecution --> Paused: recoverable interruption
    ScientificRun --> Paused: checkpoint and run state preserved
    Paused --> SessionPickup
    SessionPickup --> Planning: fingerprints and evidence reconciled

    Planning --> PlanAmendment: urgent work proposed
    PlanAmendment --> Planning: amendment accepted or rejected
    Blocked --> Planning: blocker resolved

    MilestoneReview --> Planning: milestone gate fails
    MilestoneReview --> [*]: milestone accepted
```

### How to read the diagram

- `ReproductionReady` means the baseline is understood well enough to attempt reproduction. It does not mean the paper is correct.
- `ReferencePaperStudy` handles one supplied paper. It preserves separate source, paper, idea, hypothesis, experiment, and finding identities.
- Reviewer `PASS` means no blocking issue was found in that review dimension. Only `MasterAcceptance` changes task status.
- `ResultAudit` first decides whether execution was valid. Only then can the scientific result be interpreted.
- `IdeaRedTeam` returns separate novelty, mechanism, evaluation, and value verdicts. It does not reject an idea by majority vote.
- A negative or inconclusive result is valid evidence. It returns to hypothesis or protocol work; it is not automatically a failed task.
- Resume always checks fingerprints. Changed code, data, config, environment, or checkpoints can invalidate previously accepted evidence.

## 7. Common routing examples

| Your request | Expected route |
|---|---|
| “Teach me what the peptide axis means before and after pooling.” | `research-teach` → representation-state principle |
| “Does Table 2 prove the biological mechanism?” | `research-claim-audit` → evidence grounding + scientific-claim boundary |
| “Find methods from protein–ligand work that may transfer here.” | literature-review playbook with an outer-domain lane |
| “I read this paper today; study whether it contributes anything to our baseline.” | `research-paper-study` → reference-paper-study playbook |
| “This cross-domain module looks novel; try to defeat the idea before we invest in it.” | `research-red-team` → idea-red-team playbook |
| “PR-AUC rose by 0.02; should we keep the module?” | `research-metric-audit` → explain-the-number + controlled comparison |
| “Implement evaluation on a new dataset across five folds.” | multi-phase plan → evaluation implementation → targeted review; not automatic full-suite/full-training loops |
| “I am going to sleep; continue working.” | autonomous-run only inside explicit authority, budget, protocol, and stop boundaries |
| “A new urgent analysis must finish tomorrow.” | urgent-plan-amendment → blast-radius analysis → isolated execution lane |
| “I returned after a week; what happened?” | `research-catchup`; use `research-recall` when the Master also needs to reconstruct state |

## 8. What not to do

- Do not ask the Master to treat baseline code as writable implementation code.
- Do not modify registered reference code or use it as the project implementation.
- Do not register mutable working or handed-over project code as `B001`; keep registered baseline and reference sources immutable.
- Do not keep the only copy of an idea or hypothesis inside a paper note.
- Do not start training before the experiment specification and gates are frozen.
- Do not report only a metric delta.
- Do not interpret reviewer `PASS` as scientific validation.
- Do not run the full suite or full experiment after every small edit.
- Do not cut verification depth, invariants, edge cases, or valuable ideas to save tokens.
- Do not let independent workers write the same artifact or output directory.
- Do not allow unattended work to change the scientific objective, locked protocol, material compute budget, or external systems without delegated authority.
