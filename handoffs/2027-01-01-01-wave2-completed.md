# Handoff

## 1. Live State
- **Timestamp:** 2027-01-01 18:18 +09:00
- **Outgoing Provider:** antigravity
- **Mode:** software
- **Git:** `main` @ `5fb47a2` (synced with `origin/main`)
- **Dirty / Uncommitted:** Only this handoff snapshot & archive (`HANDOFF.md`, `handoffs/INDEX.tsv`, `handoffs/2026-12-31-02-wave2-spec-plan-approved.md`)
- **Running Background / GPU Jobs:** None

## 2. Current Objective & Active Links
Maintenance **Wave 2** (`SPEC.md`, `tasks/plan.md`, `tasks/todo.md`) is **COMPLETED**, committed & pushed (`5fb47a2`), and reinstalled in the local Antigravity plugin (`/Users/khangnhg/.gemini/config/plugins/compio`). Next up is updating Codex / other machines to `5fb47a2` or scoping Wave 3 / backlog improvements.
- **Completed Wave 2 Spec & Plan:** [SPEC.md](../SPEC.md), [tasks/plan.md](../tasks/plan.md), [tasks/todo.md](../tasks/todo.md)
- **Repo Guidance & Install Docs:** [AGENTS.md](../AGENTS.md), [CLAUDE.md](../CLAUDE.md), [README.md](../README.md), [docs/INSTALLATION.md](../docs/INSTALLATION.md)
- **Core Files & Validators:** [SKILL.md](../skills/research-engineering-mode/SKILL.md), [scripts/validate.py](../scripts/validate.py), [scripts/stage_plugin.py](../scripts/stage_plugin.py), [evals/test_validate.py](../evals/test_validate.py), [evals/behavior-cases.json](../evals/behavior-cases.json)
- **Archive Index:** `handoffs/INDEX.tsv` (only consult if historical context is needed)

## 3. Done & Verified
- **`5fb47a2` (Wave 2 completed, committed & pushed to `origin/main`; 38 files; `W2-T1`–`W2-T6` all `ACCEPTED`):**
  - `W2-T1`: Upgraded [SKILL.md](../skills/research-engineering-mode/SKILL.md) routing (`167/220` lines, `23,275/24,000` UTF-8 body bytes, `725B` headroom) with explicit transferability rule, compacted 31 principle triggers, disambiguated 39 playbooks, and crisp intent cues across all 42 routed skills (`44` unique body links) + 10 paired `research-*` skills (`code-reviewer` + `scope-reviewer` PASS).
  - `W2-T2`–`W2-T4`: Upgraded all 25 skeleton playbooks to `15–17`-line operational contracts (`Trigger`, `Roles`, steps, `Failure/Abort`, `Artifacts`, standardized `Exit:` uppercase enum) — including Group A diagnostic disambiguation & `#required-task-details` anchor (`R1` fix on `evaluation-implementation.md` + `runtime-forensics.md`), Group B thin companion `../../research-*/SKILL.md` hooks, and Group C autopilot/safety/confirmation gates + Wave 1 `session-pickup.md` invariants.
  - `W2-T5`: Sharpened 7 aphoristic principles to `7` lines each (operational check, anti-pattern, sibling conflict tie-breaker; `31` total).
  - `W2-T6`: Added `<= 24,000` raw UTF-8 body-byte guard (`_extract_raw_skill_body_bytes` matching `agy --strict` byte-for-byte on LF/CRLF/UTF-8 after `R1` empirical fix) + Wave 2 routing/playbook invariants in [scripts/validate.py](../scripts/validate.py), expanded [evals/test_validate.py](../evals/test_validate.py) to `14` isolated tests, and added 2 behavior cases (`44` total) in [evals/behavior-cases.json](../evals/behavior-cases.json).
  - **Verification (`T4`):** `python3 scripts/validate.py` PASS (`54` skills, `12` agents), `python3 -m unittest discover -s evals` PASS (`84/84` tests including `agy plugin validate --strict`), `git diff --check` PASS.
  - **Local Antigravity Plugin:** Re-staged `.compio/plugin-gemini`, validated `--strict` PASS, and installed to `/Users/khangnhg/.gemini/config/plugins/compio` (`54` skills, `12` agents).

## 4. In-Progress / Unaccepted / Dirty State
- Only uncommitted handoff snapshot & archive (`HANDOFF.md`, `handoffs/INDEX.tsv`, `handoffs/2026-12-31-02-wave2-spec-plan-approved.md`). Zero unfinished tasks or unaccepted candidates.

## 5. Locked Decisions & Gotchas
- **Raw UTF-8 `24,000`-byte body cap:** `agy plugin validate --strict` counts raw body bytes including `\r` on CRLF files; `scripts/validate.py` now enforces raw-byte parity (`SKILL.md` sits at `23,275B`, `725B` headroom).
- **Zero `\bcheap[a-z]*\b` wording** across active prompts/templates/docs (`scripts/validate.py` blocks regressions); 25 upgraded playbooks are locked to `12–22L` with `Roles:` + `Exit:` uppercase enum (14 untouched playbooks remain exempt).
- **Deferred out-of-scope leads:** `agents/data-worker.md:9` and `playbooks/data-audit.md:8` still mention writing `DATA.md` while `data-worker.md` frontmatter disallows `Write, Edit, NotebookEdit`; optional `--install` flag for `scripts/stage_plugin.py`; minor wording syncs (`research-code-review`/`research-scope-review`, `docs/INSTALLATION.md:206`, `SKILL.md:51,160`).

## 6. Blockers & Operator Decisions
- None. Decide whether to commit this handoff snapshot and whether to open a Wave 3 / backlog spec.

## 7. Exact Resume Point
1. Optionally commit this handoff update (`HANDOFF.md`, `handoffs/INDEX.tsv`, `handoffs/2026-12-31-02-wave2-spec-plan-approved.md`) and push to `origin/main`.
2. On other machines / Codex, `git pull` (`5fb47a2`), re-stage with `scripts/stage_plugin.py --target codex|gemini`, and update the installed plugin + `~/.codex/agents/*.toml`.
3. If starting Wave 3 / backlog cleanup (e.g., `data-worker`/`data-audit` wording alignment, `stage_plugin.py --install`, docs sync), start via `spec` -> `plan` -> `build`.
- **Verify:** `python3 scripts/validate.py && python3 -m unittest discover -s evals && git diff --check`
