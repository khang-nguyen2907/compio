# Redesign from first principles

When a new requirement contradicts an existing assumption, design how the system would look if that requirement had existed from the first commit, then compare it against a minimal patch.

- **Comparison check:** Put both designs side by side on (1) invalidated assumptions left behind, (2) branch count and failure modes added, (3) consumer migration and rollback blast radius, and (4) whether the patch keeps a false invariant alive.
- **Anti-pattern:** Layering flags, adapters, or special-case overrides onto an obsolete architecture to avoid touching callers—or, conversely, rewriting stable unrelated modules when no foundational assumption actually broke.
- **Tie-breaker:** Against `minimal-change`, choose `minimal-change` when existing invariants still hold and the patch adds no misleading state or dead assumption; choose `redesign-from-first-principles` only when patching would preserve a rejected assumption, multiply edge cases, or break single-source ownership—and obtain plan approval before crossing an accepted interface or protocol boundary.
