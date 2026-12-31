# Sequence verifiable units

Decompose multi-part work into a dependency graph: serialize dependent steps, parallelize independent units with disjoint write scopes, and synchronize at explicit verification gates.

- **Unit check:** Before dispatching, give each unit (1) explicit upstream inputs and dependencies, (2) an isolated write scope or output directory (or explicit read-only boundary), (3) one observable verification gate (`VALID` / `INVALID` / `INCONCLUSIVE`), and (4) a stop point where Master or a reviewer inspects evidence before dependents launch.
- **Anti-pattern:** Bundling unrelated changes or experiments into one catch-all run, launching downstream consumers on unverified outputs, running concurrent writers on shared files, or discarding a cleanly verified negative scientific result instead of closing the unit.
- **Tie-breaker:** Against `minimal-change`, do not split a single atomic edit into ceremony—keep one unit when verification and rollback are already self-contained; split as soon as parallelism, independent review, or partial-failure recovery needs separate gates. Pair parallel units with `separate-shared-state` and choose each gate's depth via `stage-verification`.
