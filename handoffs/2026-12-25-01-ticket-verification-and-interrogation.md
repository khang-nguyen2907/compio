# Handoff

## 1. Live State
- **Timestamp:** 2026-12-25 02:32 +09:00
- **Outgoing Provider:** antigravity
- **Mode:** software
- **Git:** `main` @ `8623e1d` (landed as `04b9ae1` on `origin/main`)
- **Dirty / Uncommitted:** None once this handoff commit landed
- **Running Background / GPU Jobs:** None

## 2. Current Objective & Active Links
Polish Compio for standalone single-provider use across Claude Code, Codex, and Antigravity (both Core Software Engineering and CompBio/ML Research), keeping cross-provider routing paused until single-provider UX, verification rigor, and token efficiency are solid.
- **Repo Guidance:** [AGENTS.md](../AGENTS.md), [CLAUDE.md](../CLAUDE.md), [README.md](../README.md)
- **Install & Staging:** [docs/INSTALLATION.md](../docs/INSTALLATION.md), [scripts/stage_plugin.py](../scripts/stage_plugin.py), [assets/model-policy.json](../assets/model-policy.json)
- **Spec / Plan / Build / Interrogate:** [spec](../skills/spec/SKILL.md), [plan](../skills/plan/SKILL.md), [build](../skills/build/SKILL.md), [research-interrogate](../skills/research-interrogate/SKILL.md), [research-red-team](../skills/research-red-team/SKILL.md)
- **Review Backlog:** [REVIEW_FEEDBACK.md](../REVIEW_FEEDBACK.md) (`#1`–`#14` resolved; only `#15` open P2)
- **Archive Index:** `handoffs/INDEX.tsv` (only consult if historical context is needed)

## 3. Done & Verified
- **`2626fbf`:** Fixed Claude standalone isolation in [scripts/stage_plugin.py](../scripts/stage_plugin.py) (`disallowedTools` Web/MCP restriction for 9 offline roles; stripped Codex-only `policy` from staged Claude marketplace).
- **`640f730`:** Implemented P2 `#14` (Core Engineering Engine vs CompBio Research Domain Pack logical layering across 17 files; unified `54` skills / `12` agents preserved).
- **`18d2e9d` & `7af417a`:** Clarified Claude `--plugin-dir` vs local marketplace install and Antigravity install cwd / `agy plugin validate .compio/plugin-gemini --strict` flag order in [docs/INSTALLATION.md](../docs/INSTALLATION.md).
- **`8623e1d`:** Upgraded delegated verification, ticket structure, and adversarial review across 11 files ([spec](../skills/spec/SKILL.md), [plan](../skills/plan/SKILL.md), [build](../skills/build/SKILL.md), [research-interrogate](../skills/research-interrogate/SKILL.md), [assets/project-template/research/PLAN.md](../assets/project-template/research/PLAN.md), [task-contract.md](../skills/research-engineering-mode/references/task-contract.md), and all 5 `agents/*-reviewer.md` prompts):
  - Added pre-approval `research-red-team` / `research-interrogate` gates in `spec` and `plan` for new ideas, protocol-locking, compute-heavy, or multi-wave work.
  - Replaced prose-heavy task blocks with scannable **Ticket Board** + atomic tickets (`Inputs`, `Steps`, `Deliverables`, `Budget & Do Not`, `Verify Command & Tier`, `Execution Gate`, `Review Attack Focus`), separated `Execution Gate` (`VALID/INVALID/INCONCLUSIVE`) from `Scientific Target` (`SUPPORTS/FALSIFIES/INCONCLUSIVE`), and restricted `Scientific Claim`/`Scientific Target` to scientific/eval/experiment tickets only.
  - Enforced `Green verify command != Acceptance`, reviewer-only `Review Attack Focus`, real artifact/log inspection, `FATAL/REPAIRABLE/UNVERIFIED -> VERDICT:` mapping, and Checkpoint Interrogation before `<ROUND>-REPORT`.
  - Independent `code-reviewer` (Round 2) and `scope-reviewer` (Round 2) both returned `VERDICT: PASS`. Re-staged `.compio/plugin-{claude,codex,gemini}`, validated `agy plugin validate .compio/plugin-gemini --strict` PASS (`54 skills · 12 agents`), and reinstalled `/Users/khangnhg/.gemini/config/plugins/compio`.
- **Verification:** `python3 scripts/validate.py` PASS (`54` skills, `12` agents), `python3 -m unittest discover -s evals` PASS (`70/70` tests), `git diff --check` PASS.

## 4. In-Progress / Unaccepted / Dirty State
- None.

## 5. Locked Decisions & Gotchas
- Keep cross-provider routing paused; every new capability must work standalone on Claude Code, Codex, and Antigravity independently.
- Keep one-way `Master -> routed skills` architecture (no reverse links from `spec`/`plan`/`handoff` back to `research-engineering-mode/SKILL.md`).
- Keep `Review Attack Focus` confidential to reviewers (never leak it into worker dispatch prompts) and keep `Execution Gate` strictly separate from `Scientific Target` so valid negative findings never trigger `REVISE` loops.
- `agy plugin validate` expects `[target]` before `[--strict]`, and older Linux `agy` builds may reject `--strict` as a directory path.
- `scripts/validate.py` validates all relative Markdown links inside `HANDOFF.md` and `handoffs/*.md` — archived handoffs must use `../` for root-relative links.

## 6. Blockers & Operator Decisions
- None.

## 7. Exact Resume Point
1. Pull latest `main` on `lab-pc` (and re-stage/reinstall Compio on Claude Code / Codex / Antigravity there) to test the upgraded ticket & adversarial interrogation workflow on real research tasks (e.g., `foundation-mhc-ii`).
2. Optional minor cleanups: sync older Review Packet phrasing in [research-code-review](../skills/research-code-review/SKILL.md) and [research-scope-review](../skills/research-scope-review/SKILL.md), add dedup-branch unit test in [evals/test_stage_plugin.py](../evals/test_stage_plugin.py), fix duplicate `Layer` header in [docs/USER_GUIDE.md](../docs/USER_GUIDE.md), and tackle `#15` (qualification diagnostics) when bridge work resumes.
- **Verify:** `python3 scripts/validate.py && python3 -m unittest discover -s evals && git diff --check`
