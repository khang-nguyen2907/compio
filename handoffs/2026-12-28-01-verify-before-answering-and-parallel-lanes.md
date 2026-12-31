# Handoff

## 1. Live State
- **Timestamp:** 2026-12-28 14:50 +09:00
- **Outgoing Provider:** antigravity
- **Mode:** software
- **Git:** `main` @ `eeb1b1a` (synced with `origin/main`)
- **Dirty / Uncommitted:** Only this `HANDOFF.md` sync update
- **Running Background / GPU Jobs:** None

## 2. Current Objective & Active Links
Harden Compio's standalone Master orchestration across Claude Code, Codex, and Antigravity so Master strictly uses LLM memory only to steer lookup, delegates bulk/multi-lane research and plan preflight in parallel, and backs every factual/design/architecture answer with verified local and external primary evidence.
- **Repo Guidance:** [AGENTS.md](../AGENTS.md), [CLAUDE.md](../CLAUDE.md), [README.md](../README.md)
- **Master & Grounding:** [research-engineering-mode](../skills/research-engineering-mode/SKILL.md), [evidence-grounding.md](../skills/research-engineering-mode/principles/evidence-grounding.md), [task-contract.md](../skills/research-engineering-mode/references/task-contract.md), [worker.md](../skills/research-engineering-mode/worker.md)
- **Research & Planning:** [research-literature-review](../skills/research-literature-review/SKILL.md), [playbooks/literature-review.md](../skills/research-engineering-mode/playbooks/literature-review.md), [research-arena](../skills/research-arena/SKILL.md), [research-architect](../skills/research-architect/SKILL.md), [research-teach](../skills/research-teach/SKILL.md), [plan](../skills/plan/SKILL.md)
- **Install & Staging:** [docs/INSTALLATION.md](../docs/INSTALLATION.md), [scripts/stage_plugin.py](../scripts/stage_plugin.py), [assets/model-policy.json](../assets/model-policy.json)
- **Archive Index:** `handoffs/INDEX.tsv` (only consult if historical context is needed)

## 3. Done & Verified
- **`eae9eff` (committed & pushed):** Standalone Master delegation boundary, `## Routine bounded dispatch`, 12-agent Option A, and verified Antigravity `code-worker` PNG vision via `read_file`.
- **`b7eb62c` (3 reviewed batches across 9 files, all independently reviewed `PASS`):**
  1. **Parallel Research & Plan Preflight:** Updated [SKILL.md](../skills/research-engineering-mode/SKILL.md) (bundle vs parallel fan-out), [research-literature-review](../skills/research-literature-review/SKILL.md) & [playbooks/literature-review.md](../skills/research-engineering-mode/playbooks/literature-review.md) (`2–3` parallel lanes: Lane A in-domain SOTA `literature-worker`, Lane B outer/cross-domain `literature-worker`, optional Lane C mapped strictly by permission contract—online `literature-worker` vs offline `code-explorer`/`data-worker`), [research-architect](../skills/research-architect/SKILL.md) (contracts/interfaces only, does not replace literature review/red-team), [plan](../skills/plan/SKILL.md) (`## Preflight Discovery` dispatching only needed `code-explorer`/`data-worker` in parallel, omitting `data-worker` on pure software plans). Reviewed `scope-reviewer` (`PASS`) + `code-reviewer` (`PASS` after Revise Round 1).
  2. **Verify-Before-Answering & Escape-Hatch Closure:** Updated [SKILL.md](../skills/research-engineering-mode/SKILL.md) (`150` lines), [evidence-grounding.md](../skills/research-engineering-mode/principles/evidence-grounding.md) (`12` lines), [research-arena](../skills/research-arena/SKILL.md) (`13` lines — frozen grounded evidence packet), [research-teach](../skills/research-teach/SKILL.md) (`20` lines — external verification via `literature-worker`), and [evals/behavior-cases.json](../evals/behavior-cases.json) (`master-escalates-architecture-proposal-to-parallel-research` + `master-verifies-discussion-qa-before-answering`). Closed default `[UNVERIFIED MODEL LEAD]` fallback (allowed only on explicit offline brainstorm request or blocked tools). Reviewed `scope-reviewer` (`PASS`) + `code-reviewer` (`PASS` after Revise Round 1).
  3. **Two-Part Question & Uncited Draft Loophole Closure:** Patched [SKILL.md](../skills/research-engineering-mode/SKILL.md) (lines 91–94) & [evidence-grounding.md](../skills/research-engineering-mode/principles/evidence-grounding.md) (line 9) so local reads (`losses.py`, `DATA.md`) never substitute for external `literature-worker` verification when also proposing ML/research methods, losses, or architectures, and uncited internal design drafts (`DESIGN-*.md`) never count as verified primary evidence. Reviewed `code-reviewer` (`PASS`).
- **`bca7a1c`:** Clarified official Codex CLI installer (`curl -fsSL https://chatgpt.com/codex/install.sh | sh`, avoiding old Snap `0.114.0`), `./.compio/plugin-codex`, and `codex plugin list --marketplace compio-local` in [docs/INSTALLATION.md](../docs/INSTALLATION.md).
- **Verification & Local Install:** `python3 scripts/validate.py` PASS (`54` skills, `12` agents), `python3 -m unittest discover -s evals` PASS (`70/70` tests), `git diff --check` PASS. Re-staged `.compio/plugin-gemini`, passed `agy plugin validate .compio/plugin-gemini --strict`, and reinstalled `/Users/khangnhg/.gemini/config/plugins/compio` (`54 skills · 12 agents`).

## 4. In-Progress / Unaccepted / Dirty State
- Uncommitted `HANDOFF.md` timestamp/sync refresh only (all code/docs commits `b7eb62c`, `bca7a1c`, `eeb1b1a` are already pushed to `origin/main`). No unfinished tasks or unaccepted candidates.

## 5. Locked Decisions & Gotchas
- Keep cross-provider routing paused; keep 12 agents (Option A) and one-way `Master -> routed skills` architecture (zero reverse links to `research-engineering-mode/SKILL.md`).
- Strictly align external MCP/web-search instructions to online roles (`literature-worker`, `novelty-reviewer`, `biology-reviewer` per `scripts/stage_plugin.py:42`); keep offline `code-explorer`/`data-worker` lanes local.
- Model knowledge steers only; `[UNVERIFIED MODEL LEAD]` is restricted strictly to explicit offline brainstorm requests or blocked verification tools. Local code/data (`OBSERVED`) and uncited `DESIGN-*.md` drafts never replace external primary evidence for SOTA/method/loss/bio recommendations.
- `scripts/validate.py` checks all relative Markdown links inside `HANDOFF.md` and `handoffs/*.md` — archived handoffs must use `../` for root-relative links.

## 6. Blockers & Operator Decisions
- None (optional UX follow-up: decide whether to add a 1-command `--install` flag to [scripts/stage_plugin.py](../scripts/stage_plugin.py) for `gemini`/`codex`/`all`).

## 7. Exact Resume Point
1. On `lab-pc` (Linux Antigravity & Codex), ensure `git pull origin main` includes `eeb1b1a`, re-stage and reinstall `--target gemini` (`agy plugin install .compio/plugin-gemini`) and `--target codex` (`codex plugin add compio@compio-local` + `cp .compio/plugin-codex/codex-agents/*.toml ~/.codex/agents/`), then live-test on the real `BCE / MSE / triplet loss` prompt in a fresh `foundation-mhc-ii` session to verify parallel `literature-worker` dispatch.
2. Optional ergonomic upgrade: add `--install` to [scripts/stage_plugin.py](../scripts/stage_plugin.py) so updating standalone Antigravity & Codex after `git pull` is a single command.
3. Optional follow-ups: update `agents/literature-worker.md:2` description if software-mode official-doc lookups will routinely route to it; minor cleanups from earlier backlog (`research-code-review`/`research-scope-review` wording sync, `evals/test_stage_plugin.py` dedup test, `docs/USER_GUIDE.md` duplicate `Layer` header, `#15` when bridge resumes).
- **Verify:** `python3 scripts/validate.py && python3 -m unittest discover -s evals && git diff --check`
