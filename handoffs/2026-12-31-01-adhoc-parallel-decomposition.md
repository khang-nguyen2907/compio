# Handoff

## 1. Live State
- **Timestamp:** 2026-12-31 13:52 +09:00
- **Outgoing Provider:** antigravity
- **Mode:** software
- **Git:** `main` @ `59cd79d` (synced with `origin/main`)
- **Dirty / Uncommitted:** Only this handoff snapshot & archive (`HANDOFF.md`, `handoffs/INDEX.tsv`, `handoffs/2026-12-28-01-verify-before-answering-and-parallel-lanes.md`)
- **Running Background / GPU Jobs:** None

## 2. Current Objective & Active Links
Harden Compio's standalone Master orchestration across Claude Code, Codex, and Antigravity so Master autonomously decomposes ad-hoc multi-part chat requests across parallel role-matched workers, never dumps mixed work onto one catch-all worker, and grounds all factual/design/architecture answers in verified local and external primary evidence.
- **Repo Guidance:** [AGENTS.md](../AGENTS.md), [CLAUDE.md](../CLAUDE.md), [README.md](../README.md)
- **Master & Delegation:** [research-engineering-mode](../skills/research-engineering-mode/SKILL.md), [research-swarm](../skills/research-swarm/SKILL.md), [task-contract.md](../skills/research-engineering-mode/references/task-contract.md), [worker.md](../skills/research-engineering-mode/worker.md), [evidence-grounding.md](../skills/research-engineering-mode/principles/evidence-grounding.md)
- **Roles & Evals:** [agents/literature-worker.md](../agents/literature-worker.md), [evals/behavior-cases.json](../evals/behavior-cases.json), [scripts/validate.py](../scripts/validate.py)
- **Install & Staging:** [docs/INSTALLATION.md](../docs/INSTALLATION.md), [scripts/stage_plugin.py](../scripts/stage_plugin.py), [assets/model-policy.json](../assets/model-policy.json)
- **Archive Index:** `handoffs/INDEX.tsv` (only consult if historical context is needed)

## 3. Done & Verified
- **`59cd79d` (committed & pushed; 7 files; `scope-reviewer` PASS + `code-reviewer` PASS after Revise Round 1):**
  - Closed the **Single Catch-All Worker Anti-Pattern** on unplanned multi-part chat requests (e.g., IEDB data check + supplementary public datasets + library API capability + server environment readiness without a pre-written `SPEC.md`/`PLAN.md`).
  - Updated [SKILL.md](../skills/research-engineering-mode/SKILL.md) (`160` lines) and [research-swarm](../skills/research-swarm/SKILL.md) (`26` lines, zero reverse links) with mandatory **Decompose before dispatch** along both independent sources/questions (`2–4` parallel lanes) and capability/permission boundaries (online `literature-worker` vs. offline non-mutating `code-worker` env probe, `data-worker`, `code-explorer`, `paper-analyst`).
  - Added `### Ad-hoc read-only discovery dispatch` in [task-contract.md](../skills/research-engineering-mode/references/task-contract.md) and tightened [worker.md](../skills/research-engineering-mode/worker.md) (`SPECIFICATION_INCOMPLETE` fail-closed on missing `Read-only`/discovery fields; hard disqualifiers enforced across all routine tasks; native `code-worker` read-only env probes restricted to non-mutating checks).
  - Expanded [agents/literature-worker.md](../agents/literature-worker.md) to cover primary literature, public biological/ML databases & datasets (IEDB, UniProt, PDB, ClinVar, ChEMBL), and official library/API docs.
  - Added eval case `master-decomposes-adhoc-multidomain-feasibility-in-parallel` in [evals/behavior-cases.json](../evals/behavior-cases.json) and 2 automated invariants in [scripts/validate.py](../scripts/validate.py).
- **Prior milestones (synced on `origin/main`):** `eae9eff` (standalone delegation boundary), `b7eb62c` (verify-before-answering, parallel literature lanes, plan preflight), `bca7a1c` (official Codex CLI install docs), `eeb1b1a` (prior handoff archive).
- **Verification & Local Install:** `python3 scripts/validate.py` PASS (`54` skills, `12` Claude agents), `python3 -m unittest discover -s evals` PASS (`70/70` tests), `git diff --check` PASS. Re-staged `.compio/plugin-gemini`, passed `agy plugin validate .compio/plugin-gemini --strict`, and reinstalled `/Users/khangnhg/.gemini/config/plugins/compio` (`54 skills · 12 agents`).

## 4. In-Progress / Unaccepted / Dirty State
- Only this uncommitted handoff snapshot/archive (`HANDOFF.md`, `handoffs/INDEX.tsv`, `handoffs/2026-12-28-01-verify-before-answering-and-parallel-lanes.md`). No unfinished tasks or unaccepted candidates.

## 5. Locked Decisions & Gotchas
- Keep cross-provider routing paused; keep 12 agents (Option A) and one-way `Master -> routed skills` architecture (zero reverse links to `research-engineering-mode/SKILL.md`).
- Strictly align external MCP/web-search instructions to online roles (`literature-worker`, `novelty-reviewer`, `biology-reviewer` per `scripts/stage_plugin.py:42`); never mix online external lookups with offline local/server probes in one worker.
- Native `code-worker` retains write tools on Claude/Gemini/Codex (`sandbox_mode = "workspace-write"`), so ad-hoc read-only `code-worker` runtime probes are prompt-enforced and strictly limited to non-mutating CPU checks (no installs, scripts, or heavy smokes); bridge uses `access: "read-only"`.
- Model knowledge steers only; `[UNVERIFIED MODEL LEAD]` is strictly restricted to explicit offline brainstorm requests or blocked verification tools.
- `scripts/validate.py` checks all relative Markdown links inside `HANDOFF.md` and `handoffs/*.md` — archived handoffs must use `../` for root-relative links.

## 6. Blockers & Operator Decisions
- None (optional UX follow-up: decide whether to add a 1-command `--install` flag to [scripts/stage_plugin.py](../scripts/stage_plugin.py) for `gemini`/`codex`/`all`).

## 7. Exact Resume Point
1. Optionally commit & push this handoff snapshot (`HANDOFF.md` + `handoffs/`).
2. Live-test `59cd79d` in a fresh standalone Antigravity / Codex / Claude session (e.g., on `foundation-mhc-ii` / `immunology`) using an unplanned multi-part feasibility prompt (IEDB + supplementary datasets + library APIs + server environment) to confirm Master autonomously spawns parallel role-matched workers instead of a single catch-all worker.
3. On `lab-pc`, pull `origin/main` (`59cd79d`), re-stage & reinstall `--target gemini` (`agy plugin install .compio/plugin-gemini`) and `--target codex` (`codex plugin add compio@compio-local` + `cp .compio/plugin-codex/codex-agents/*.toml ~/.codex/agents/`).
4. Optional follow-ups: add `--install` to [scripts/stage_plugin.py](../scripts/stage_plugin.py); minor backlog cleanups (`research-code-review`/`research-scope-review` wording sync, `evals/test_stage_plugin.py` dedup test, `docs/USER_GUIDE.md` duplicate `Layer` header, `#15` when bridge resumes).
- **Verify:** `python3 scripts/validate.py && python3 -m unittest discover -s evals && git diff --check`
