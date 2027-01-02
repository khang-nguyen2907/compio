# Handoff

## 1. Live State
- **Timestamp:** 2027-01-02 11:25 +09:00
- **Outgoing Provider:** antigravity
- **Mode:** software
- **Git:** `main` @ `9a08da6` (synced with `origin/main`)
- **Dirty / Uncommitted:** Only handoff snapshot & archives (`HANDOFF.md`, `handoffs/INDEX.tsv`, `handoffs/2026-12-31-02-wave2-spec-plan-approved.md`, `handoffs/2027-01-01-01-wave2-completed.md`)
- **Running Background / GPU Jobs:** None

## 2. Current Objective & Active Links
Adopted **Gemini Helium (`gemini-helium`)**, upgraded **`data-worker` and `paper-analyst`** to `complex_implementation` (with Codex `simple_implementation` raised to `medium`), and **soft-locked the optional cross-provider bridge** for standalone-only focus (`9a08da6`, pushed to `origin/main`), with the local Antigravity plugin reinstalled and Codex staged. Next up is syncing Codex / other machines to `9a08da6` or scoping Wave 3 / backlog cleanup.
- **Model Policy & Runtime:** [assets/model-policy.json](../assets/model-policy.json), [scripts/compio.py](../scripts/compio.py), [scripts/stage_plugin.py](../scripts/stage_plugin.py), [scripts/validate.py](../scripts/validate.py)
- **Guidance & Docs:** [SKILL.md](../skills/research-engineering-mode/SKILL.md), [provider-orchestration.md](../skills/research-engineering-mode/references/provider-orchestration.md), [README.md](../README.md), [docs/INSTALLATION.md](../docs/INSTALLATION.md)
- **Completed Wave 2 Spec & Plan:** [SPEC.md](../SPEC.md), [tasks/plan.md](../tasks/plan.md), [tasks/todo.md](../tasks/todo.md)
- **Archive Index:** `handoffs/INDEX.tsv` (only consult if historical context is needed)

## 3. Done & Verified
- **`9a08da6` (committed & synced with `origin/main`; 11 files; all 3 changes independently reviewed `PASS` by `code-reviewer` + `scope-reviewer`):**
  - **Gemini Helium adoption:** Verified live `agy models` slugs (`gemini-helium-{low,medium,high,xhigh}`); switched Gemini `default_model`, `simple_implementation` (`medium`), and `routine_review` (`high`) from `gemini-4-hydrogen` to `gemini-helium` while keeping `code-worker`/`complex_implementation` on `gemini-4-neon` (`medium`) and retaining `gemini-4-hydrogen` as fallback. Updated `stage_plugin.py` to map both `gemini-helium` and `gemini-4-hydrogen` to `flash` tier.
  - **Cross-provider bridge soft-lock (standalone-only default):** Locked `scripts/compio.py` fail-closed (`CROSS_PROVIDER_DISABLED`, exit `2`, zero `.compio/` creation or `.pstack/` migration) unless `COMPIO_ENABLE_BRIDGE=1` is set. After `code-reviewer` `R1` catch, `launch_master()` prepends `env COMPIO_ENABLE_BRIDGE=1` to `command_prefix` so opted-in Masters stay compatible with `claude_master_guard.py` even when shells strip `COMPIO_*`, while `bridge.worker_env()` keeps workers stripped. Updated `SKILL.md` (`167/220` lines, `23,386/24,000` raw UTF-8 body bytes), `provider-orchestration.md`, `README.md`, and `docs/INSTALLATION.md`.
  - **Role tier upgrade (Option 1 across Gemini, Codex, Claude):** Upgraded `data-worker` and `paper-analyst` to `complex_implementation` (`pro` / `gpt-6.2-sol high` / `claude-sonnet-5-5 high`), kept `code-explorer` and `literature-worker` on `simple_implementation` (`flash` / `gpt-6-luna medium`) and `scope-reviewer` on `routine_review`, and raised Codex `simple_implementation` effort from `low` to `medium`.
  - **Verification (`T4`):** `python3 scripts/validate.py` PASS (`54` skills, `12` agents), `python3 -m unittest discover -s evals` PASS (`87/87` tests), `git diff --check` PASS, live `python3 scripts/compio.py --project /tmp status` confirmed `CROSS_PROVIDER_DISABLED` (`EXIT=2`).
  - **Plugins:** Re-staged `.compio/plugin-gemini` (`agy plugin validate --strict` PASS) and reinstalled to `/Users/khangnhg/.gemini/config/plugins/compio` (`data-worker.md`/`paper-analyst.md` = `pro`, `code-explorer.md` = `flash`); re-staged `.compio/plugin-codex` (`codex-agents/*.toml` verified).

## 4. In-Progress / Unaccepted / Dirty State
- Only uncommitted handoff snapshot & archives (`HANDOFF.md`, `handoffs/INDEX.tsv`, `handoffs/2026-12-31-02-wave2-spec-plan-approved.md`, `handoffs/2027-01-01-01-wave2-completed.md`). Zero unfinished tasks or unaccepted candidates.

## 5. Locked Decisions & Gotchas
- **Standalone-only focus:** `scripts/compio.py` is soft-locked behind `COMPIO_ENABLE_BRIDGE=1`; standalone sessions route exclusively through native subagents + `handoff`.
- **Role tiers (`assets/model-policy.json`):** 9 `pro` agents (`code-worker`, `experiment-worker`, `data-worker`, `paper-analyst`, plus 5 specialist reviewers) and 3 `flash` agents (`code-explorer`, `literature-worker`, `scope-reviewer`).
- **Raw UTF-8 `24,000`-byte body cap:** `SKILL.md` sits at `23,386B` (`614B` headroom); zero `\bcheap[a-z]*\b` wording enforced by `scripts/validate.py`.
- **Deferred backlog leads:** `agents/data-worker.md:9` and `playbooks/data-audit.md:8` still mention writing `DATA.md` while `data-worker.md` frontmatter disallows writes; optional `--install` flag for `scripts/stage_plugin.py`; minor wording syncs (`research-code-review`/`research-scope-review`, `docs/INSTALLATION.md`, `SKILL.md:51,160`).

## 6. Blockers & Operator Decisions
- None. Decide whether to commit/push the handoff snapshot & archives and whether to open a Wave 3 / backlog cleanup spec.

## 7. Exact Resume Point
1. Optionally commit and push the handoff snapshot & archives (`HANDOFF.md`, `handoffs/INDEX.tsv`, `handoffs/2026-12-31-02-wave2-spec-plan-approved.md`, `handoffs/2027-01-01-01-wave2-completed.md`).
2. On Codex / other machines, `git pull` (`9a08da6`), run `python3 scripts/stage_plugin.py --target codex .compio/plugin-codex` (or `gemini`), and update `~/.codex/agents/*.toml` (or the installed plugin).
3. If starting Wave 3 / backlog cleanup (e.g., `data-worker`/`data-audit` wording alignment, `stage_plugin.py --install`, docs sync), start via `spec` -> `plan` -> `build`.
- **Verify:** `python3 scripts/validate.py && python3 -m unittest discover -s evals && git diff --check`
