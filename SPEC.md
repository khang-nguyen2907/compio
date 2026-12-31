# Compio Wave 2: Transferable Routing in `SKILL.md` and Leaf-Contract Hardening

- **Status:** APPROVED
- **Mode:** software
- **References:** [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md), [HANDOFF.md](HANDOFF.md), [skills/research-engineering-mode/SKILL.md](skills/research-engineering-mode/SKILL.md), [scripts/validate.py](scripts/validate.py)

## Objective & Outcome
Eliminate terse, ambiguous routing cues in `skills/research-engineering-mode/SKILL.md` and under-specified leaf files across `skills/research-engineering-mode/playbooks/` and `skills/research-engineering-mode/principles/` so Master selects the right tool/principle reliably without bloating context or locking transferable tools into rigid workflow stages:
1. `skills/research-engineering-mode/SKILL.md` provides clear, transferable routing for all 31 `Principles`, 39 `Playbooks`, and routed `skills/research-*` while staying strictly `<= 220` lines and `<= 24,000` UTF-8 body bytes (Antigravity's strict truncation ceiling).
2. All 25 currently skeleton-only playbooks (`9–11` lines) are upgraded to a compact `12–22`-line operational contract (target `12–20`, hard cap `<= 22`: entry trigger/prereqs, worker/reviewer roles, core steps, failure/abort branch, target artifact, and standardized `Exit:` uppercase state enum), linking companion `skills/research-*/SKILL.md` rather than duplicating methodology.
3. All 7 currently aphoristic principles (`4` lines) are sharpened to `6–10` lines with a concrete operational rule/checklist, explicit anti-pattern, and conflict tie-breaker against overlapping principles.
4. `scripts/validate.py` enforces a `<= 24,000` UTF-8 body-byte ceiling on every `skills/*/SKILL.md` plus Wave 2 routing/playbook invariants, backed by negative tests in `evals/test_validate.py` and new behavior cases in `evals/behavior-cases.json`.

## Current Behavior / Baseline
Verified at commit `e843bac` (`main`, post-Wave 1 `ad76e9b`):
- **`skills/research-engineering-mode/SKILL.md`:** `163` lines (`<= 220`), `22,602` UTF-8 body bytes (`1,398` bytes headroom below Antigravity's `24,000`-byte strict body cap enforced by `agy plugin validate --strict`, measured after closing frontmatter `\n---\n`).
  - `## Principles` (`4,906` bytes, `46` lines): repeats `Read` plus a redundant `principle-<slug>` link label on all 31 bullets (`1,297` bytes of reclaimable boilerplate), while several 4–7 word triggers remain vague.
  - `## Playbooks` (`2,198` bytes, `10` lines): 37 of 39 playbooks appear as bare comma-separated links with zero selection criteria; overlapping diagnostic and autopilot clusters have no disambiguation.
  - `## Routed skills` (`2,096` bytes, `8` lines): 42 bare 1–2 word link labels (`[how]`, `[why]`, `[reframe]`, `[arena]`, `[sharpen]`, etc.), including **10** names duplicated with `## Playbooks` (`error-analysis`, `experiment-design`, `experiment-run`/`run-experiment`, `hypothesis-design`, `idea-red-team`/`red-team`, `interpretability`, `literature-review`, `model-improvement`, `reference-paper-study`/`paper-study`, `reproduction`/`reproduce`) without explaining their relationship (the 3 audit skills `research-{claim,data,evaluation}-audit` remain unlinked in `SKILL.md` to preserve byte budget, since their matching playbooks are already linked under `## Playbooks`).
- **Playbook leaves (`39` total):** 6 are operationally clear (`12–25` lines: `baseline-investigation`, `idea-red-team`, `reproduction`, `literature-review`, `reference-paper-study`, `autonomous-run`), 8 have clear cores with minor gaps (`data-audit`, `claim-audit`, `evaluation-audit`, `multi-phase-plan`, `environment-setup`, `experiment-run`, `skill-authoring`, `workflow-evaluation`), and **25 are `9–11`-line skeletons** missing triggers, worker/reviewer roles, failure/abort branches, artifact targets, or exit enums (`research-feature.md` also uses undefined `T1`/`T2`/`T3` shorthand).
- **Principle leaves (`31` total: `25` at 4L, `4` at 8L, `2` at 12L):** `24` remain untouched (`6` expanded 8–12L + `18` already actionable/borderline 4L); **7 are 4-line aphorisms** lacking concrete selection criteria, anti-patterns, or conflict tie-breakers (`usefulness-first`, `build-the-lever`, `sequence-verifiable-units`, `outcome-oriented-execution`, `redesign-from-first-principles`, `model-the-domain`, `minimize-reader-load`).
- **`scripts/validate.py`:** Enforces `<= 220` lines on `skills/*/SKILL.md` but has **no UTF-8 body-byte check** (`<= 24,000` bytes), so regressions can silently slip past `validate.py` until `agy plugin validate --strict` runs.

## In Scope
1. **Transferable, byte-budgeted routing in `skills/research-engineering-mode/SKILL.md`:**
   - Add a 1-sentence **transferability rule** stating that groupings organize by typical use, not rigid workflow stages, and any principle, routed skill, or playbook may be invoked whenever its signal or problem fits.
   - Reclaim `1,297` bytes in `## Principles` by removing redundant `Read` + `principle-<slug>` link-label boilerplate (linking each title directly to `principles/<slug>.md` followed by a concise signal trigger) while preserving all 31 `(principles/<name>.md)` links and clarifying vague triggers.
   - Upgrade `## Playbooks` into compact **goal/symptom cluster phrases** distinguishing overlapping clusters (`defect-diagnosis` vs `runtime-forensics` vs `trace-forensics` vs `compute-performance`; `autonomous-run` vs `autopilot-parallel` vs `autopilot-stack` vs `run-babysit`; etc.) without enforcing rigid linear step order.
   - Upgrade `## Routed skills` with crisp 2–4 word **intent micro-descriptions** preserving all 42 existing links and full transferability, plus 1 concise sentence clarifying the 10 playbook-paired `research-*` skills listed there (playbooks define Master multi-step orchestration; matching `research-*` skills are operator-invocable entry points).
   - Stay strictly `<= 220` lines AND `<= 24,000` UTF-8 body bytes (target `<= 23,500` bytes; exact reclaimed headroom is `2,695` bytes to `24,000` / `2,195` bytes to `23,500`, so cues must stay concise at ~23–29 bytes per entry).
2. **Upgrade all 25 skeleton playbooks to compact `12–22`-line operational contracts (target `12–20`, hard cap `<= 22`):**
   - **Group A (11 reproduce/diagnose/build playbooks):** `paper-parity.md`, `defect-diagnosis.md`, `runtime-forensics.md`, `trace-forensics.md`, `compute-performance.md`, `prototype.md`, `refactoring.md`, `research-feature.md` (link `T1`/`T2`/`T3` to `../references/task-contract.md#required-task-details`), `data-preparation.md`, `model-implementation.md`, `evaluation-implementation.md`.
   - **Group B (5 skill-paired discover/analyze playbooks):** `hypothesis-design.md`, `experiment-design.md`, `interpretability.md`, `error-analysis.md`, `model-improvement.md` — link companion `../../research-*/SKILL.md` instead of duplicating methodology prose, adding only Master orchestration fields (trigger, roles, failure/abort branch, target artifact, exit enum).
   - **Group C (9 operate/deliver playbooks):** `autopilot-parallel.md`, `autopilot-stack.md`, `run-babysit.md`, `session-pickup.md` (preserve all Wave 1 `HANDOFF.md`/`CODEBASE.md`/standalone-vs-bridge markers), `pause-safely.md`, `urgent-plan-amendment.md`, `milestone-shipping.md`, `open-pr.md` (explicit operator-approval gate before remote PR actions), `workspace-cleanup.md` (explicit safety/confirmation gate before deleting unmerged branches or checkpoints).
3. **Sharpen the 7 aphoristic principle leaves (`6–10` lines each):**
   - `usefulness-first.md`, `build-the-lever.md`, `sequence-verifiable-units.md`, `outcome-oriented-execution.md`, `redesign-from-first-principles.md`, `model-the-domain.md`, `minimize-reader-load.md` — each gets a concrete operational rule/checklist, explicit anti-pattern, and conflict tie-breaker against overlapping siblings (e.g., `build-the-lever` / `redesign-from-first-principles` vs `minimal-change`, `outcome-oriented-execution` vs `migrate-then-delete`, `model-the-domain` vs `type-discipline`, `minimize-reader-load` vs `progressive-disclosure`).
4. **Validator, negative unit tests, and behavior eval coverage:**
   - Add a `<= 24,000` UTF-8 body-byte invariant across all `skills/*/SKILL.md` in `scripts/validate.py`.
   - Add validator assertions checking the transferability routing rule in `SKILL.md` and operational exit-state/role markers across upgraded playbooks without brittle exact-paragraph coupling.
   - Add negative tests in `evals/test_validate.py` proving `validate.py` fails when a `SKILL.md` body exceeds `24,000` bytes or strips the transferability rule / playbook exit-state markers.
   - Add 2 schema-valid behavior cases in `evals/behavior-cases.json`: (a) transferable cross-stage invocation of a principle/skill outside a linear phase, and (b) disambiguating overlapping diagnostic/forensic playbooks (`defect-diagnosis` vs `runtime-forensics` vs `trace-forensics` vs `compute-performance`).

## Non-Goals (Out of Scope)
- Adding a separate `references/routing-catalog.md` file (routing stays directly inside `SKILL.md` to avoid extra indirection and stale duplicate indices).
- Merging, deleting, or renaming any of the `31` principles, `39` playbooks, `54` skills, or `12` agents.
- Rewriting the 14 already-calibrated/clear-core playbooks or the 24 untouched principle leaves (`6` expanded 8–12L + `18` already actionable/borderline 4L).
- Loosening the `220`-line cap for child skills or introducing any `\bcheap[a-z]*\b` wording.
- Pushing to remote or installing plugins outside the repository.

## Constraints & Interfaces
- Every `skills/*/SKILL.md` must remain `<= 220` lines AND `<= 24,000` UTF-8 body bytes (`agy plugin validate --strict`).
- Principle count must remain exactly `31` files in `skills/research-engineering-mode/principles/*.md`, each linked via `(principles/<name>.md)` from `SKILL.md`.
- Playbook count remains `39` files in `skills/research-engineering-mode/playbooks/*.md`; each upgraded playbook targets `12–22` lines (concise operational contract, never tutorial prose).
- Preserve all existing `scripts/validate.py` invariants (all 11 required strings in `SKILL.md`, all Wave 1 `HANDOFF.md`-first / `CODEBASE.md` / `master-readonly-fast-path` / worker exploration invariants, zero `\bcheap[a-z]*\b`, one-way link architecture with zero reverse links to `research-engineering-mode/SKILL.md`, and all relative Markdown link/anchor checks).
- Preserve `evals/test_stage_plugin.py` (`7/7`), `evals/test_validate.py` (`11+`), `evals/test_provider_bridge.py`, and `evals/test_review_loop.py`.

## Edge Cases & Failure Modes
- **Antigravity 24,000-byte body truncation:** Adding routing prose to `SKILL.md` without reclaiming the ~1 KB `Read [principle-<slug>]` boilerplate would push body size past `24,000` bytes and fail `agy plugin validate --strict`. Reclaim boilerplate first and verify byte count in `W2-T1` and `scripts/validate.py`.
- **Accidental rigid stage-locking:** Writing `Playbooks` or `Principles` as a sequential step-1-to-step-N narrative can make agents refuse to use transferable tools out of order. Always frame `Principles` by signal, `Routed skills` by intent, and `Playbooks` by goal/symptom, headed by an explicit transferability rule.
- **Methodology duplication in skill-paired playbooks:** Expanding Group B playbooks (`hypothesis-design`, `experiment-design`, `interpretability`, `error-analysis`, `model-improvement`) with method prose duplicates `skills/research-*/SKILL.md` and creates drift. Link the companion skill cleanly and keep only Master orchestration hooks in the playbook.
- **Broken Wave 1 invariants in `session-pickup.md`:** `scripts/validate.py` checks `HANDOFF.md`, `CODEBASE.md`, `handoffs/`, and live-state reconciliation markers in `playbooks/session-pickup.md`. Preserve every Wave 1 marker when adding roles/failure/exit-state fields.
- **Bloat creeping into leaf files:** Over-expanding 25 playbooks or 7 principles would reintroduce context bloat. Enforce concise line envelopes (`12–22` lines per upgraded playbook; `6–10` lines per sharpened principle).

## Boundaries
- **Always:** Run `python3 scripts/validate.py`, `python3 -m unittest discover -s evals`, and `git diff --check`; verify `SKILL.md` UTF-8 body size `<= 24,000` bytes and `<= 220` lines; maintain zero `\bcheap[a-z]*\b` matches across `skills/`, `agents/`, and `assets/project-template/`.
- **Ask First:** Changing the count of `31` principles / `39` playbooks / `54` skills / `12` agents, raising the `220`-line cap on `SKILL.md`, creating any new reference catalog file, or pushing/reinstalling global plugins.
- **Never:** Introduce `\bcheap[a-z]*\b` wording, add reverse links from routed skills to `research-engineering-mode/SKILL.md`, weaken verification gates or safety confirmations (`open-pr`, `workspace-cleanup`), or commit `.compio/` runtime state.

## Observable Acceptance Criteria
- [ ] `skills/research-engineering-mode/SKILL.md` stays `<= 220` lines and `<= 24,000` UTF-8 body bytes (verified by both `scripts/validate.py` and `evals/test_stage_plugin.py` `agy plugin validate --strict`), states the transferability rule explicitly, links all 31 principles with clear signal triggers, provides compact goal/symptom disambiguation for all 39 `Playbooks` (clarifying the 10 paired `research-*` skills in `## Routed skills`), and preserves all 42 `Routed skills` links with crisp intent micro-descriptions.
- [ ] All 25 listed skeleton playbooks (Groups A, B, C) are upgraded to `12–22` lines (target `12–20`, hard cap `<= 22`) with explicit entry trigger/prereqs, worker/reviewer roles, failure/abort branch, target artifact, and standardized `Exit:` uppercase state enum; all 5 Group B playbooks link their companion `../../research-*/SKILL.md` cleanly; `research-feature.md` links `T1`/`T2`/`T3` to `../references/task-contract.md#required-task-details`; `open-pr.md` and `workspace-cleanup.md` enforce explicit operator/safety confirmation gates.
- [ ] All 7 listed aphoristic principles are sharpened to `6–10` lines with a concrete operational rule/checklist, explicit anti-pattern, and conflict tie-breaker.
- [ ] `scripts/validate.py` enforces `<= 24,000` UTF-8 body bytes on every `skills/*/SKILL.md` plus Wave 2 transferability and upgraded-playbook exit-state/role invariants, proven by negative tests in `evals/test_validate.py`.
- [ ] `evals/behavior-cases.json` includes 2 new schema-valid behavior cases covering transferable cross-stage invocation and forensic/diagnostic playbook disambiguation.
- [ ] `python3 scripts/validate.py`, `python3 -m unittest discover -s evals`, and `git diff --check` all pass cleanly with zero `\bcheap[a-z]*\b` regressions.

## Open Questions
- None (operator approved drafting Wave 2 spec + plan for execution in a fresh session; operator approves `SPEC.md` and `tasks/plan.md` at startup of the execution session before running `build`).
