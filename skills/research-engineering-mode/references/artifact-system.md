# Artifact system

`RESEARCH.md` is the project index. It records the goal, program state, active workstreams, immutable baseline, artifact map, active plan, locked protocols, decisions, contradictions, and blockers. It points to knowledge. It does not duplicate it.

Canonical investigation artifacts:

- `DOMAIN.md`: required biological knowledge.
- `DATA.md`: provenance, observation unit, schema, filtering, splits, bias, and leakage.
- `ARCH.md`: representation states, mathematics, module flow, ML role, biological meaning, and consequences.
- `EVAL.md`: metrics, statistical units, baselines, uncertainty, controls, and claim alignment.
- `CLAIMS.md`: claims, evidence, contradictions, limits, and required verification.
- `sources/SOURCES.tsv`: immutable source identity, location, version, and reading state.
- `papers/`: one evidence card per reference paper.
- `ideas/`, `hypotheses/`, and `findings/`: separate many-to-many research entities; never keep their only copy inside a paper card.
- `red-team/`: per-idea novelty, mechanism, evaluation, and value attacks with Master dispositions.

Keep one canonical location per finding. Link instead of copying. Update current understanding in place. Keep history in version control or a decision record. Baseline and reference sources are immutable, research artifacts are writable, and implementation code is frozen during baseline investigation.

Instantiate entity collections progressively. Setup creates the index, source registry, core baseline artifacts, and decision log. Create a paper, idea, hypothesis, experiment, finding, or red-team artifact only when that entity exists and needs an independent lifecycle.

