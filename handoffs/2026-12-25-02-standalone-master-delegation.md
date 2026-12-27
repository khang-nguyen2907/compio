# Handoff

## 1. Live State
- **Timestamp:** 2026-12-25 13:06 +09:00
- **Outgoing Provider:** antigravity
- **Mode:** software
- **Git:** `main` @ `eae9eff` (synced with `origin/main`)
- **Dirty / Uncommitted:** Only this handoff update (`HANDOFF.md`, `handoffs/INDEX.tsv`, `handoffs/2026-12-25-01-ticket-verification-and-interrogation.md`)
- **Running Background / GPU Jobs:** None

## 2. Current Objective & Active Links
Polish Compio for standalone single-provider use across Claude Code, Codex, and Antigravity (both Core Software Engineering and CompBio/ML Research), keeping cross-provider routing paused until single-provider UX, delegation discipline, verification rigor, and token efficiency are solid.
- **Repo Guidance:** [AGENTS.md](../AGENTS.md), [CLAUDE.md](../CLAUDE.md), [README.md](../README.md)
- **Master Delegation & Contracts:** [research-engineering-mode](../skills/research-engineering-mode/SKILL.md), [task-contract.md](../skills/research-engineering-mode/references/task-contract.md), [worker.md](../skills/research-engineering-mode/worker.md), [code-worker.md](../agents/code-worker.md)
- **Install & Staging:** [docs/INSTALLATION.md](../docs/INSTALLATION.md), [scripts/stage_plugin.py](../scripts/stage_plugin.py), [assets/model-policy.json](../assets/model-policy.json)
- **Spec / Plan / Build / Interrogate:** [spec](../skills/spec/SKILL.md), [plan](../skills/plan/SKILL.md), [build](../skills/build/SKILL.md), [research-interrogate](../skills/research-interrogate/SKILL.md), [research-red-team](../skills/research-red-team/SKILL.md)
- **Review Backlog:** [REVIEW_FEEDBACK.md](../REVIEW_FEEDBACK.md) (`#1`–`#14` resolved; only `#15` open P2)
- **Archive Index:** `handoffs/INDEX.tsv` (only consult if historical context is needed)

## 3. Done & Verified
- **`8623e1d` & `04b9ae1`:** Upgraded delegated verification, Ticket Board, `Execution Gate` vs `Scientific Target` separation, and adversarial `research-interrogate` gates (`54` skills, `12` agents).
- **`eae9eff`:** Diagnosed standalone Master self-execution (from `foundation-mhc-ii` 6-figure `B001-ERROR-AND-LEAKAGE-ANALYSIS.md` incident), ran pre-approval `research-interrogate` (`code-reviewer` + `scope-reviewer`), and implemented v2 Standalone Master Delegation & Token-Efficiency across 7 files:
  - [SKILL.md](../skills/research-engineering-mode/SKILL.md) (`146` lines): renamed `"final report"` -> `"final operator synthesis"`, added category-based Master Boundary aligned with canonical coordination paths, added token-efficiency rule (bundle one deliverable into one worker; match review tier to risk) and Native Subagent Role Routing, while preserving `master-readonly-fast-path` and standalone bridge safeguard.
  - [task-contract.md](../skills/research-engineering-mode/references/task-contract.md) & [worker.md](../skills/research-engineering-mode/worker.md): added `## Routine bounded dispatch` with hard disqualifiers (blocking bypass of `spec -> plan -> build`, immutable sources, splits/metrics/eval/feature/architecture code, and review), grounding inputs (`plotting/eval scripts`, `EVAL.md`/metrics JSON, `Reader & Depth`), anti-tampering clause, and proportional review; removed stale `reviewer` check from `worker.md:8`.
  - [agents/code-worker.md](../agents/code-worker.md), [assets/project-template/AGENTS.md](../assets/project-template/AGENTS.md), [assets/project-template/CLAUDE.md](../assets/project-template/CLAUDE.md), [evals/behavior-cases.json](../evals/behavior-cases.json): kept 12 agents (Option A) covering code/docs/report artifacts (conditional body links only, zero frontmatter bloat), updated templates to standalone-first `qualified native subagents`, and added `master-delegates-multi-figure-report-guide`.
  - Independent `scope-reviewer` (`PASS`) and `code-reviewer` (`PASS` after Revise Round 1). Re-staged `.compio/plugin-gemini`, passed `agy plugin validate .compio/plugin-gemini --strict`, reinstalled `/Users/khangnhg/.gemini/config/plugins/compio`, and verified `code-worker` PNG vision via `read_file` in a live Antigravity smoke check (4/4 visual attributes exact).
- **Verification:** `python3 scripts/validate.py` PASS (`54` skills, `12` agents), `python3 -m unittest discover -s evals` PASS (`70/70` tests), `git diff --check` PASS.

## 4. In-Progress / Unaccepted / Dirty State
- Uncommitted handoff update (`HANDOFF.md`, `handoffs/INDEX.tsv`, `handoffs/2026-12-25-01-ticket-verification-and-interrogation.md`). No unfinished implementation tasks or unaccepted candidates.

## 5. Locked Decisions & Gotchas
- Keep cross-provider routing paused; every new capability must work standalone on Claude Code, Codex, and Antigravity independently.
- Keep **12 agents (Option A)**: do not add a 13th `doc-worker` on `simple_implementation` (Codex maps `simple_implementation` to `gpt-6-luna (low)`, too weak for dense scientific figure interpretation).
- Routine bounded dispatch is strictly fenced by hard disqualifiers and proportional independent review; never allow Master-invented `NONE` without operator approval recorded in the accepted plan or `research/decisions/DECISIONS.tsv`.
- Already-bootstrapped external projects (e.g., `foundation-mhc-ii`) will not have existing `AGENTS.md`/`CLAUDE.md` overwritten by `research-setup`; update them manually if desired, and re-stage `--target claude|codex` (copying `codex-agents/*.toml`) before updating Claude/Codex installs.
- `scripts/validate.py` validates all relative Markdown links inside `HANDOFF.md` and `handoffs/*.md` — archived handoffs must use `../` for root-relative links.

## 6. Blockers & Operator Decisions
- None (decide whether to commit and push this handoff update).

## 7. Exact Resume Point
1. Commit (and optionally push) this handoff update if you want `HANDOFF.md` synced to `origin/main` for `lab-pc`.
2. Re-stage `--target claude` and `--target codex` if using Claude Code / Codex standalone, and test live standalone Master delegation (plus optional 1-figure PNG vision smoke check on Claude/Codex) on real research tasks (e.g., `foundation-mhc-ii`).
3. Optional minor cleanups: sync older Review Packet phrasing in [research-code-review](../skills/research-code-review/SKILL.md) and [research-scope-review](../skills/research-scope-review/SKILL.md), add dedup-branch unit test in [evals/test_stage_plugin.py](../evals/test_stage_plugin.py), fix duplicate `Layer` header in [docs/USER_GUIDE.md](../docs/USER_GUIDE.md), and tackle `#15` (qualification diagnostics) when bridge work resumes.
- **Verify:** `python3 scripts/validate.py && python3 -m unittest discover -s evals && git diff --check`
