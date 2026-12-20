# Compio Handoff (Archived Snapshot H001)

## 1. Live State
- **Date:** 2026-12-20
- **Outgoing provider:** Gemini (Antigravity, Neon High Master)
- **Mode:** `software`
- **Branch / HEAD:** `main` at `dd95824` (uncommitted working tree added upgraded `spec`/`plan`/`build` + standalone `handoff` skill; later committed as `ff598ce`)
- **Running jobs:** None

## 2. Current Objective & Active Links
- Harden Compio's standalone single-provider workflow across Claude Code, Codex, and Antigravity (cross-provider routing remains paused).
- Active references: [AGENTS.md](../AGENTS.md), [CLAUDE.md](../CLAUDE.md), [REVIEW_FEEDBACK.md](../REVIEW_FEEDBACK.md), [docs/INSTALLATION.md](../docs/INSTALLATION.md), [assets/model-policy.json](../assets/model-policy.json).

## 3. Done & Verified
- **Committed (`0b6b47a`, `dd95824`):** Operator-terminal research checkpoints, transitive staleness & symlink output checks, tiered `model_profile` (`routine_review`/`complex_review`), code-mediated `compio review-loop`, 31 internal principles migrated to `skills/research-engineering-mode/principles/`, multi-target `scripts/stage_plugin.py --target portable|claude|gemini|codex`, and root [CLAUDE.md](../CLAUDE.md).
- **Working tree at snapshot (later committed in `ff598ce`):** Upgraded [spec](../skills/spec/SKILL.md), [plan](../skills/plan/SKILL.md), and [build](../skills/build/SKILL.md) to dual-mode software + CompBio research skills; added standalone 3-layer [handoff](../skills/handoff/SKILL.md) skill and allowed handoff paths in [claude_master_guard.py](../scripts/claude_master_guard.py).
- **Verification:** `python3 scripts/validate.py` PASS (`54` skills, `31` internal principles, `12` Claude agents), `python3 -m unittest discover -s evals` PASS (`70/70` tests), `git diff --check` PASS.
