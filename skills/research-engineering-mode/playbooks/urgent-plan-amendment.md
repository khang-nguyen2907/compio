# Urgent plan amendment

- **Trigger:** A time-critical blocker, integrity/security defect, external deadline, or contradiction cannot be absorbed by the active plan without changing order, scope, or priority.
- **Roles:** Master (assesses blast radius, enforces approval gate, reconciles resume state); `code-worker` or `experiment-worker` (approved isolated lane only); `scope-reviewer` plus `code-reviewer`, `evaluation-reviewer`, or `biology-reviewer` matching what changed.

1. State the urgent outcome, deadline, grounding evidence, and why the active plan cannot absorb it normally.
2. Map blast radius: identify tasks, branches, resources, locked protocols, claims, and accepted evidence that may be delayed or invalidated.
3. **Authority gate:** obtain explicit operator approval before amending any objective, locked scientific protocol, split/metric/tolerance, authority boundary, external action, or material budget; never make silent protocol or scope edits.
4. Execute only inside an isolated lane/worktree with explicit verification and integration gates, leaving accepted work and immutable baselines intact.
5. Record the amendment, approving authority, rationale, rollback condition, and invalidated items in `PLAN.md`/`tasks/plan.md` and the decision log (`DECISIONS.tsv` when used).
6. Independently review the isolated change, then resume the original plan only after Master reconciles live state and evidence.

- **Failure / abort:** If required operator approval is absent, pause affected lanes only, preserve all accepted and baseline artifacts, and stop (`AWAITING_APPROVAL`). If the isolated fix fails verification or exceeds approved blast radius, abort and roll back the isolated lane without altering the original plan state.
- **Artifacts:** Recorded amendment, blast-radius/invalidation note, isolated lane diff/evidence, reviewer report, and updated plan/decision log.
- **Exit:** `AMENDED_AND_RESUMED` | `AMENDED_PENDING_EXECUTION` | `AWAITING_APPROVAL` | `ROLLED_BACK` | `ABORTED`
