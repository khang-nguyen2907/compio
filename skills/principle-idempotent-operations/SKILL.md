---
name: principle-idempotent-operations
description: Apply to downloads, preprocessing, training, evaluation, artifact updates, retries, and resumed runs.
---

# Make operations idempotent

Repeated execution after partial completion must converge to the same declared state. Fingerprint inputs, isolate outputs, make completed units detectable, and never treat a stale artifact as current evidence.

