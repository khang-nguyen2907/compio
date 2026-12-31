# Model the domain

Encode repeated domain assumptions and legal relationships in a typed record, state machine, registry, map, or normalized collection instead of scattering ad-hoc conditionals across modules.

- **Modeling check:** Introduce a domain structure only when it deletes at least one class of error: (1) repeated `if`/dict-key branching across `>= 2` files, (2) illegal state combinations (e.g., conflating execution status with scientific outcome or unaligned sample IDs), or (3) implicit transition rules that callers must memorize.
- **Anti-pattern:** Passing untyped parallel dicts or lists across pipeline stages, encoding multi-state workflows with loose booleans or free-text status strings, or inventing wrapper classes and hierarchies that only forward calls without enforcing an invariant.
- **Tie-breaker:** Against `type-discipline`, `type-discipline` governs individual values at boundaries (explicit units, identifiers, source versions, missingness, and parsing external inputs), while `model-the-domain` governs aggregate structure and transitions across modules (records, registries, state machines). When a single explicit field type removes the ambiguity, stop at `type-discipline` and defer new abstractions.
