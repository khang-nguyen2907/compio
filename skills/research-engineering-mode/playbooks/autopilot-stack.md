# Dependent research stack

1. Build one ordered dependency chain with a verifiable state after every unit.
2. Do not start a unit until its required upstream evidence is accepted.
3. Keep commits, artifacts, configs, and result fingerprints aligned with the chain.
4. If an upstream unit changes, invalidate and rerun only affected descendants.
5. Review each unit before promoting the next one.
6. Hand back the accepted chain, rejected branches, and first unresolved gate.

