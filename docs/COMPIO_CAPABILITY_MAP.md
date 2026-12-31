# Compio capability map

Compio adapts capabilities from the original pstack project. `Port` keeps the capability. `Adapt` changes its evidence or execution model for research. `Replace` uses a research-specific workflow. `Omit` requires a reason.

## Entry points and understanding

| Pstack capability | Disposition | Compio target |
|---|---|---|
| `poteto-mode` | Adapt | `research-engineering-mode` |
| `poteto-help` | Adapt | `research-help` |
| `setup-pstack` | Adapt | `research-setup` plus platform adapters |
| `in-your-own-words` | Port | `research-in-your-own-words` |
| `sharpen` | Adapt | `research-sharpen` |
| `how` | Adapt | `research-how` |
| `why` | Adapt | `research-why` |
| `teach` | Adapt | `research-teach` |
| `bro` | Adapt | `research-plain-language` |
| `recall` | Adapt | `research-recall` |
| `ketchup` | Adapt | `research-catchup` |
| `ketchup-video` | Omit | Video generation does not improve the core research workflow; `research-catchup` keeps the decision-complete brief. |
| `reframe` | Adapt | `research-reframe` |

## Design, parallel work, and review

| Pstack capability | Disposition | Compio target |
|---|---|---|
| `architect` | Adapt | `research-architect` |
| `arena` | Adapt | `research-arena` |
| `swarm` | Adapt | `research-swarm` |
| `interrogate` | Adapt | `research-interrogate` |
| `blast-radius` | Adapt | `research-blast-radius` |
| `figure-it-out` | Adapt | `research-figure-it-out` |
| `statechart` | Replace | `research-protocol-statechart` for workflow and experiment-state invariants |
| `make-bot-ui` | Omit | Product-specific webhook UI has no general research equivalent. |

## Building, correction, and verification

| Pstack capability | Disposition | Compio target |
|---|---|---|
| `tdd` | Adapt | `research-tdd` for direct deterministic contracts only |
| `benchmark-checklist` | Replace | `research-metric-audit` |
| `create-verification-skill` | Adapt | `create-research-verification` |
| `maintain-verification-skill` | Adapt | `maintain-research-verification` |
| `create-formal-verification-skill` | Replace | `create-invariant-verification` |
| `maintain-formal-verification-skill` | Replace | `maintain-invariant-verification` |
| `correct` | Adapt | `research-correct` |
| `reflect` | Adapt | `research-reflect` |
| `automate-me` | Adapt | `customize-research-mode` |
| `no-comments` | Replace | `research-constraint-review` for comments and prose that hide unverified assumptions |
| `typescript-best-practices` | Omit | Language-specific guidance belongs to the target project's own skills. |

## Writing and auditability

| Pstack capability | Disposition | Compio target |
|---|---|---|
| `unslop` | Adapt | `research-unslop` |
| `technical-writing` | Adapt | `research-technical-writing` |
| `show-me-your-work` | Adapt | `research-decision-log` |

## Playbooks

| Pstack playbook | Disposition | Research playbook |
|---|---|---|
| investigation | Replace | baseline investigation, claim audit, data audit, evaluation audit |
| bug fix | Adapt | pipeline or model defect diagnosis |
| perf issue | Adapt | compute performance |
| hillclimb | Replace | controlled model-improvement loop |
| runtime forensics | Adapt | training and inference runtime forensics |
| trace forensics | Adapt | profiler, trace, memory, and run-artifact forensics |
| feature | Adapt | research feature |
| refactoring | Adapt | behavior-preserving pipeline refactor |
| prototype | Adapt | method prototype or smallest informative experiment |
| visual parity | Replace | paper and reproduction parity |
| authoring a skill | Port | skill authoring |
| eval | Adapt | skill, workflow, model, or prompt evaluation |
| babysit | Replace | experiment and run babysit |
| shipping | Replace | research milestone acceptance and merge |
| autonomous run | Adapt | autonomous research run |
| `autopilot-full` | Replace | parallel independent research tasks |
| `autopilot-stack` | Replace | dependent research task stack |
| session pickup | Adapt | research session pickup |
| pause safely | Adapt | research pause and handoff |
| `multi-phase-plan` | Adapt | spec-driven research plan |
| worktree cleanup | Adapt | research workspace cleanup |
| opening a PR | Adapt | open a research-engineering PR |
| urgent work insertion | Add | urgent plan amendment |
| literature review | Add | in-domain, outer-domain, and cross-domain review |
| incremental reference-paper study | Add | source registration, focused reading, baseline mapping, and optional idea creation |
| hypothesis and experiment design | Add | hypothesis and experiment contracts |
| interpretability | Add | bounded interpretation and biological validation |
| research idea red team | Add | independent novelty, mechanism, evaluation, falsification, and value gate |

## Agents

| Pstack agent | Disposition | Compio target |
|---|---|---|
| `poteto-agent` | Replace | Master mode plus specialized workers |
| `Comment Sicko` | Replace | code, scope, biology, evaluation, reproducibility, and novelty reviewers |

## Principles

Compio stores its 31 internal principles as reference documents under `skills/research-engineering-mode/principles/<slug>.md` rather than top-level skills.

| Pstack principle | Disposition | Compio target |
|---|---|---|
| `principle-attack-the-premise` | Port | same name |
| `principle-boundary-discipline` | Adapt | same name, for data, configs, checkpoints, and external systems |
| `principle-build-the-lever` | Port | same name |
| `principle-encode-lessons-in-structure` | Port | same name |
| `principle-exhaust-the-design-space` | Adapt | same name, with literature and ablation evidence |
| `principle-experience-first` | Replace | `principle-usefulness-first` for scientific and operator value |
| `principle-explain-the-number` | Adapt | same name, with uncertainty, unit, threshold, and gate context |
| `principle-fix-root-causes` | Port | same name |
| `principle-foundational-thinking` | Adapt | same name, for biological entities and statistical units |
| `principle-guard-the-context-window` | Replace | `principle-guard-the-budget` across context, token, human, and compute budgets |
| `principle-laziness-protocol` | Replace | `principle-minimal-change` plus `principle-subtract-before-you-add` |
| `principle-make-operations-idempotent` | Adapt | `principle-idempotent-operations` for resumable runs |
| `principle-migrate-callers-then-delete-legacy-apis` | Port | `principle-migrate-then-delete` |
| `principle-minimize-reader-load` | Adapt | same name, for code and research artifacts |
| `principle-model-the-domain` | Adapt | same name, for biology, evidence, state, and shape |
| `principle-never-block-on-the-human` | Adapt | same name, within explicit scientific and compute authority |
| `principle-outcome-oriented-execution` | Adapt | same name, with evidence gates |
| `principle-prove-it-works` | Replace | `principle-prove-the-artifact`; software, statistical, and biological proof remain distinct |
| `principle-redesign-from-first-principles` | Port | same name |
| `principle-separate-before-serializing-shared-state` | Port | `principle-separate-shared-state` |
| `principle-sequence-verifiable-units` | Adapt | same name, with CPU/GPU resource classes |
| `principle-subtract-before-you-add` | Port | same name |
| `principle-test-behavior-not-implementation` | Adapt | same name; scientific experiments remain separate |
| `principle-type-system-discipline` | Adapt | `principle-type-discipline` for identifiers, units, records, and states |

Research-specific additions are evidence grounding, scientific-claim boundaries, representation-state tracing, controlled comparison, protocol locking, progressive disclosure, and staged verification.

## Automation pack

`benny` is not copied. Its reusable mechanism becomes experiment/run babysitting and unattended recovery. Slack issue triage and UI reproduction are product-specific and remain omitted.

