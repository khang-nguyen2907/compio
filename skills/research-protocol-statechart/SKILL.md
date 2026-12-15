---
name: research-protocol-statechart
description: Draw and check task, experiment, or evidence-state transitions when workflow correctness depends on legal ordering and recovery.
---

# Research protocol statechart

Extract states, transitions, guards, actors, and forbidden states from the accepted protocol. Draw a Mermaid statechart. Check that review precedes expensive execution, result inspection cannot change locked gates, failure and interruption have recovery paths, and only the Master can accept a task. Report shortest invalid paths.

