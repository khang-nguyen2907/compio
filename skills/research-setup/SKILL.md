---
name: research-setup
description: Bootstrap core computational biology project state, immutable source boundaries, the source registry, and Claude Code, Codex and Antigravity guidance.
disable-model-invocation: true
---

# Research setup

Set up project state. Do not analyze the paper or implement the model during setup.

1. Locate the primary baseline paper, supplement, original code, configs, checkpoints, and source data snapshots.
2. Confirm which source paths are immutable and which project root will hold new work.
3. Copy only the missing core index, platform adapters, baseline artifacts, decision log, and source registry from `../../assets/project-template/`. Never overwrite an existing project file.
4. Register the baseline as `B001` in `research/sources/SOURCES.tsv`. Pin code and data versions when known; leave unknowns explicit.
5. Replace template markers with known project facts. Initialize program state and an empty active-workstream table.
6. Keep `CLAUDE.md` and `AGENTS.md` as thin adapters that point to `RESEARCH.md` and the installed mode skill. Antigravity also reads `AGENTS.md`. Do not create bridge state until needed. An explicit worker assignment never activates Master mode.
7. Validate core artifacts. Create paper, idea, hypothesis, experiment, finding, and red-team collections only when the first real entity exists; their templates remain in the plugin.
8. Report created files, preserved files, unresolved inputs, and the command or action required to activate the plugin on the current platform.

