---
name: research-setup
description: Bootstrap core computational biology project state, immutable source boundaries, the source registry, and Claude Code, Codex and Antigravity guidance.
disable-model-invocation: true
---

# Research setup

Set up project state. Do not analyze the paper or implement the model during setup.

1. Identify the codebase configuration—(a) immutable baseline `sources/` + new code, (b) immutable baseline `sources/` + mutable working code, or (c) mutable handed-over codebase without a frozen baseline—and locate any primary baseline paper, supplement, original code, configs, checkpoints, and source data snapshots.
2. Confirm which source paths are permanently immutable registered baseline/reference sources, which paths hold mutable working or handed-over project code, and which project root will hold new work. Never freeze mutable handed-over project code as `B001`.
3. Copy only the missing core index, platform adapters, baseline artifacts, decision log, and source registry from `../../assets/project-template/`. Never overwrite an existing project file. Do not auto-copy `CODEBASE.md` during empty greenfield setup.
4. When a frozen baseline exists, register it as `B001` in `research/sources/SOURCES.tsv`, pinning code and data versions when known and leaving unknowns explicit. For a mutable handed-over codebase with no frozen paper baseline, record `NONE` (with rationale) in `RESEARCH.md` rather than registering mutable project code as `B001`; register external reference papers or snapshots separately as they arrive.
5. Replace template markers with known project facts (including codebase configuration and immutable vs. mutable paths). Initialize program state and an empty active-workstream table.
6. Keep `CLAUDE.md` and `AGENTS.md` as thin adapters that point to `HANDOFF.md` (when resuming prior work), optional `CODEBASE.md` (if present), `RESEARCH.md`, and the installed mode skill. Antigravity also reads `AGENTS.md`. Do not create bridge state until needed. An explicit worker assignment never activates Master mode.
7. Validate core artifacts. Create paper, idea, hypothesis, experiment, finding, and red-team collections only when the first real entity exists; their templates remain in the plugin. Create optional `CODEBASE.md` (from `../../assets/project-template/CODEBASE.md`, distinct from `research/ARCH.md`) on demand via a delegated `code-worker` only when onboarding an existing, handed-over, or multi-module repo.
8. Report created files, preserved files, codebase configuration, whether optional `CODEBASE.md` was deferred or queued for `code-worker`, unresolved inputs, and the command or action required to activate the plugin on the current platform.

