# Stage verification

Use the most direct decisive check that fully tests the acceptance claim, avoiding redundant full-suite reruns during inner loops without downgrading behavioral coverage or edge cases. Separate implementation verification from full scientific execution.

Use targeted checks in the edit loop, impacted integration checks at boundaries, a small end-to-end smoke before handoff, broader suites at phase or merge gates, and full experiments only after the protocol and implementation are accepted.

Rerun a check only when an input that can affect its conclusion changed. A software test verifies an implementation contract. It does not validate a scientific hypothesis.

