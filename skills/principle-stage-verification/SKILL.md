---
name: principle-stage-verification
description: Apply when choosing tests, checks, full suites, or expensive scientific runs.
---

# Stage verification

Use the cheapest check that directly tests the acceptance claim. Separate implementation verification from full scientific execution.

Use targeted checks in the edit loop, impacted integration checks at boundaries, a small end-to-end smoke before handoff, broader suites at phase or merge gates, and full experiments only after the protocol and implementation are accepted.

Rerun a check only when an input that can affect its conclusion changed. A software test verifies an implementation contract. It does not validate a scientific hypothesis.

