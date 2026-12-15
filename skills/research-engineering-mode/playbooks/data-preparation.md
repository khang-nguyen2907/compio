# Data preparation

1. Start from a validated data contract and immutable source fingerprint.
2. Implement normalization, filtering, identifiers, labels, grouping, and splits as pure transformations where practical.
3. Write deterministic fixtures for critical transformations and leakage invariants.
4. Produce a manifest with counts, rejection reasons, hashes, and schema.
5. Run a representative end-to-end smoke before a full build.
6. Audit the built dataset and update `DATA.md`.

