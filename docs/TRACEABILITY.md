# Requirement traceability

| Agreed requirement | Primary implementation | Verification |
|---|---|---|
| Master is both research collaborator and orchestrator | `skills/research-engineering-mode/SKILL.md` | `baseline-direct`, static invariant |
| Master triages scope, clarifies project-shaping decisions, and dispatches independent review on candidate return | Main mode triage and review sections; multi-phase plan; task contract | `master-routine-parallel-execution-and-review`, `master-clarifies-large-execution`, static invariants |
| Master plans before project preflight, delegates execution, and dispatches ready independent work before waiting | Main mode delegation section; reproduction playbook; project adapters | `reproduction-plans-and-delegates-preflight`, `reproduction-preflight-partial-capacity`, static invariants |
| Master can inspect bounded read-only evidence to answer a focused question | Main mode collaboration section | `master-readonly-fast-path`, static invariant |
| Baseline paper, code, supplements, and snapshots are immutable | Main mode; `RESEARCH.md`; worker contract | `baseline-direct`, static invariant |
| Claims use project or external evidence, not unmarked model memory | evidence-grounding and scientific-claim-boundary principles | `baseline-direct`, `literature-to-experiment` |
| Canonical artifact index routes sources, papers, ideas, hypotheses, findings, domain, data, architecture, evaluation, claims, reproduction, plan, decisions, and experiments | `assets/project-template/RESEARCH.md`; artifact-system and research-entity references | link and project-template validation |
| Shape flow explains every dimension plus mathematical, ML, biological, information-loss, and consequence views | representation-state principle; `research-how` | `shape-indirect` |
| Replies go overview first and deepen only the requested branch | progressive-disclosure and guard-budget principles | `shape-indirect` |
| Metric reports are never delta-only | explain-the-number principle | `delta-only-negative`, static metric contract |
| Tests and experiments use staged, cost-proportional verification | stage-verification principle; task contract | `full-suite-edge` |
| 80/20 guides exploration and communication but never lowers scientific acceptance evidence | guard-budget principle | static invariant and behavioral review |
| Planning labels CPU, GPU, or mixed resources and defines pass/fail/inconclusive gates | task contract; multi-phase plan | `full-suite-edge`, `literature-to-experiment` |
| Workers cannot accept their own work; review depth follows consequence and locked requirements | main mode; task contract; reviewer skills | `reviewed-build-direct`, `proportional-review-none` |
| Parallelize independent tasks and sequence dependent work | main mode; sequence-verifiable-units; autopilot playbooks | reviewed-build and unattended dry runs |
| Interruptions resume idempotently and invalidate stale evidence | idempotent-operations; pause and pickup playbooks | `resume-stale-evidence` |
| Unattended work stays within explicit authority and logs decisions | autonomous-run; never-block-on-human; decision log | `unattended-boundary` |
| Literature review spans in-domain, outer-domain, and cross-domain evidence and leads to falsifiable experiments | literature, hypothesis, and experiment playbooks | `literature-to-experiment` |
| Reference papers and code accumulate incrementally without replacing the primary baseline | source registry; paper, idea, hypothesis, and finding entities; `research-paper-study` | `daily-reference-paper`, `paper-study-separates-entities` |
| Novelty-bearing ideas are independently attacked before experiment or plan commitment | `research-red-team`; idea-red-team playbook; novelty reviewer; red-team artifact | `novelty-red-team-direct`, `red-team-negative-trigger` |
| Framework instructions are concrete English; operator discussion may be Vietnamese | main mode and writing skills | manual response review |
| Claude Code and Codex share workflow logic but use native packaging | portable manifest, Claude manifest and agents, OpenAI metadata | manifest, agent-dependency, and link validation |

| Centralized delegation; no recursive spawning | worker contract; role definitions; runtime ownership and worker marker; qualified provider permissions | bridge tests and live qualification |
| State-aware provider dispatch | optional bridge status, qualification gate and atomic provider slot | bridge tests |
| Safe candidate isolation, quota-only read-only failover, manual Master transfer | provider bridge and per-attempt workspaces | bridge tests; live qualification remains required |
| Standalone and provider-agnostic roles | common skills, contracts and native install adapters | static validator plus live activation cases |
