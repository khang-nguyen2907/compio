# Research feature

**Trigger:** Adding or modifying research software behavior, pipeline functionality, or data/model/evaluation contracts beyond a routine tiny fix; requires an approved specification and accepted plan ticket before any implementation begins.
**Roles:** `code-explorer` traces callers, consumers, and representation states (read-only); `code-worker` implements the approved ticket in isolated scope; `code-reviewer` and `scope-reviewer` review every candidate (add `biology-reviewer`, `evaluation-reviewer`, or `reproducibility-reviewer` when those boundaries are touched).

1. Confirm the approved spec, accepted plan ticket ID, changed behavior, and affected data/interface contracts exist before editing.
2. Trace callers, consumers, representation states, and scientific outputs; escalate missing contract decisions to Master.
3. Settle interfaces, module ownership, and boundary invariants before implementation.
4. Implement only the assigned ticket inside its declared write scope without altering locked protocols or baselines.
5. Run targeted `T1` and affected integration `T2` checks—adding an end-to-end smoke `T3` when crossing a real pipeline boundary (tiers defined in [task-contract.md](../references/task-contract.md#required-task-details)).
6. Submit diff, logs, and blast-radius pointers for independent review (never self-accept).
7. Master inspects candidate evidence and review verdicts to accept, revise, or reject the ticket.

**Failure / Escalate:** If the spec/plan is unapproved, a ticket lacks required fields from [task-contract.md](../references/task-contract.md#required-task-details), or implementation requires crossing write scope/locked contracts, stop and return `SPECIFICATION_INCOMPLETE` or escalate to Master.
**Artifacts:** Approved feature diff, tier-matched test/smoke evidence, and review verdicts linked on the ticket board.

Exit: `ACCEPTED` | `REVISED` | `SPECIFICATION_INCOMPLETE` | `BLOCKED` | `INCONCLUSIVE`
