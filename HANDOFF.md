# Handoff

## 1. Live State
- **Timestamp:** 2026-12-31 16:09 +09:00
- **Outgoing Provider:** antigravity
- **Mode:** software
- **Git:** `main` @ `e843bac` (+ Wave 2 spec/plan commit below; ahead of `origin/main` `59cd79d`, not pushed)
- **Dirty / Uncommitted:** None after committing Wave 2 `SPEC.md`, `tasks/plan.md`, `tasks/todo.md`, and this `HANDOFF.md`
- **Running Background / GPU Jobs:** None

## 2. Current Objective & Active Links
Execute **Maintenance Wave 2** (`SPEC.md` + `tasks/plan.md` + `tasks/todo.md`, drafted and independently interrogated `PASS`, awaiting operator approval before `build`): upgrade `skills/research-engineering-mode/SKILL.md` routing while preserving transferability under Antigravity's `24,000`-byte strict body cap, upgrade the 25 skeleton playbooks to compact `12–22`-line operational contracts, sharpen the 7 aphoristic principles to `6–10` lines, and lock a `<= 24,000` body-byte guard in `scripts/validate.py`.
- **Active Wave 2 Spec & Plan (`DRAFT`, Interrogation `PASS`):** [SPEC.md](SPEC.md), [tasks/plan.md](tasks/plan.md), [tasks/todo.md](tasks/todo.md)
- **Repo Guidance:** [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md), [README.md](README.md)
- **Primary Targets:** [SKILL.md](skills/research-engineering-mode/SKILL.md), [scripts/validate.py](scripts/validate.py), [evals/test_validate.py](evals/test_validate.py), [evals/behavior-cases.json](evals/behavior-cases.json)
- **Archive Index:** `handoffs/INDEX.tsv` (only consult if historical context is needed)

## 3. Done & Verified
- **`ad76e9b` (Wave 1 completed & committed locally; 38 files; `T1`–`T5` all `ACCEPTED`):**
  - Removed all `\bcheap[a-z]*\b` wording across active prompts/templates/evals/docs + enforced in [scripts/validate.py](scripts/validate.py) with 11 negative tests in [evals/test_validate.py](evals/test_validate.py).
  - Added optional SHA-stamped [assets/project-template/CODEBASE.md](assets/project-template/CODEBASE.md) (`40` lines) + 3 research codebase configurations (supporting mutable handed-over codebases without freezing as `B001`).
  - Synced `HANDOFF.md`-first startup, purpose-based `master-readonly-fast-path` (orientation + bounded accepted artifacts + targeted `file:line` anti-cheat spot-checks), and high-signal non-corner-cutting worker exploration (`worker.md`, `agents/code-explorer.md`).
  - Verified: `python3 scripts/validate.py` PASS (`54` skills, `12` agents), `python3 -m unittest discover -s evals` PASS (`81/81` tests), `git diff --check` PASS.
- **Wave 2 Spec & Plan ready (drafted & interrogated `PASS` by independent `code-reviewer`):**
  - [SPEC.md](SPEC.md), [tasks/plan.md](tasks/plan.md) (`W2-T1`..`W2-T5` parallel Wave 1 across `33` disjoint files; `W2-T6` Wave 2 validator/tests/evals), and [tasks/todo.md](tasks/todo.md) passed `validate.py` and live `zsh` syntax verification.

## 4. In-Progress / Unaccepted / Dirty State
- Wave 2 [SPEC.md](SPEC.md) and [tasks/plan.md](tasks/plan.md) are `Status: DRAFT` (interrogation `PASS`) awaiting explicit operator approval before starting `build`.
- Local `main` is ahead of `origin/main` (not yet pushed); local Antigravity plugin (`/Users/khangnhg/.gemini/config/plugins/compio`) is still on `59cd79d` until re-staged & reinstalled.

## 5. Locked Decisions & Gotchas
- **Antigravity `24,000`-byte strict body cap:** `SKILL.md` is currently `163/220` lines and `22,602/24,000` UTF-8 body bytes (`1,398` headroom, measured after closing `\n---\n`). Reclaiming `Read` + `principle-<slug>` boilerplate across 31 principles frees `1,297` bytes (`2,695` total headroom to `24,000` / `~23–29` bytes per entry across `39` playbooks + `42` routed skills).
- **Transferable 3-layer routing (no extra `routing-catalog.md`):** Signal-based `Principles`, 2–4 word intent cues on `Routed skills` (preserving all `44` unique links across body / `42` in `## Routed skills`, clarifying the `10` playbook-paired skills; `3` audit skills stay unlinked for byte budget), goal/symptom cues on `Playbooks`, headed by an explicit transferability rule.
- **Upgraded-leaf contracts:** 25 skeleton playbooks standardized at `12–22` lines (target `12–20`, hard cap `<= 22`, new `Exit:` uppercase enum prefix scoped only to the 25 upgraded playbooks; 5 Group B playbooks link companion `../../research-*/SKILL.md`); 7 aphoristic principles sharpened to `6–10` lines.
- **Never reintroduce `\bcheap[a-z]*\b`** in active prompts; preserve verbatim `evals/test_validate.py` fixture substrings in `SKILL.md` and `session-pickup.md`.

## 6. Blockers & Operator Decisions
- Operator approval of Wave 2 [SPEC.md](SPEC.md) + [tasks/plan.md](tasks/plan.md) (`DRAFT` -> `APPROVED`) to start `build`.

## 7. Exact Resume Point
1. Ask operator to approve Wave 2 [SPEC.md](SPEC.md) and [tasks/plan.md](tasks/plan.md) (already interrogated `PASS`), mark both `APPROVED`, and execute **`build`**:
   - Wave 1 (parallel): `W2-T1`, `W2-T2`, `W2-T3`, `W2-T4`, `W2-T5` + independent reviews.
   - Wave 2 (after Wave 1 accepted): `W2-T6` (`<= 24,000` body-byte guard + Wave 2 validator/tests/evals) + `code-reviewer`.
2. After Wave 2 completes, commit, push `main` to `origin/main`, and re-stage/reinstall local plugin (`rm -rf .compio/plugin-gemini && python3 scripts/stage_plugin.py .compio/plugin-gemini --target gemini && agy plugin validate .compio/plugin-gemini --strict && agy plugin install .compio/plugin-gemini`).
- **Verify:** `python3 scripts/validate.py && python3 -m unittest discover -s evals && git diff --check`
