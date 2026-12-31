# Handoff

## 1. Live State
- **Timestamp:** 2026-12-31 15:44 +09:00
- **Outgoing Provider:** antigravity
- **Mode:** software
- **Git:** `main` @ `ad76e9b` (local commits ahead of `origin/main` `59cd79d`; not pushed)
- **Dirty / Uncommitted:** None after committing this handoff snapshot
- **Running Background / GPU Jobs:** None

## 2. Current Objective & Active Links
Maintain and harden Compio's standalone Master/worker orchestration, session startup, codebase onboarding, and cost-discipline guardrails across Claude Code, Codex, and Antigravity. Wave 1 maintenance (`SPEC.md`, `T1`–`T5`) is completed and committed (`ad76e9b`); next up is Maintenance Wave 2 (`SKILL.md` transferable routing + leaf upgrades).
- **Spec & Plan (Completed Wave 1):** [SPEC.md](SPEC.md), [tasks/plan.md](tasks/plan.md), [tasks/todo.md](tasks/todo.md)
- **Repo Guidance:** [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md), [README.md](README.md)
- **Core Contracts & Templates:** [SKILL.md](skills/research-engineering-mode/SKILL.md), [worker.md](skills/research-engineering-mode/worker.md), [guard-the-budget.md](skills/research-engineering-mode/principles/guard-the-budget.md), [task-contract.md](skills/research-engineering-mode/references/task-contract.md), [CODEBASE.md template](assets/project-template/CODEBASE.md), [code-explorer.md](agents/code-explorer.md)
- **Validator & Evals:** [scripts/validate.py](scripts/validate.py), [evals/test_validate.py](evals/test_validate.py), [evals/behavior-cases.json](evals/behavior-cases.json)
- **Archive Index:** `handoffs/INDEX.tsv` (only consult if historical context is needed)

## 3. Done & Verified
- **`ad76e9b` (committed locally; 38 files; `T1`–`T5` all `ACCEPTED` with independent `scope-reviewer` & `code-reviewer` PASS):**
  - Removed all `\bcheap[a-z]*\b` wording across active prompts, templates, evals, and docs (`0` remaining matches) and added regression enforcement in [scripts/validate.py](scripts/validate.py) backed by 11 negative/regression unit tests in [evals/test_validate.py](evals/test_validate.py).
  - Added optional SHA-stamped [assets/project-template/CODEBASE.md](assets/project-template/CODEBASE.md) (`40` lines, `Indexed @ <short-sha>` + `git diff --name-only <short-sha>..HEAD` + `git status --short`, delegated to `code-worker`, distinct from `research/ARCH.md`) and 3 research codebase configurations supporting mutable handed-over codebases without freezing them as `B001`.
  - Synced `HANDOFF.md`-first startup across [SKILL.md](skills/research-engineering-mode/SKILL.md), [assets/project-template/AGENTS.md](assets/project-template/AGENTS.md), [CLAUDE.md](assets/project-template/CLAUDE.md), [research-recall](skills/research-recall/SKILL.md), [handoff](skills/handoff/SKILL.md), and [session-pickup.md](skills/research-engineering-mode/playbooks/session-pickup.md) (with standalone vs. guarded bridge `git` separation).
  - Defined `master-readonly-fast-path` by reading purpose (orientation + bounded accepted artifacts + targeted `file:line` anti-cheat spot-checks vs. delegated bulk sweeps) and embedded coarse-to-fine, parallel batching, stop-on-sufficiency, non-corner-cutting, and soft scope-escalation habits in [worker.md](skills/research-engineering-mode/worker.md) and [agents/code-explorer.md](agents/code-explorer.md).
  - Added 3 new schema-valid cases in [evals/behavior-cases.json](evals/behavior-cases.json) (`42` total) and synced [README.md](README.md), [docs/USER_GUIDE.md](docs/USER_GUIDE.md), [docs/SETUP_RESEARCH_PROJECT.md](docs/SETUP_RESEARCH_PROJECT.md), and [docs/COMPIO_CAPABILITY_MAP.md](docs/COMPIO_CAPABILITY_MAP.md).
- **Verification:** `python3 scripts/validate.py` PASS (`54` skills, `12` agents), `python3 -m unittest discover -s evals` PASS (`81/81` tests including Gemini staging + `agy plugin validate --strict`), `git diff --check` PASS.

## 4. In-Progress / Unaccepted / Dirty State
- None. Local `main` is ahead of `origin/main` (not yet pushed); local Antigravity plugin (`/Users/khangnhg/.gemini/config/plugins/compio`) is still on `59cd79d` until re-staged & reinstalled.

## 5. Locked Decisions & Gotchas
- **Antigravity 24,000-byte strict body cap:** `agy plugin validate --strict` truncates `SKILL.md` bodies past `24,000` bytes. `skills/research-engineering-mode/SKILL.md` is currently `163/220` lines and `22,602/24,000` body bytes (`1,398` bytes headroom) — **Wave 2 must stay under `24,000` bytes** (not just line count).
- **Never use `cheap*` wording** in active prompts (`scripts/validate.py` blocks `\bcheap[a-z]*\b`); always prioritize decisive/high-signal depth and only eliminate mechanical waste.
- **`CODEBASE.md` ownership:** Strictly optional/on-demand (not auto-scaffolded on empty greenfield repos) and authored/refreshed by delegated `code-worker` (`claude_master_guard.py` `COORDINATION_FILES` stays unchanged).
- **Agreed Wave 2 routing design (transferable, no extra routing-catalog file):** Keep routing inside `SKILL.md` without rigid stage locks — clarify signal-based `Principles`, add 3–6 word intent micro-descriptions on `Routed skills`, use goal/symptom micro-narratives on `Playbooks` (clarifying ~10 `Playbooks` vs `Routed skills` pairs), and upgrade the 25 skeleton playbooks (`9–11` lines) + 7 aphoristic principles (`usefulness-first`, `build-the-lever`, `sequence-verifiable-units`, `outcome-oriented-execution`, `redesign-from-first-principles`, `model-the-domain`, `minimize-reader-load`).
- `scripts/validate.py` scans all relative Markdown links inside `HANDOFF.md` and `handoffs/*.md` (including inline backtick spans); archived handoffs must use `../` for root-relative links.

## 6. Blockers & Operator Decisions
- Decide when to push `main` (`ad76e9b` + handoff commit) to `origin/main` and reinstall local Antigravity/Codex plugins.

## 7. Exact Resume Point
1. Optionally push `main` to `origin/main` and re-stage/reinstall local plugin (`rm -rf .compio/plugin-gemini && python3 scripts/stage_plugin.py .compio/plugin-gemini --target gemini && agy plugin validate .compio/plugin-gemini --strict && agy plugin install .compio/plugin-gemini`).
2. Start **Maintenance Wave 2 (`spec -> plan -> build`)**:
   - Redesign routing inside [skills/research-engineering-mode/SKILL.md](skills/research-engineering-mode/SKILL.md) (staying `<= 24,000` body bytes, keeping full transferability across `Principles`, `Routed skills`, and `Playbooks`).
   - Upgrade the 25 skeleton playbooks (`12–20` lines operational contract: trigger, roles, failure/abort, artifact, exit enum) and sharpen the 7 aphoristic principles (`6–10` lines: rule, anti-pattern, conflict tie-breaker).
3. Optional backlog: `--install` flag for [scripts/stage_plugin.py](scripts/stage_plugin.py); minor cleanups (`research-code-review`/`research-scope-review` wording sync, `docs/INSTALLATION.md:206` mutable handed-over note, `#15` when bridge resumes).
- **Verify:** `python3 scripts/validate.py && python3 -m unittest discover -s evals && git diff --check`
