---
name: principle-trace-representation-state
description: Apply when biological data or tensors cross a preprocessing, module, mathematical, ML, or interpretation boundary.
---

# Trace representation state

At each relevant boundary, name the shape or schema, dimension meanings, dtype, units, mask, normalization, biological entity, producer, and consumer.

For each operation, state the input and output state, mathematics, information preserved or lost, invariance or inductive bias, computational benefit, failure mode, ML role, and supported biological interpretation.

Map paper notation to code layout. Record mismatches. Choosing an aggregation operator chooses which information downstream computation can no longer inspect.

