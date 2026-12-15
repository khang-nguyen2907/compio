---
name: principle-test-behavior-not-implementation
description: Apply when writing, changing, keeping, or reviewing a deterministic test.
---

# Test behavior, not implementation

Drive a declared boundary with a concrete input and derive the expected result independently. The test must fail when the scientific or software contract breaks and survive an internal refactor that preserves the contract. Original-code compatibility is not correctness.

