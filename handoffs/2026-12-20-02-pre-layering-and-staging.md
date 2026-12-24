# Handoff

## 1. Live State
- **Timestamp:** 2026-12-20 16:24 +09:00
- **Outgoing Provider:** antigravity
- **Mode:** software
- **Git:** `main` @ `9709d9e` (synced with `origin/main`)
- **Dirty / Uncommitted:** None
- **Running Background / GPU Jobs:** None

## 2. Current Objective & Active Links
Polish Compio for standalone single-provider use across Claude Code, Codex, and Antigravity (both General Software Engineering and Computational Biology / ML Research), keeping cross-provider routing paused until single-provider UX and token efficiency are solid.
- **Repo Guidance:** [AGENTS.md](../AGENTS.md), [CLAUDE.md](../CLAUDE.md)
- **Install & Staging:** [docs/INSTALLATION.md](../docs/INSTALLATION.md), [scripts/stage_plugin.py](../scripts/stage_plugin.py), [assets/model-policy.json](../assets/model-policy.json)
- **Review Backlog:** [REVIEW_FEEDBACK.md](../REVIEW_FEEDBACK.md) (`#1`–`#13` resolved; `#14`–`#15` open P2)
- **Archive Index:** `handoffs/INDEX.tsv` (only consult if historical context is needed)

## 3. Done & Verified
- **`0b6b47a`:** Operator-terminal research checkpoints, transitive staleness + symlink checks, `routine_review`/`complex_review` tiers, code-mediated `compio review-loop` (`<= 2` revise rounds, `worker_env()` sanitized checks, fail-closed `parse_verdict`), Claude guard hardening, and 31 internal principles moved to `skills/research-engineering-mode/principles/` (`84 -> 53` skills, `-34%` frontmatter).
- **`dd95824`:** Single-source multi-target `scripts/stage_plugin.py --target portable|claude|gemini|codex` (Claude `model`/`effort`, Antigravity `pro`/`flash` + non-delegating allowlists, Codex `codex-agents/*.toml`), root `CLAUDE.md`, and `evals/test_stage_plugin.py`.
- **`ff598ce`:** Upgraded dual-mode [spec](../skills/spec/SKILL.md), [plan](../skills/plan/SKILL.md), and [build](../skills/build/SKILL.md); added standalone 3-layer [handoff](../skills/handoff/SKILL.md) skill and guard rules.
- **`9709d9e`:** Granted Web + MCP (`inheritMcp: true` on Antigravity; `web_search = "live"` on Codex) strictly to `literature-worker`, `novelty-reviewer`, and `biology-reviewer` while keeping the other 9 roles offline; updated role prompts & `task-contract.md` to prefer installed scientific MCPs/skills (Consensus, PubMed, OpenAlex, UniProt, ClinVar...).
- **Local Antigravity install:** Staged `.compio/plugin-gemini-mcp`, passed `agy plugin validate --strict`, and installed to `/Users/khangnhg/.gemini/config/plugins/compio` (`54 skills · 12 agents`).
- **Verification:** `python3 scripts/validate.py` PASS (`54` skills, `12` agents), `python3 -m unittest discover -s evals` PASS (`70/70` tests), `git diff --check` PASS.

## 4. In-Progress / Unaccepted / Dirty State
- None.

## 5. Locked Decisions & Gotchas
- Keep cross-provider routing paused; every new capability must work standalone on Claude Code, Codex, and Antigravity independently.
- `agy plugin validate --strict` only accepts model tiers (`pro`, `flash`, `flash_lite`, `inherit`) in Antigravity `agents/*.md` frontmatter, not raw slugs like `gemini-4-neon-medium`.
- Keep `spec`, `plan`, and `handoff` decoupled from reverse links back to `research-engineering-mode`: operator always starts in Master first, preserving one-way `Master -> routed skills` orchestration.
- `scripts/validate.py` checks all relative Markdown links inside `handoffs/*.md` — archived handoffs must use `../` for root-relative links.

## 6. Blockers & Operator Decisions
- None.

## 7. Exact Resume Point
1. Stage and verify standalone packages for Claude (`--target claude`) and Codex (`--target codex` + `codex-agents/*.toml`).
2. Implement P2 `#14` in [REVIEW_FEEDBACK.md](../REVIEW_FEEDBACK.md) (clean separation between Core Engineering Engine and CompBio Domain Pack).
3. Optional later P2: `#15` (qualification diagnostics) once cross-provider bridge work resumes.
- **Verify:** `python3 scripts/validate.py && python3 -m unittest discover -s evals && git diff --check`
