# Build the lever

Build the script, validator, dataset manifest, experiment harness, or skill that performs or proves the work rather than relying on a one-time manual result.

- **Build check:** Create a reusable lever when any condition holds: (1) the step will run `>= 2` times (across seeds, splits, waves, or reviews), (2) the result must be rerunnable for provenance or audit, or (3) a mechanical rule can be enforced instead of re-checked by prose (`encode-lessons-in-structure`).
- **Anti-pattern:** Running ad-hoc inline shell commands whose outputs cannot be regenerated, hand-editing generated tables or manifests, or building a generalized framework for a single exploratory check before the requirement recurs.
- **Tie-breaker:** Against `minimal-change`, build the smallest rerunnable script or check when repetition, auditability, or failure risk warrants it; defer to `minimal-change` (a one-off command with recorded command and output) for true throwaway probes that will not rerun and carry no acceptance claim.
