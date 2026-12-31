---
name: research-tdd
description: Use a direct deterministic failing test before fixing a research-software behavior or regression.
---

# Research TDD

Use only when a public contract has a direct local deterministic test target. Write a concrete failing behavioral test with an independently derived expected result, avoiding redundant full-suite reruns during inner loops without weakening behavioral coverage or edge cases. Confirm it fails for the intended reason, implement the smallest fix, and confirm it passes. Do not use full training or scientific experiments as TDD.

