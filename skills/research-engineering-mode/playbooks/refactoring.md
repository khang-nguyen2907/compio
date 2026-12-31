# Research refactoring

**Trigger:** Structural cleanup, deduplication, or module reshaping of existing code where observable behavior, data contracts, and scientific outputs must remain strictly invariant (use [research feature](research-feature.md) when behavior or contracts change).
**Roles:** `code-explorer` maps callers, legacy paths, and invariants (read-only); `code-worker` implements refactoring units in assigned scope; `code-reviewer` and `scope-reviewer` (plus `evaluation-reviewer` or `reproducibility-reviewer` if RNG/precision/ordering paths are touched) verify invariance.

1. List the observable behavior, data contracts, public interfaces, and scientific outputs that must remain unchanged.
2. Record the most direct decisive checks that fully protect those invariants, avoiding redundant full-suite reruns during inner steps without weakening behavioral coverage.
3. Remove dead or duplicated paths before reshaping the remaining structure.
4. Refactor in verifiable units, migrating every caller before deleting legacy internals.
5. Run checks invalidated by each unit, then execute the accepted phase gate once before review.
6. Inspect the final diff for hidden protocol, precision, floating-point ordering, dtype, or seed changes.

**Failure / Escalate:** If a refactoring reveals a latent behavior defect, requires changing a contract/API/scientific output, or breaks an invariant check, stop without widening scope; revert the failing unit or escalate to Master to split a separate fix/feature ticket.
**Artifacts:** Scoped diff, caller-migration list, and before/after verification outputs attached to the ticket.

Exit: `VERIFIED_INVARIANT` | `REVISED` | `CONTRACT_CHANGE_NEEDED` | `BLOCKED` | `INCONCLUSIVE`
