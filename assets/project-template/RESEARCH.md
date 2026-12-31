# Research index

## Project goal

`UNKNOWN`: State the scientific question and expected project outcome.

## Program state

`BASELINE_INVESTIGATION`

## Active workstreams

| ID | Type | State | Current decision | Canonical artifact |
|---|---|---|---|---|

## Immutable baseline

- Codebase configuration: `immutable_baseline_plus_new_code` | `immutable_baseline_plus_mutable_code` | `mutable_handed_over_no_baseline`
- Paper: `UNKNOWN` *(or `NONE` with rationale when using a mutable handed-over codebase without a frozen baseline)*
- Supplement: `UNKNOWN`
- Original code: `UNKNOWN`
- Source snapshots: `UNKNOWN`
- Registry ID: `B001` or `NONE` *(for registered frozen baselines only; never register mutable working or handed-over project code as `B001`)*
- Mutable working / handed-over code: `NONE` *(path when active)*

## Evidence boundaries

- Baseline and reference-source paths are immutable.
- Analysis belongs in `research/`.
- Registered baseline and reference code stays permanently immutable, and implementation code tied to a baseline stays frozen during baseline investigation; mutable working or handed-over project code (not registered as a baseline source) is editable under accepted task scope.
- Model knowledge provides leads, not unmarked evidence.

## Artifact map

| Question | Canonical artifact |
|---|---|
| Required biology and terminology | `research/DOMAIN.md` |
| Data provenance, schema, splits, and leakage | `research/DATA.md` |
| Representations, mathematics, architecture, and consequences | `research/ARCH.md` |
| Repo topology, entrypoints, core module boundaries, and run/test commands (optional, SHA-stamped) | `CODEBASE.md` *(created/refreshed on demand by `code-worker`; distinct from `research/ARCH.md`)* |
| Metrics, controls, uncertainty, and claim alignment | `research/EVAL.md` |
| Paper claims and evidence state | `research/CLAIMS.md` |
| Reproduction specification and status | `research/REPRODUCTION.md` |
| Accepted plan and task state | `research/PLAN.md` |
| Durable decisions | `research/decisions/DECISIONS.tsv` |
| Source identity, versions, and reading state | `research/sources/SOURCES.tsv` |
| Paper-specific evidence and baseline mapping | `research/papers/` |
| Candidate research ideas | `research/ideas/` |
| Falsifiable hypotheses | `research/hypotheses/` |
| Experiment specifications and results | `research/experiments/` |
| Validated observations and bounded interpretations | `research/findings/` |
| Idea novelty and adversarial review | `research/red-team/` |

## Locked protocols

None.

## Active decisions, contradictions, and blockers

None recorded.

