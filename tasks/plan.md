# Plan: Compio Session-Startup, Codebase-Onboarding, and Cost-Discipline Hardening

- **Spec:** [SPEC.md](../SPEC.md) (`APPROVED`)
- **Mode:** software
- **Status:** COMPLETED
- **Baseline Commit:** `59cd79d` (`main`)

## Ticket Board

| ID | Type | Status | Owner | Depends | Checkpoint | Verify Tier | Reviewers | Evidence |
|---|---|---|---|---|---|---|---|---|
| `T1` | software | `ACCEPTED` | `code-worker` (`simple_implementation`) | None | — | `T1` | `scope-reviewer` (`routine_review`) | `T1` verify PASS; `scope-reviewer` PASS |
| `T2` | software | `ACCEPTED` | `code-worker` (`complex_implementation`) | None | — | `T1` | `code-reviewer` (`complex_review`), `scope-reviewer` (`routine_review`) | `T2` verify + `test_stage_plugin` 7/7 PASS (`163L`/`22602B`); `scope` + `code` PASS (R1) |
| `T3` | software | `ACCEPTED` | `code-worker` (`complex_implementation`) | None | — | `T1` | `code-reviewer` (`complex_review`), `scope-reviewer` (`routine_review`) | `T3` verify PASS (`CODEBASE.md` 40L); `scope` + `code` PASS (R1) |
| `T4` | software | `ACCEPTED` | `code-worker` (`complex_implementation`) | `T1, T2, T3` | — | `T4` | `code-reviewer` (`complex_review`) | `T4` verify PASS (`81/81` tests, `validate.py` PASS, `0` `cheap*`); `code-reviewer` PASS (R1) |
| `T5` | software | `ACCEPTED` | `code-worker` (`simple_implementation`) | `T1, T2, T3` | — | `T1` | `scope-reviewer` (`routine_review`) | `T5` verify PASS (`4` docs clean, `validate.py` PASS); `scope-reviewer` PASS |

## Architecture & Interface Decisions

- **Vocabulary priority inversion:** Replace all active `"cheap"` / `"cheapest"` instructions with direct-decisive / high-signal / waste-elimination phrasing (`most direct decisive check`, `targeted check without redundant reruns`, `high-signal progressive navigation`, `decisive distinguishing evidence`), always paired with an explicit prohibition against cutting verification depth, edge cases, or valuable ideas.
- **Shared optional `CODEBASE.md` (`<= 120` lines target):** Mode-agnostic repo navigation index stamped with `Indexed @ <short-sha>` and refreshed incrementally via `git diff --name-only <sha>..HEAD`. Distinct from `research/ARCH.md` (which remains dedicated to ML/scientific model architecture and representation states). Strictly optional/on-demand and authored/refreshed by delegated `code-worker` (keeping `scripts/claude_master_guard.py` `COORDINATION_FILES` unchanged and preserving progressive instantiation).
- **Mutable handed-over research codebases:** `research-setup`, `assets/project-template/RESEARCH.md`, and `artifact-system.md` explicitly allow three configurations: (1) immutable paper baseline (`sources/baseline/`, `B001`) + new code, (2) immutable baseline + mutable working code, or (3) mutable handed-over codebase without a frozen paper baseline.
- **`HANDOFF.md`-first startup:** `SKILL.md` (`Enter a project`), `assets/project-template/{AGENTS,CLAUDE}.md`, `research-recall/SKILL.md`, and `playbooks/session-pickup.md` check `HANDOFF.md` first (reconciled against live git/disk state; never reading `handoffs/` archives by default; checking `CODEBASE.md` freshness when present; opening only needed slices of linked specs/plans/recent decisions). Template adapters reference `` `HANDOFF.md` `` and `` `CODEBASE.md` `` in backticks (never relative Markdown links that would fail `validate.py`).
- **Purpose-based `master-readonly-fast-path` & non-corner-cutting worker exploration:** Master reads coordination/index files for orientation and performs targeted `file:line` anti-cheat spot-checks on diffs/artifacts/gates; Master delegates bulk multi-file repo sweeps, deep cross-module tracing, and long logs to workers. Workers use coarse-to-fine navigation, parallel read/search batching, stop-on-sufficiency (recording out-of-scope leads in 1 line), and soft early escalation when scope proves materially broader — never dropping invariants or verification depth.
- **One-way link & validator invariants preserved:** `<= 220` lines on every `SKILL.md`, `31` principles, `12` agents (`code-explorer` remains offline/no-shell/read-only), zero reverse links from routed skills to `skills/research-engineering-mode/SKILL.md`, and all existing `validate.py` prose/route/column invariants intact.

## Dependency Graph & Parallel Waves

```text
Wave 1 (parallel, disjoint write scopes):  T1  ||  T2  ||  T3
                                             \      |      /
                                           (Wave 1 Review Gate)
                                             /             \
Wave 2 (parallel, disjoint write scopes):  T4      ||      T5
                                             \             /
                                    (Wave 2 Review & Full T4 Suite Gate)
```

- **Wave 1 (`T1`, `T2`, `T3`):** 3 parallel slots with strictly disjoint file scopes across secondary prompts (`T1`), core Master/worker/explorer contracts (`T2`), and templates + setup/handoff/spec/plan/recall skills (`T3`).
- **Wave 2 (`T4`, `T5`):** 2 parallel slots after Wave 1 is accepted: validator invariants + behavior evals + Gemini staging check (`T4`) and user-facing docs sync (`T5`).

## Risks, Blast Radius & Rollback

- **Broken template links (`scripts/validate.py`):** Linking `HANDOFF.md` or `CODEBASE.md` as relative Markdown links inside `assets/project-template/` breaks `validate_links()`. Mitigated by backticked paths + running `python3 scripts/validate.py` in every ticket's Verify Command.
- **Accidental deletion of locked `validate.py` strings or `SKILL.md` exceeding `220` lines:** Mitigated by explicit `Budget & Do Not` lists in `T2` and `T3`, checked via `python3 scripts/validate.py` and line-count checks.
- **Over-optimizing wording recreating the `"cheapest"` trap:** Mitigated by `code-reviewer` attack focus on `T2` and `T4` checking that every efficiency instruction explicitly forbids weakening depth, callers, edge cases, or gates.
- **Rollback:** All changes are isolated in git-tracked markdown/JSON/Python files on `main` (working tree); any failed ticket can be reverted cleanly with `git checkout -- <ticket Write Scope>` without touching `.compio/` or historical `handoffs/`.

## Ticket Breakdown

### T1: Replace `cheap`/`cheapest` wording across secondary skills, playbooks, principles, and templates
- **Spec Ref:** `SPEC.md` — In Scope #1; Acceptance Criteria #1
- **Owner / Profile:** `code-worker` / `simple_implementation`
- **Depends / Wave:** None | Wave 1
- **Write Scope:**
  - `skills/research-engineering-mode/principles/stage-verification.md`
  - `skills/research-engineering-mode/principles/exhaust-the-design-space.md`
  - `skills/research-engineering-mode/playbooks/defect-diagnosis.md`
  - `skills/research-engineering-mode/playbooks/refactoring.md`
  - `skills/research-engineering-mode/playbooks/idea-red-team.md`
  - `skills/research-tdd/SKILL.md`
  - `skills/research-blast-radius/SKILL.md`
  - `skills/research-red-team/SKILL.md`
  - `skills/research-reproducibility-review/SKILL.md`
  - `skills/create-research-verification/SKILL.md`
  - `agents/code-worker.md`
  - `assets/project-template/research/red-team/RED_TEAM_TEMPLATE.md`
- **Inputs:** Current files at `main` (`59cd79d`), `SPEC.md`, `scripts/validate.py`
- **Steps:**
  - Replace every `\bcheap[a-z]*\b` occurrence in the 12 scoped files with direct-decisive / high-signal / targeted verification wording that preserves rigor and prevents premature dismissal of valuable ideas or shallow checks.
  - Ensure `exhaust-the-design-space.md`, `idea-red-team.md`, `research-red-team/SKILL.md`, and `RED_TEAM_TEMPLATE.md` emphasize decisive distinguishing evidence without penalizing stronger ideas for needing deeper verification.
  - Ensure `stage-verification.md`, `agents/code-worker.md`, `research-tdd/SKILL.md`, `research-blast-radius/SKILL.md`, `research-reproducibility-review/SKILL.md`, `create-research-verification/SKILL.md`, `defect-diagnosis.md`, and `refactoring.md` emphasize direct decisive checks and avoiding redundant full-suite reruns during inner loops without downgrading behavioral coverage.
  - Preserve `agents/code-worker.md` relative `](../skills/` link, `"No recursive delegation"`, and frontmatter intact; preserve all `SKILL.md <= 220` lines and zero reverse links to `research-engineering-mode/SKILL.md`.
- **Deliverables:** Updated 12 files in Write Scope with zero `\bcheap[a-z]*\b` matches and passing validator/link checks.
- **Budget & Do Not:** `CPU`, `< 5 min`; Do not edit `worker.md`, `evals/`, `docs/`, `handoffs/*.md`, or any file outside Write Scope; do not weaken any verification gate or scientific claim boundary; do not add reverse links to `skills/research-engineering-mode/SKILL.md`.
- **Verify Command & Tier:** `python3 -c "import pathlib, re, sys; files = ['skills/research-engineering-mode/principles/stage-verification.md', 'skills/research-engineering-mode/principles/exhaust-the-design-space.md', 'skills/research-engineering-mode/playbooks/defect-diagnosis.md', 'skills/research-engineering-mode/playbooks/refactoring.md', 'skills/research-engineering-mode/playbooks/idea-red-team.md', 'skills/research-tdd/SKILL.md', 'skills/research-blast-radius/SKILL.md', 'skills/research-red-team/SKILL.md', 'skills/research-reproducibility-review/SKILL.md', 'skills/create-research-verification/SKILL.md', 'agents/code-worker.md', 'assets/project-template/research/red-team/RED_TEAM_TEMPLATE.md']; missing = [f for f in files if not pathlib.Path(f).is_file()]; hits = [f for f in files if not missing and re.search(r'\bcheap[a-z]*\b', pathlib.Path(f).read_text(), re.I)]; sys.exit(f'missing={missing} hits={hits}') if (missing or hits) else print('OK: 12 files clean')" && python3 scripts/validate.py && git diff --check` (`T1`)
- **Execution Gate:** `VALID:` Zero `cheap`/`cheapest` matches across all 12 scoped files, `python3 scripts/validate.py` passes, and `git diff --check` passes | `INVALID:` Any residual `cheap*` match, broken link/anchor, validator failure, or out-of-scope edit | `INCONCLUSIVE:` Environment/tool failure preventing verification
- **Independent Review:** `scope-reviewer` (`routine_review`)
- **Review Attack Focus:** Check whether any replacement softened a verification requirement (e.g., dropping deterministic tests, allowing superficial checks, or breaking `RED_TEAM_TEMPLATE.md` table columns / `code-worker.md` constraints) or drifted outside the 12-file Write Scope.

### T2: Harden Master startup, read boundaries, worker exploration discipline, and task contract
- **Spec Ref:** `SPEC.md` — In Scope #1 (`worker.md`), #2 (`SKILL.md` `CODEBASE.md`), #3 (`SKILL.md`, `session-pickup.md`), #4 (`SKILL.md`, `guard-the-budget.md`, `worker.md`, `code-explorer.md`, `task-contract.md`); Acceptance Criteria #1, #3, #4, #5
- **Owner / Profile:** `code-worker` / `complex_implementation`
- **Depends / Wave:** None | Wave 1
- **Write Scope:**
  - `skills/research-engineering-mode/SKILL.md`
  - `skills/research-engineering-mode/worker.md`
  - `skills/research-engineering-mode/principles/guard-the-budget.md`
  - `skills/research-engineering-mode/references/task-contract.md`
  - `skills/research-engineering-mode/playbooks/session-pickup.md`
  - `agents/code-explorer.md`
- **Inputs:** Current files at `main` (`59cd79d`), `SPEC.md`, `scripts/validate.py`, `evals/test_stage_plugin.py`
- **Steps:**
  - In `skills/research-engineering-mode/SKILL.md`:
    - Update `## Enter a project` to check `HANDOFF.md` first (reconciled against live git/disk state; never reading `handoffs/` archives by default), check `CODEBASE.md` (with SHA freshness reconciliation) when present, and open only the `RESEARCH.md` / `SPEC.md` / `PLAN.md` slices needed by the selected workflow.
    - Explicitly define `master-readonly-fast-path` in `## Delegate` by reading purpose: Master directly reads coordination/index files (`HANDOFF.md`, `RESEARCH.md`, `CODEBASE.md`, `SPEC`/`PLAN`, small manifests) for orientation and performs targeted `file:line` spot-checks on diffs, candidate artifacts, and verification gates to catch shortcuts/hallucinations; Master delegates multi-file repo discovery, deep cross-module tracing, and long log/data sweeps to workers, and delegates creating/refreshing optional `CODEBASE.md` to `code-worker`.
    - Keep `SKILL.md <= 220` lines and preserve all 11 exact `validate.py` invariant strings verbatim.
  - In `skills/research-engineering-mode/principles/guard-the-budget.md`:
    - Separate mechanical waste elimination (avoid blind/redundant reads, duplicate sweeps, pasted payloads) from substantive depth (never skip invariants, callers, edge cases, or deeper verification to save tokens), and clarify Master orientation + targeted `file:line` spot-checks vs. delegated bulk sweeps. Preserve `"Never use it to lower the evidence bar"` verbatim.
  - In `skills/research-engineering-mode/worker.md`:
    - Replace `"Run the cheapest check that tests the gate."` (`:9`) with direct decisive gate verification avoiding redundant full-suite reruns during inner loops without weakening behavioral coverage.
    - Add concise high-signal execution discipline: coarse-to-fine navigation (use `CODEBASE.md`/structure/symbol search before targeted line-range reads), parallel batching of independent read/search calls, stop-on-sufficiency once evidence answers the assigned question (noting out-of-scope findings as 1-line leads), never cutting depth/invariants/edge cases for token savings, and soft early escalation to Master if scope proves materially broader than assigned.
    - Preserve `"No delegation authority: never spawn"` and heading `## Find guidance during the task` verbatim.
  - In `agents/code-explorer.md`:
    - Add high-signal progressive exploration (orientation/index/symbol search -> batched targeted `file:line` reads -> stop once entry points, interfaces, callers, and invariants are proven; surface out-of-scope leads concisely; escalate early if assigned scope is materially broader than expected; never skip files needed to verify an invariant or failure mode).
    - Keep `disallowedTools: Write, Edit, NotebookEdit, Bash, Agent, Task, TeamCreate, SendMessage`, relative `](../skills/` link, and `"No recursive delegation"` intact.
  - In `skills/research-engineering-mode/references/task-contract.md`:
    - In `### Ad-hoc read-only discovery dispatch`, note checking `CODEBASE.md` (with SHA reconciliation) when present, require `Inclusion & Stop Rule` to define evidence-sufficiency rather than blind file caps, and note soft early escalation on unexpectedly broad scope. Preserve `"operator-approved \`NONE\` with a recorded rationale"` and `### Ad-hoc read-only discovery dispatch`.
  - In `skills/research-engineering-mode/playbooks/session-pickup.md`:
    - Update step 1–3 so `HANDOFF.md` is primary, `CODEBASE.md` freshness is checked against live `HEAD` when present, `RESEARCH.md` / `SPEC.md` / `PLAN.md` / recent `DECISIONS.tsv` rows are read selectively as needed for the active resume point (not unconditionally dumped in full), and live-state checks distinguish standalone git/process checks from `compio status --summary` when `.compio/` bridge is active.
- **Deliverables:** Updated 6 files in Write Scope passing all validator, line-limit, and unit-test invariants.
- **Budget & Do Not:** `CPU`, `< 10 min`; Do not exceed `220` lines on `SKILL.md`; do not modify `agents/code-explorer.md` `disallowedTools`; do not alter any of the 11 `validate.py` required strings in `SKILL.md` or required headings/strings in `worker.md`/`guard-the-budget.md`/`task-contract.md`; do not introduce any `cheap`/`cheapest` wording.
- **Verify Command & Tier:** `python3 -c "import pathlib, re, sys; files = ['skills/research-engineering-mode/SKILL.md', 'skills/research-engineering-mode/worker.md', 'skills/research-engineering-mode/principles/guard-the-budget.md', 'skills/research-engineering-mode/references/task-contract.md', 'skills/research-engineering-mode/playbooks/session-pickup.md', 'agents/code-explorer.md']; missing = [f for f in files if not pathlib.Path(f).is_file()]; hits = [f for f in files if not missing and re.search(r'\bcheap[a-z]*\b', pathlib.Path(f).read_text(), re.I)]; skill = pathlib.Path(files[0]).read_text(); assert not missing and not hits, f'missing={missing} hits={hits}'; assert len(skill.splitlines()) <= 220, 'SKILL.md > 220 lines'; assert 'HANDOFF.md' in skill and 'CODEBASE.md' in skill, 'SKILL.md missing startup/CODEBASE markers'; assert 'HANDOFF.md' in pathlib.Path(files[4]).read_text() and 'CODEBASE.md' in pathlib.Path(files[4]).read_text(), 'session-pickup.md missing markers'; print('OK: T2 verified')" && python3 scripts/validate.py && python3 -m unittest evals/test_stage_plugin.py && git diff --check` (`T1`)
- **Execution Gate:** `VALID:` Zero `cheap*` matches in Write Scope, `SKILL.md <= 220` lines, `validate.py` + `evals/test_stage_plugin.py` + `git diff --check` all pass | `INVALID:` Broken invariant, exceeded line cap, modified `disallowedTools`, or contradiction across the 6 files | `INCONCLUSIVE:` Environment/tool failure
- **Independent Review:** `code-reviewer` (`complex_review`), `scope-reviewer` (`routine_review`)
- **Review Attack Focus:** Probe for (1) any phrasing that recreates the `"cheapest"` corner-cutting failure mode under a synonym, (2) contradictions between `SKILL.md` `master-readonly-fast-path`, `guard-the-budget.md`, `worker.md`, `code-explorer.md`, and `session-pickup.md`, (3) accidental loss of anti-cheat spot-check mandate for Master, and (4) `SKILL.md` line count headroom and exact `validate.py` string preservation.

### T3: Add optional `CODEBASE.md` template, mutable handed-over codebase support, and template/skill startup sync
- **Spec Ref:** `SPEC.md` — In Scope #2, #3; Acceptance Criteria #3, #4
- **Owner / Profile:** `code-worker` / `complex_implementation`
- **Depends / Wave:** None | Wave 1
- **Write Scope:**
  - `assets/project-template/CODEBASE.md`
  - `assets/project-template/AGENTS.md`
  - `assets/project-template/CLAUDE.md`
  - `assets/project-template/RESEARCH.md`
  - `skills/research-engineering-mode/references/artifact-system.md`
  - `skills/research-setup/SKILL.md`
  - `skills/research-recall/SKILL.md`
  - `skills/handoff/SKILL.md`
  - `skills/spec/SKILL.md`
  - `skills/plan/SKILL.md`
- **Inputs:** Current files at `main` (`59cd79d`), `SPEC.md`, `scripts/validate.py`, `assets/project-template/research/ARCH.md`
- **Steps:**
  - Create `assets/project-template/CODEBASE.md` (`<= 60` lines template targeting `<= 120` lines when populated) with: `Indexed @ <short-sha>` header + refresh command (`git diff --name-only <short-sha>..HEAD`), Scope & Mode (software | research), Directory Topology, Entrypoints & Run/Test Commands, Core Modules & Boundaries, Data/Config/Artifact Paths, and Known Gotchas; explicitly note it is optional/on-demand, authored/refreshed by `code-worker`, and distinct from `research/ARCH.md`.
  - Update `assets/project-template/AGENTS.md` and `assets/project-template/CLAUDE.md` to check `` `HANDOFF.md` `` first when picking up prior work, `` `CODEBASE.md` `` (if present) for repo orientation, and `` `RESEARCH.md` `` before project work — using backticks (NOT Markdown links) so `validate.py` passes cleanly.
  - Update `skills/research-setup/SKILL.md`, `assets/project-template/RESEARCH.md`, and `skills/research-engineering-mode/references/artifact-system.md`:
    - Distinguish immutable baseline/reference `sources/` (registered in `SOURCES.tsv`, e.g., `B001`) from mutable handed-over or active project codebases so colleagues' editable ML repos can use `RESEARCH.md` + optional `CODEBASE.md` without being wrongly frozen as `B001`.
    - Document optional `CODEBASE.md` (created on demand by `code-worker` for existing/handed-over or multi-module repos; never auto-scaffolded in empty greenfield setup; distinct from `research/ARCH.md`).
    - Preserve required strings in `research-setup/SKILL.md` (`"Copy only the missing core"`, `"only when the first real entity exists"`) and all 7 required routes in `assets/project-template/RESEARCH.md`.
  - Update `skills/research-recall/SKILL.md` to start from `HANDOFF.md` if present (reconciled against live git/disk state; `handoffs/INDEX.tsv` only if historical context needed), check `CODEBASE.md` freshness when present, and read only relevant slices of `RESEARCH.md`/active plan/recent decisions.
  - Update `skills/handoff/SKILL.md` to optionally link `CODEBASE.md` in `## 2. Current Objective & Active Links` when present, and align Mode 2 live-state check wording so bridge sessions use `compio status --summary` while standalone sessions run `git status --short` / `git log -n 3 --oneline`.
  - Update `skills/spec/SKILL.md` (`1. Grounded Discovery`) and `skills/plan/SKILL.md` (`## Preflight Discovery`) to read `CODEBASE.md` when present (checking `Indexed @ <sha>` against live `HEAD` and delegating incremental refresh or initial creation on unfamiliar repos to `code-worker` rather than scanning blindly in Master context).
  - Preserve strict one-way link architecture (zero reverse links to `skills/research-engineering-mode/SKILL.md`) and `<= 220` lines per `SKILL.md`.
- **Deliverables:** New `assets/project-template/CODEBASE.md` (`<= 60` lines template with 7 sections: `Indexed @ <short-sha>` + `git diff --name-only <short-sha>..HEAD` refresh header, Scope & Mode, Directory Topology, Entrypoints & Run/Test Commands, Core Modules & Boundaries, Data/Config/Artifact Paths, Known Gotchas) + updated 9 files in Write Scope explicitly supporting all 3 research codebase configurations (immutable baseline `sources/` + new code, immutable baseline + mutable working code, mutable handed-over codebase without frozen baseline) and passing all validator/link invariants.
- **Budget & Do Not:** `CPU`, `< 10 min`; Do not add relative Markdown links to `HANDOFF.md` or `CODEBASE.md` inside `assets/project-template/AGENTS.md` or `CLAUDE.md`; do not alter the 7 required routes or `B001` baseline registry convention in `assets/project-template/RESEARCH.md`; do not add reverse links to `skills/research-engineering-mode/SKILL.md`; do not make `CODEBASE.md` mandatory in greenfield `research-setup`; do not weaken baseline immutability for registered reference/baseline sources.
- **Verify Command & Tier:** `python3 -c "import pathlib, re, sys; files = ['assets/project-template/CODEBASE.md', 'assets/project-template/AGENTS.md', 'assets/project-template/CLAUDE.md', 'assets/project-template/RESEARCH.md', 'skills/research-engineering-mode/references/artifact-system.md', 'skills/research-setup/SKILL.md', 'skills/research-recall/SKILL.md', 'skills/handoff/SKILL.md', 'skills/spec/SKILL.md', 'skills/plan/SKILL.md']; missing = [f for f in files if not pathlib.Path(f).is_file()]; hits = [f for f in files if not missing and re.search(r'\bcheap[a-z]*\b', pathlib.Path(f).read_text(), re.I)]; cb = pathlib.Path(files[0]).read_text(); assert not missing and not hits, f'missing={missing} hits={hits}'; assert len(cb.splitlines()) <= 60 and 'Indexed @' in cb and 'git diff --name-only' in cb, 'CODEBASE.md template check failed'; assert all('HANDOFF.md' in pathlib.Path(f).read_text() for f in [files[1], files[2], files[6]]), 'HANDOFF.md-first missing in template/recall'; print('OK: T3 verified')" && python3 scripts/validate.py && git diff --check` (`T1`)
- **Execution Gate:** `VALID:` `CODEBASE.md` template exists (`<= 60` lines) with SHA/diff markers, `HANDOFF.md`-first present in templates & `research-recall`, zero `cheap*` matches, zero broken links, all `validate.py` checks pass, and `git diff --check` passes | `INVALID:` Broken relative link in templates, reverse link to `research-engineering-mode/SKILL.md`, weakened `sources/` immutability, or validator failure | `INCONCLUSIVE:` Environment/tool failure
- **Independent Review:** `code-reviewer` (`complex_review`), `scope-reviewer` (`routine_review`)
- **Review Attack Focus:** Verify (1) `research-setup` still passes progressive instantiation (does not auto-create `CODEBASE.md` on empty repos), (2) mutable handed-over research repos are cleanly separated from immutable `sources/baseline/` (`B001`) without opening a loophole to mutate registered baselines, (3) `CODEBASE.md` vs. `research/ARCH.md` boundary is crisp with zero duplication, and (4) the embedded `HANDOFF.md` template inside `handoff/SKILL.md` stays compact (`<= 80` lines target intact; `handoff/SKILL.md` itself stays `<= 220` lines).

### T4: Add validator invariants, negative validator tests, and expand behavior evals
- **Spec Ref:** `SPEC.md` — In Scope #1, #5; Acceptance Criteria #1, #2, #6, #7
- **Owner / Profile:** `code-worker` / `complex_implementation`
- **Depends / Wave:** `T1, T2, T3` | Wave 2
- **Write Scope:**
  - `scripts/validate.py`
  - `evals/behavior-cases.json`
  - `evals/test_validate.py`
- **Inputs:** Accepted Wave 1 workspace files (`T1`, `T2`, `T3`), `SPEC.md`, `scripts/validate.py`, `evals/behavior-cases.json`, `evals/test_stage_plugin.py`
- **Steps:**
  - Update `scripts/validate.py` to enforce:
    - Zero case-insensitive `\bcheap[a-z]*\b` matches across `skills/`, `agents/`, and `assets/project-template/`.
    - `HANDOFF.md`-first startup markers in `skills/research-engineering-mode/SKILL.md`, `assets/project-template/AGENTS.md`, `assets/project-template/CLAUDE.md`, `skills/research-recall/SKILL.md`, and `skills/research-engineering-mode/playbooks/session-pickup.md`.
    - Existence and SHA/diff refresh markers (`Indexed @`, `git diff --name-only`) in `assets/project-template/CODEBASE.md`.
    - Purpose-based `master-readonly-fast-path` / anti-cheat spot-check markers in `SKILL.md` and `principles/guard-the-budget.md`, plus high-signal non-corner-cutting exploration markers in `worker.md`, `agents/code-explorer.md`, and `references/task-contract.md` (matching actual accepted Wave 1 phrasing without brittle over-coupling).
  - Add `evals/test_validate.py` with deterministic negative unit tests (using isolated temp copies / patched root) proving `scripts/validate.py` actually fails when: (1) `cheaper` or `cheapest` is injected into `skills/`, `agents/`, or `assets/project-template/`, (2) `CODEBASE.md` template loses `Indexed @` or `git diff --name-only`, or (3) `HANDOFF.md`-first or anti-cheat/high-signal markers are stripped.
  - Update `evals/behavior-cases.json`:
    - Replace the 2 legacy `cheapest` strings (`:85`, `:199`) with direct-decisive verification assertions.
    - Add 3 new schema-valid behavior cases (matching required schema `id`, `kind`, `flow`, `assertions >= 2`):
      1. Brownfield / handed-over codebase onboarding using optional SHA-stamped `CODEBASE.md` + incremental `git diff` refresh on Day 2 (both software and mutable handed-over research repo).
      2. Master `master-readonly-fast-path` orientation + targeted `file:line` anti-cheat spot-check while delegating bulk repo sweeps.
      3. Worker high-signal progressive exploration + direct decisive verification without dropping depth, invariants, or valuable ideas for token savings.
  - Run full `T4` verification suite (`python3 scripts/validate.py`, `python3 -m unittest discover -s evals` — which exercises `evals/test_validate.py` and `evals/test_stage_plugin.py` including temporary Gemini staging and `agy plugin validate --strict` without dirtying `.compio/` — and `git diff --check`).
- **Deliverables:** Updated `scripts/validate.py`, `evals/behavior-cases.json`, and new `evals/test_validate.py`, plus full `T4` verification output evidence.
- **Budget & Do Not:** `CPU`, `< 10 min`; Do not leave new or modified staging dirs inside `.compio/` or commit `.compio/` files; do not relax existing validator assertions or delete existing eval cases; do not weaken regex checks (`\bcheap[a-z]*\b`).
- **Verify Command & Tier:** `python3 -c "import pathlib, re, sys; roots = [pathlib.Path('skills'), pathlib.Path('agents'), pathlib.Path('assets/project-template')]; files = [p for r in roots for p in r.rglob('*') if p.is_file()] + [pathlib.Path('evals/behavior-cases.json')]; hits = [str(p) for p in files if re.search(r'\bcheap[a-z]*\b', p.read_text(errors='ignore'), re.I)]; sys.exit(f'hits={hits}') if hits else print('OK: zero cheap* across active prompts + evals')" && python3 scripts/validate.py && python3 -m unittest discover -s evals && git diff --check` (`T4`)
- **Execution Gate:** `VALID:` Zero `\bcheap[a-z]*\b` matches across active prompts & `evals/behavior-cases.json`, `scripts/validate.py` PASS, full `unittest discover -s evals` (including new negative tests in `evals/test_validate.py` and `test_stage_plugin.py` staging + `agy plugin validate --strict`) PASS, and `git diff --check` PASS | `INVALID:` Any validator, unittest, negative-test, or regex check failure | `INCONCLUSIVE:` Environment/tool failure
- **Independent Review:** `code-reviewer` (`complex_review`)
- **Review Attack Focus:** Verify `evals/test_validate.py` negative tests genuinely fail against unpatched mutations (not mocked out vacuously), confirm all spec-required files (`session-pickup.md`, `guard-the-budget.md`, `task-contract.md`, `worker.md`, `code-explorer.md`) are enforced, verify new `evals/behavior-cases.json` entries test realistic failure modes, and confirm `.compio/` remains untouched in `git status`.

### T5: Sync user-facing documentation with updated terminology, `CODEBASE.md`, and handed-over repo onboarding
- **Spec Ref:** `SPEC.md` — In Scope #1, #2; Acceptance Criteria #2, #3
- **Owner / Profile:** `code-worker` / `simple_implementation`
- **Depends / Wave:** `T1, T2, T3` | Wave 2
- **Write Scope:**
  - `docs/USER_GUIDE.md`
  - `docs/SETUP_RESEARCH_PROJECT.md`
  - `docs/COMPIO_CAPABILITY_MAP.md`
  - `README.md`
- **Inputs:** Accepted Wave 1 workspace files (`T1`, `T2`, `T3`), `SPEC.md`, current doc files at `main` (`59cd79d`)
- **Steps:**
  - Replace all `\bcheap[a-z]*\b` wording in `docs/USER_GUIDE.md` (`:159,160,212`) and `docs/COMPIO_CAPABILITY_MAP.md` (`:40`) so doc summaries exactly mirror the updated Wave 1 skills/principles.
  - Document optional SHA-stamped `CODEBASE.md` (for both Software and Research modes, distinct from `research/ARCH.md`, authored/refreshed by `code-worker`), `HANDOFF.md`-first session pickup, and mutable handed-over codebase onboarding cleanly across `docs/SETUP_RESEARCH_PROJECT.md`, `docs/USER_GUIDE.md`, and `README.md` without bloating prose.
  - Verify all relative Markdown links and headings with `python3 scripts/validate.py`.
- **Deliverables:** Updated 4 documentation files with zero `cheap*` wording, accurate alignment to Wave 1 canonical files, and zero broken links.
- **Budget & Do Not:** `CPU`, `< 5 min`; Do not edit historical logs (`docs/VERIFICATION_REPORT.md`, `REVIEW_FEEDBACK.md`, `IMPLEMENTATION_PLAN.md`, `handoffs/*.md`) or files outside Write Scope; do not invent undocumented features or contradict Wave 1 contracts.
- **Verify Command & Tier:** `python3 -c "import pathlib, re, sys; files = ['docs/USER_GUIDE.md', 'docs/SETUP_RESEARCH_PROJECT.md', 'docs/COMPIO_CAPABILITY_MAP.md', 'README.md']; missing = [f for f in files if not pathlib.Path(f).is_file()]; hits = [f for f in files if not missing and re.search(r'\bcheap[a-z]*\b', pathlib.Path(f).read_text(), re.I)]; sys.exit(f'missing={missing} hits={hits}') if (missing or hits) else print('OK: 4 doc files clean')" && python3 scripts/validate.py && git diff --check` (`T1`)
- **Execution Gate:** `VALID:` Zero `cheap*` matches in the 4 doc files, `python3 scripts/validate.py` PASS, and `git diff --check` PASS | `INVALID:` Residual `cheap*` wording, broken Markdown link/anchor, or factual mismatch with Wave 1 artifacts | `INCONCLUSIVE:` Environment/tool failure
- **Independent Review:** `scope-reviewer` (`routine_review`)
- **Review Attack Focus:** Check doc claims against Wave 1 canonical files (`SKILL.md`, `research-setup/SKILL.md`, `assets/project-template/CODEBASE.md`, `handoff/SKILL.md`) for drift, over-claiming, broken links, or untouched `cheap*` phrases.
