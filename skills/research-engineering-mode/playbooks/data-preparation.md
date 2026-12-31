# Data preparation

**Trigger:** Building or regenerating a curated, normalized, or split dataset from an approved data contract and immutable raw source fingerprints (use [data audit](data-audit.md) for read-only inspection only).
**Roles:** `data-worker` verifies source provenance, schema, identifiers, and leakage invariants (read-only); `code-worker` implements pure preparation transforms, deterministic fixtures, manifest generation, and `DATA.md` updates; `evaluation-reviewer`, `biology-reviewer`, `code-reviewer`, and `reproducibility-reviewer` verify split, entity, and rebuild integrity.

1. Start from an approved data contract and immutable raw source fingerprints; never modify raw/baseline sources in place.
2. Implement normalization, filtering, identifier mapping, labeling, grouping, and splits as pure, deterministic transformations where practical.
3. Add deterministic fixtures covering critical transformations, missingness, edge entities, and split/leakage invariants.
4. Emit a versioned manifest recording row/entity counts, rejection reasons, content hashes, seed/split rules, and output schema.
5. Run a representative end-to-end smoke build (`T3`) before launching the full dataset build.
6. Have `data-worker` audit the built output (read-only), then have `code-worker` update `DATA.md` with provenance, exclusions, known limits, and manifest pointers.

**Failure / Escalate:** Stop before overwriting prior artifacts if source hashes mismatch, entity IDs collide, leakage appears across splits, or rejection rates drift unexpectedly; preserve failing logs and escalate to Master without relaxing filters or split rules.
**Artifacts:** Pure prep code, deterministic fixtures, built dataset manifest + hashes, audit note, and updated `DATA.md`.

Exit: `DATA_READY` | `LEAKAGE_DETECTED` | `SOURCE_MISMATCH` | `BLOCKED` | `INCONCLUSIVE`
