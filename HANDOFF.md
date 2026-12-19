# Compio Handoff

## 1. Live State
- **Date:** 2026-12-20
- **Outgoing provider:** Gemini (Antigravity, Neon High Master)
- **Mode:** `software`
- **Branch / HEAD:** `main` at `dd95824` (uncommitted working tree adds upgraded `spec`/`plan`/`build` + standalone `handoff` skill)
- **Running jobs:** None

## 2. Current Objective & Active Links
- Harden Compio's standalone single-provider workflow across Claude Code, Codex, and Antigravity (cross-provider routing remains paused).
- Active references: [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md), [REVIEW_FEEDBACK.md](REVIEW_FEEDBACK.md), [docs/INSTALLATION.md](docs/INSTALLATION.md), [assets/model-policy.json](assets/model-policy.json).

## 3. Done & Verified
- **Committed (`0b6b47a`, `dd95824`):** Operator-terminal research checkpoints, transitive staleness & symlink output checks, tiered `model_profile` (`routine_review`/`complex_review`), code-mediated `compio review-loop` (`<= 2` revise rounds, `worker_env()` sanitized checks, fail-closed `parse_verdict`), 31 internal principles migrated to `skills/research-engineering-mode/principles/`, multi-target `scripts/stage_plugin.py --target portable|claude|gemini|codex`, and root [CLAUDE.md](CLAUDE.md).
- **Uncommitted in working tree (reviewed `PASS`):**
  - Upgraded [spec](skills/spec/SKILL.md) (86 lines), [plan](skills/plan/SKILL.md) (67 lines), and [build](skills/build/SKILL.md) (49 lines) to full dual-mode (General Software Engineering + Computational Biology Research) operational skills with `Non-Goals`, 3-tier `Always`/`Ask First`/`Never` boundaries, vertical slicing, `tasks/plan.md` + `tasks/todo.md`, and research round checkpoints.
  - Added standalone 3-layer [handoff](skills/handoff/SKILL.md) skill (`HANDOFF.md` rolling snapshot `<= 80` lines + `handoffs/INDEX.tsv` + `handoffs/*.md` archive), allowed handoff files in [claude_master_guard.py](scripts/claude_master_guard.py), integrated routing/playbooks/docs, and added eval & unit-test coverage.
- **Verification:** `python3 scripts/validate.py` PASS (`54` skills, `31` internal principles, `12` Claude agents), `python3 -m unittest discover -s evals` PASS (`70/70` tests, including live `agy plugin validate --strict` on `--target gemini`), `git diff --check` PASS.

## 4. In-Progress / Unaccepted / Dirty State
- Uncommitted working-tree changes for upgraded `spec`/`plan`/`build` and new `handoff` skill are verified and ready to commit.

## 5. Locked Decisions & Gotchas
- Keep cross-provider routing paused until single-provider performance and ergonomics are solid on Claude Code, Codex, and Antigravity.
- `agy plugin validate --strict` only accepts model tiers (`pro`, `flash`, `flash_lite`, `inherit`) in Antigravity `agents/*.md` frontmatter, not raw slugs like `gemini-4-neon-medium`.
- Keep `.compio/`, local credentials, and temporary qualification evidence out of packages and commits.

## 6. Blockers & Operator Decisions
- None blocking. Ready to commit the current working tree and stage/install the updated plugin for Claude Code, Codex, and Antigravity.

## 7. Exact Resume Point
1. Inspect `git status --short` and commit the `spec`/`plan`/`build` + `handoff` milestone when ready.
2. Stage and install standalone plugins with `python3 scripts/stage_plugin.py --target <claude|gemini|codex> .compio/plugin-<provider>` to test on a real software or research project.
3. Optional next P2 items in [REVIEW_FEEDBACK.md](REVIEW_FEEDBACK.md): `#14` (Core Engineering vs CompBio Domain Pack layering) and `#15` (qualification diagnostics).
