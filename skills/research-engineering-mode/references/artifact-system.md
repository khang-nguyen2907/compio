# Artifact system

`RESEARCH.md` is the project index. It records the goal, program state, codebase configuration, active workstreams, immutable baseline (when present), mutable working or handed-over code paths (when active), artifact map, active plan, locked protocols, decisions, contradictions, and blockers. It points to knowledge. It does not duplicate it.

Canonical investigation artifacts:

- `DOMAIN.md`: required biological knowledge.
- `DATA.md`: provenance, observation unit, schema, filtering, splits, bias, and leakage.
- `ARCH.md`: representation states, mathematics, module flow, ML role, biological meaning, and consequences (distinct from `CODEBASE.md`).
- `EVAL.md`: metrics, statistical units, baselines, uncertainty, controls, and claim alignment.
- `CLAIMS.md`: claims, evidence, contradictions, limits, and required verification.
- `sources/SOURCES.tsv`: immutable source identity, location, version, and reading state.
- `papers/`: one evidence card per reference paper.
- `ideas/`, `hypotheses/`, and `findings/`: separate many-to-many research entities; never keep their only copy inside a paper card.
- `red-team/`: per-idea novelty, mechanism, evaluation, and value attacks with Master dispositions.

Optional cross-mode navigation artifact:

- `CODEBASE.md` (project root, software and research modes): compact SHA-stamped (`Indexed @ <short-sha>`) navigation index recording mode/configuration, directory topology, entrypoints, run/test commands, core module boundaries, data/config/artifact paths, and known gotchas. Authored and incrementally refreshed via `git diff --name-only <short-sha>..HEAD` by a delegated `code-worker`. Keep it distinct from `research/ARCH.md` (link instead of duplicating), and never auto-scaffold it on empty greenfield repos.

Keep one canonical location per finding. Link instead of copying. Update current understanding in place. Keep history in version control or a decision record. Support three research codebase configurations explicitly: (1) immutable baseline `sources/` (`B001`) + new code, (2) immutable baseline `sources/` (`B001`) + mutable working code, or (3) a mutable handed-over codebase without a frozen paper baseline (do not register mutable project code as `B001`). Registered baseline and reference sources are permanently immutable, research artifacts are writable, implementation code tied to a baseline stays frozen during baseline investigation, and mutable working or handed-over project code is editable only under accepted task scope.

Instantiate entity collections progressively. Setup creates the index, source registry, core baseline artifacts, and decision log. Create a paper, idea, hypothesis, experiment, finding, or red-team artifact only when that entity exists and needs an independent lifecycle, and create optional `CODEBASE.md` on demand only when an existing, handed-over, or multi-module codebase benefits from a persistent navigation map.

