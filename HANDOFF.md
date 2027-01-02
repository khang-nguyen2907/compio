# Handoff

## 1. Live State
- **Timestamp:** 2027-01-02 11:51 +09:00
- **Outgoing Provider:** antigravity
- **Mode:** software
- **Git:** `main` @ `0b8f1c7` (1 commit ahead of `origin/main` @ `9a08da6` before committing this handoff)
- **Dirty / Uncommitted:** Clean after committing this handoff snapshot & archives
- **Running Background / GPU Jobs:** None

## 2. Current Objective & Active Links
Shipped one-command plugin updater **[scripts/update_plugin.py](scripts/update_plugin.py)** (for Antigravity, Codex, and Claude Code) and updated **Codex (`gpt-6.1-terra` + `gpt-6.2-sol`)** and **Claude Code (`claude-opus-5-6` + `claude-sonnet-5-6`)** model policies (`0b8f1c7`), following `9a08da6` (Gemini Helium, `data-worker`/`paper-analyst` upgrade, and cross-provider bridge soft-lock). Next up is pushing `main` to `origin/main` and running `scripts/update_plugin.py` on Codex / Claude machines (or scoping Wave 3 / backlog cleanup).
- **Updater & Staging:** [scripts/update_plugin.py](scripts/update_plugin.py), [scripts/stage_plugin.py](scripts/stage_plugin.py), [evals/test_update_plugin.py](evals/test_update_plugin.py)
- **Model Policy & Runtime:** [assets/model-policy.json](assets/model-policy.json), [assets/task-example.json](assets/task-example.json), [scripts/compio.py](scripts/compio.py), [scripts/validate.py](scripts/validate.py)
- **Guidance & Docs:** [SKILL.md](skills/research-engineering-mode/SKILL.md), [provider-orchestration.md](skills/research-engineering-mode/references/provider-orchestration.md), [README.md](README.md), [docs/INSTALLATION.md](docs/INSTALLATION.md)
- **Archive Index:** `handoffs/INDEX.tsv` (only consult if historical context is needed)

## 3. Done & Verified
- **`9a08da6` (on `origin/main`):** Adopted `gemini-helium` for Gemini `default_model`/`simple_implementation`/`routine_review` (keeping `code-worker` on `gemini-4-neon`), upgraded `data-worker` and `paper-analyst` to `complex_implementation` (`pro`), and soft-locked `scripts/compio.py` behind `COMPIO_ENABLE_BRIDGE=1` for standalone-only mode.
- **`0b8f1c7` (committed locally; dual-reviewed `PASS` by `code-reviewer` + `scope-reviewer`):**
  - **One-command updater (`scripts/update_plugin.py`, `0755`, stdlib):** Runs `git pull --ff-only` (`--no-pull`), `validate.py` (`--skip-validate`), atomic `.compio/` staging with `BaseException` rollback, and host install/sync flows across `gemini` (`agy`), `codex` (`codex` + `~/.codex/agents/*.toml`), and `claude` (`claude` marketplace add + update/install fallback). Supports `--target auto|all|gemini|codex|claude`, `--target {codex,gemini}` (unquoted/quoted/comma/repeated), `--dry-run`, and `--codex-agents-dir`. Covered by `16` isolated offline tests in `evals/test_update_plugin.py` and documented in `docs/INSTALLATION.md` & `README.md`.
  - **Codex & Claude 5.6 policy refresh:** Switched Codex `simple_implementation` (`medium`) and `routine_review` (`high`) from `gpt-6-luna` to `gpt-6.1-terra` (keeping `gpt-6.2-sol` on heavy roles and `gpt-6-luna` as fallback); upgraded Claude Code catalog & `role_defaults` from Opus/Sonnet 5.5 to `claude-opus-5-6` and `claude-sonnet-5-6` (`low`/`medium`/`high`/`xhigh`, `max` excluded; `claude-haiku-5-5` kept for light roles).
  - **Verification (`T4`):** `python3 scripts/validate.py` PASS (`54` skills, `12` agents), `python3 -m unittest discover -s evals` PASS (`103/103` tests), `git diff --check` PASS.
  - **Plugins:** Live `python3 scripts/update_plugin.py --no-pull --target gemini` succeeded and installed to `/Users/khangnhg/.gemini/config/plugins/compio` (`54` skills, `12` agents); `.compio/plugin-codex` and `.compio/plugin-claude` re-staged and verified.

## 4. In-Progress / Unaccepted / Dirty State
- None (zero unfinished tasks or unaccepted candidates). Local `main` is ahead of `origin/main` until pushed.

## 5. Locked Decisions & Gotchas
- **Standalone-only focus:** `scripts/compio.py` is soft-locked behind `COMPIO_ENABLE_BRIDGE=1` (`CROSS_PROVIDER_DISABLED`); standalone sessions use native subagents + `handoff`.
- **Official model IDs verified:** OpenAI Terra is `gpt-6.1-terra` (no `gpt-6.2-terra` exists); Claude 5.6 IDs are `claude-opus-5-6` / `claude-sonnet-5-6`; Antigravity Helium CLI slugs are `gemini-helium-{low,medium,high,xhigh}`.
- **Role tiers (`assets/model-policy.json`):** 9 `pro` / `complex` agents (`code-worker`, `experiment-worker`, `data-worker`, `paper-analyst`, plus 5 specialist reviewers) and 3 lighter agents (`code-explorer`, `literature-worker`, `scope-reviewer`).
- **Raw UTF-8 `24,000`-byte cap:** `SKILL.md` is `23,386B` (`614B` headroom); zero `\bcheap[a-z]*\b` wording enforced by `scripts/validate.py`.
- **Deferred backlog leads:** `agents/data-worker.md:9` and `playbooks/data-audit.md:8` still mention writing `DATA.md` while `data-worker.md` frontmatter disallows writes; minor wording syncs (`research-code-review`/`research-scope-review`, `SKILL.md:51,160`).

## 6. Blockers & Operator Decisions
- None. Push local commits to `origin/main` when ready.

## 7. Exact Resume Point
1. Run `git push origin main` to sync `0b8f1c7` (and this handoff commit) to `origin/main`.
2. On Codex / Claude / other machines, run `python3 /path/to/compio/scripts/update_plugin.py` (or `--target {codex,gemini}` / `--target claude`) to pull and update all installed plugins + `~/.codex/agents/*.toml` in one command.
3. If starting Wave 3 / backlog cleanup (`data-worker`/`data-audit` wording alignment, minor wording syncs), start via `spec` -> `plan` -> `build`.
- **Verify:** `python3 scripts/validate.py && python3 -m unittest discover -s evals && git diff --check`
