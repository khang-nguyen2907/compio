# Method prototype

**Trigger:** Unresolved design, representation, or algorithm uncertainty where comparing small candidate implementations settles a concrete technical decision before committing to a full spec.
**Roles:** `code-worker` builds isolated prototypes in scratch or a dedicated git worktree (`experiment-worker` only if running a small frozen-budget GPU/ML slice); `code-explorer` checks interface fit (read-only); `scope-reviewer` and `code-reviewer` (plus `evaluation-reviewer` for comparative metrics) verify separation and fair comparison before Master decides.

1. State the exact decision the prototype must settle and pre-register the comparison criteria.
2. Isolate all prototype code and outputs inside scratch paths or a separate git worktree—never edit production paths or baseline sources.
3. Select the smallest real data slice and observable behavior that distinguishes the candidate mechanisms.
4. Build two or three credible candidates when design uncertainty warrants comparison; hold evaluation conditions, splits, and budgets fixed.
5. Compare mechanism, measured result, failure mode, implementation cost, and transfer risk across candidates.
6. Record an explicit keep/discard decision; promote any winning prototype only through a fresh `spec` -> `plan` gate (never merge throwaway code directly into production paths).

**Failure / Escalate:** Stop and discard or escalate if candidates cannot run under matched conditions, leak into production paths, exceed the small slice budget, or remain tied within noise.
**Artifacts:** Isolated prototype branch/scratch directory, fixed-condition comparison note, and explicit disposition in the decision log.

Exit: `READY_FOR_SPEC` | `DISCARDED` | `NEEDS_REAL_SLICE` | `INCONCLUSIVE`
