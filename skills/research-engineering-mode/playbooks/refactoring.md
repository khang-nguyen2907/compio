# Research refactoring

1. Name the behavior, data contracts, and scientific outputs that must remain unchanged.
2. Record the cheapest checks that protect them.
3. Remove dead or duplicated paths before reshaping the remaining design.
4. Refactor in verifiable units and migrate callers before deleting legacy internals.
5. Run only checks invalidated by each unit, then the accepted phase gate.
6. Review the final diff for hidden protocol, precision, ordering, or seed changes.

