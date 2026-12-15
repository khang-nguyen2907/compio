---
name: research-tdd
description: Use a cheap deterministic failing test before fixing a research-software behavior or regression.
---

# Research TDD

Use only when a public contract has a cheap local test target. Write a concrete failing behavioral test with an independently derived expected result. Confirm it fails for the intended reason, implement the smallest fix, and confirm it passes. Do not use full training or scientific experiments as TDD.

