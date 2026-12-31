# Outcome-oriented execution

Converge directly on the accepted target artifact and protocol rather than accumulating intermediate scaffolding along the way.

- **Convergence check:** For every compatibility shim, fallback branch, duplicated data path, or draft convention encountered, name the live consumer or active gate that requires it; keep it only while that requirement exists and record the condition that removes it.
- **Anti-pattern:** Treating a transitional milestone as permanent, carrying dead parallel pipelines alongside the accepted path, or quietly weakening the target metric, schema, or protocol to declare a partial artifact done.
- **Tie-breaker:** Against `migrate-then-delete`, `outcome-oriented-execution` decides *what* end state to converge on (never preserving obsolete internal conventions or lowering the accepted target), while `migrate-then-delete` governs *how* to transition safely (migrate all accepted consumers and verify them before deleting the old path in the same controlled wave). Keep compatibility only for a real external boundary with an explicit removal decision.
