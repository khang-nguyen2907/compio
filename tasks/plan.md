# Plan: Compio Wave 2 — Transferable Routing in `SKILL.md` and Leaf-Contract Hardening

- **Spec:** [SPEC.md](../SPEC.md) (`APPROVED`)
- **Mode:** software
- **Status:** COMPLETED
- **Baseline Commit:** `e843bac` (`main`, post-Wave 1 `ad76e9b`)

## Ticket Board

| ID | Type | Status | Owner | Depends | Checkpoint | Verify Tier | Reviewers | Evidence |
|---|---|---|---|---|---|---|---|---|
| `W2-T1` | software | `ACCEPTED` | `code-worker` (`complex_implementation`) | None | — | `T1` | `code-reviewer` (`complex_review`), `scope-reviewer` (`routine_review`) | `167L / 23,275B` (`agy --strict`, `code`+`scope` PASS) |
| `W2-T2` | software | `ACCEPTED` | `code-worker` (`complex_implementation`) | None | — | `T1` | `code-reviewer` (`complex_review`), `scope-reviewer` (`routine_review`) | `11` Group A playbooks `16–17L` (`R1` fix + `code`+`scope` PASS) |
| `W2-T3` | software | `ACCEPTED` | `code-worker` (`simple_implementation`) | None | — | `T1` | `scope-reviewer` (`routine_review`) | `5` Group B playbooks `15L` + companion links (`scope` PASS) |
| `W2-T4` | software | `ACCEPTED` | `code-worker` (`complex_implementation`) | None | — | `T1` | `code-reviewer` (`complex_review`), `scope-reviewer` (`routine_review`) | `9` Group C playbooks `15L` + safety gates (`code`+`scope` PASS) |
| `W2-T5` | software | `ACCEPTED` | `code-worker` (`simple_implementation`) | None | — | `T1` | `scope-reviewer` (`routine_review`) | `7` principles `7L`, total `31` (`scope` PASS) |
| `W2-T6` | software | `ACCEPTED` | `code-worker` (`complex_implementation`) | `W2-T1, W2-T2, W2-T3, W2-T4, W2-T5` | — | `T4` | `code-reviewer` (`complex_review`) | `<=24KB` raw guard + `14` neg tests + `44` cases (`84/84` `T4`, `R1` fix + `code` PASS) |

## Architecture & Interface Decisions

- **Hard byte budget on `SKILL.md`:** Antigravity's `agy plugin validate --strict` truncates any `SKILL.md` body beyond `24,000` UTF-8 bytes (measured after closing frontmatter `\n---\n`; baseline is `22,602` bytes, `1,398` headroom). `W2-T1` first reclaims `1,297` bytes by collapsing redundant `Read` + `principle-<slug>` link-label boilerplate across all 31 principles into direct title links (`2,695` bytes headroom to `24,000` / `2,195` bytes to `23,500`), leaving ~23–29 bytes per entry across 39 playbooks and 42 routed skills after the 2 framing sentences — requiring terse 2–4 word cues rather than verbose sentences, targeting `<= 23,500` body bytes (`<= 220` lines).
- **Transferability-preserving 3-layer routing:**
  - `Principles`: signal/tension-based triggers (cross-cutting, no phase lock).
  - `Routed skills`: intent/capability micro-descriptions (`2–4` words) preserving all 42 existing links and free cross-stage use, plus 1 concise sentence clarifying that the 10 playbook-paired `research-*` skills listed there are operator-invocable entry points while `playbooks/` define Master's multi-step orchestration (the 3 audit skills `research-{claim,data,evaluation}-audit` remain unlinked in `SKILL.md` to protect byte budget).
  - `Playbooks`: compact goal/symptom cluster cues disambiguating overlapping clusters without enforcing rigid linear step order.
- **Standardized compact playbook contract (`12–22` lines; target `12–20`, hard cap `<= 22`):** Every upgraded playbook includes 5 concise operational elements — (1) Entry trigger / prerequisites, (2) Worker & reviewer roles, (3) Core steps, (4) Failure / abort / escalation branch, (5) Target artifact(s) & a new standardized `Exit:` uppercase state-enum prefix (adopting the uppercase-enum convention of `baseline-investigation.md`, `reproduction.md`, `reference-paper-study.md`, and `idea-red-team.md` without modifying the 14 untouched playbooks). Group B playbooks link companion `../../research-*/SKILL.md` rather than duplicating methodology prose.
- **Standardized compact principle contract (`6–10` lines):** Every sharpened principle keeps 3 concrete elements — operational rule/checklist, banned anti-pattern, and conflict tie-breaker against overlapping sibling principles.
- **No new files outside `evals/` / no extra routing-catalog indirection:** All routing stays inside `SKILL.md`; counts stay fixed at `54` skills, `31` principles, `39` playbooks, and `12` agents.

## Dependency Graph & Parallel Waves

```text
Wave 1 (parallel, 5 strictly disjoint write scopes):
  W2-T1 (SKILL.md) || W2-T2 (11 playbooks A) || W2-T3 (5 playbooks B) || W2-T4 (9 playbooks C) || W2-T5 (7 principles)
                                            \         |         /
                                           (Wave 1 Review Gate)
                                                      |
Wave 2 (final validator, negative tests, evals & T4 suite):
                                                    W2-T6
```

- **Wave 1 (`W2-T1`..`W2-T5`):** 5 parallel tickets with zero overlapping files (total `33` files: `1` orchestrator skill + `25` playbooks + `7` principles).
- **Wave 2 (`W2-T6`):** Depends on all 5 Wave 1 tickets accepted; locks `<= 24,000` body-byte and Wave 2 structural invariants in `scripts/validate.py`, adds negative tests in `evals/test_validate.py`, adds 2 behavior cases in `evals/behavior-cases.json`, and runs the full `T4` suite.

## Risks, Blast Radius & Rollback

- **Exceeding `24,000` UTF-8 body bytes in `SKILL.md`:** Mitigated by reclaiming `1,297` bytes of `Read` + `principle-<slug>` boilerplate first, keeping cues to ~23–29 bytes/entry, asserting `body_bytes <= 24000` directly in `W2-T1`'s Verify Command (using exact frontmatter `\n---\n` parsing), running `evals/test_stage_plugin.py` (`agy plugin validate --strict`), and locking the check in `scripts/validate.py` (`W2-T6`).
- **Breaking Wave 1 invariants in `SKILL.md` or `session-pickup.md`:** Mitigated by running `python3 scripts/validate.py` + `python3 -m unittest evals/test_validate.py` in `W2-T1` and `W2-T4`.
- **Accidental `\bcheap[a-z]*\b` reintroduction or broken relative links in Group B playbooks (`../../research-*/SKILL.md`):** Mitigated by `scripts/validate.py` (which enforces both link/anchor validity and zero `\bcheap[a-z]*\b` repo-wide).
- **Rollback:** All edits are isolated in git-tracked files on `main`; revert any individual ticket cleanly with `git checkout -- <ticket Write Scope>`.

## Ticket Breakdown

### W2-T1: Upgrade `SKILL.md` routing with transferable signals, playbook micro-narratives, and skill intent cues
- **Spec Ref:** `SPEC.md` — In Scope #1; Acceptance Criteria #1
- **Owner / Profile:** `code-worker` / `complex_implementation`
- **Depends / Wave:** None | Wave 1
- **Write Scope:**
  - `skills/research-engineering-mode/SKILL.md`
- **Inputs:** Current `skills/research-engineering-mode/SKILL.md` (`163` lines, `22,602` body bytes after closing `\n---\n` at `e843bac`), `SPEC.md`, `scripts/validate.py`, `evals/test_stage_plugin.py`, `evals/test_validate.py`
- **Steps:**
  - Add a 1-sentence **transferability rule** at the start of routing (groupings organize by typical use, not rigid stages; invoke any principle, routed skill, or playbook whenever its underlying signal or problem fits).
  - Compact `## Principles` by removing redundant `Read` + `principle-<slug>` link-label boilerplate across all 31 bullets (linking each principle title directly to `principles/<slug>.md` followed by a concise signal trigger), reclaiming `1,297` bytes while keeping all 31 `(principles/<name>.md)` links and sharpening vague triggers.
  - Upgrade `## Playbooks` into compact goal/symptom cluster cues covering all 39 playbooks, disambiguating overlapping clusters (`defect-diagnosis` vs `runtime-forensics` vs `trace-forensics` vs `compute-performance`; `autonomous-run` vs `autopilot-parallel` vs `autopilot-stack` vs `run-babysit`; etc.) without imposing rigid linear order.
  - Upgrade `## Routed skills` with crisp 2–4 word intent micro-descriptions preserving all 42 existing links and transferability, and state clearly in 1 sentence that the 10 playbook-paired `research-*` skills listed there are operator-invocable entry points while `playbooks/` define Master multi-step orchestration.
  - Stay within the ~23–29 bytes/entry budget so total body stays `<= 24,000` UTF-8 bytes (target `<= 23,500` bytes) and `<= 220` lines, preserving every `scripts/validate.py` invariant and exact `evals/test_validate.py` fixture string (`Check \`HANDOFF.md\` first`, `never \`handoffs/\` archives by default`, `## Enter a project`, `anti-cheat spot-checks`, `master-readonly-fast-path`, `Delegate bulk multi-file repo discovery`).
- **Deliverables:** Updated `skills/research-engineering-mode/SKILL.md` (`<= 220` lines, `<= 24,000` UTF-8 body bytes, all 31 principles + 39 playbooks + 42 routed skills linked) passing validator, negative tests, and strict Gemini plugin validation.
- **Budget & Do Not:** `CPU`, `< 10 min`; Do not exceed `220` lines or `24,000` UTF-8 body bytes; do not drop any of the 31 principle links, 39 playbook links, 42 routed skill links, `validate.py` invariant strings, or `evals/test_validate.py` fixture substrings listed above; do not drop any Wave 1 rule; do not introduce `\bcheap[a-z]*\b`.
- **Verify Command & Tier:** `python3 -c "import pathlib, re; p = pathlib.Path('skills/research-engineering-mode/SKILL.md'); t = p.read_text(encoding='utf-8').replace('\r\n', '\n'); assert t.startswith('---\n'); end = t.find('\n---\n', 4); assert end >= 0; body = t[end + 5:]; lines = len(t.splitlines()); b = len(body.encode('utf-8')); assert lines <= 220, f'lines={lines}'; assert b <= 24000, f'body_bytes={b}'; assert re.search(r'(?i)(transferab|not rigid|regardless of (phase|stage)|whenever its .*fits)', body), 'missing transferability rule'; pbs = sorted(f.name for f in pathlib.Path('skills/research-engineering-mode/playbooks').glob('*.md')); missing_pb = [f for f in pbs if f'(playbooks/{f})' not in body]; routed = re.findall(r'\(\.\./([a-z0-9-]+)/SKILL\.md\)', body); assert not missing_pb, f'missing playbooks={missing_pb}'; assert len(set(routed)) >= 44, f'routed skills dropped: {len(set(routed))}'; print(f'OK: SKILL.md lines={lines} body_bytes={b} (headroom={24000-b}) routed={len(set(routed))}')" && python3 scripts/validate.py && python3 -m unittest evals/test_validate.py evals/test_stage_plugin.py && git diff --check` (`T1`)
- **Execution Gate:** `VALID:` `SKILL.md <= 220` lines and `<= 24,000` UTF-8 body bytes, all 31 principles, 39 playbooks, and `>= 44` unique routed skill links across body (`>= 42` in `## Routed skills` + `2` in `## Reply`) linked, transferability rule present, `validate.py` + `test_validate.py` + `test_stage_plugin.py` (including `agy plugin validate --strict`) + `git diff --check` all pass | `INVALID:` Byte/line cap exceeded, dropped link/invariant, semantic loss, or test failure | `INCONCLUSIVE:` Environment/tool failure
- **Independent Review:** `code-reviewer` (`complex_review`), `scope-reviewer` (`routine_review`)
- **Review Attack Focus:** Inspect `git diff -- skills/research-engineering-mode/SKILL.md` to confirm (1) zero semantic loss in `Triage`, `Non-negotiables`, `Enter a project`, `Collaborate`, `Delegate`, or `Review`, (2) `Principles`, `Playbooks`, and `Routed skills` preserve full transferability (no rigid stage locking), (3) overlapping clusters (`defect-diagnosis`/`runtime-forensics`/`trace-forensics`/`compute-performance` and `autonomous-run`/`autopilot-*`/`run-babysit`) are genuinely disambiguated, and (4) body bytes stay comfortably below `24,000`.

### W2-T2: Upgrade 11 reproduce/diagnose/build skeleton playbooks to compact operational contracts
- **Spec Ref:** `SPEC.md` — In Scope #2 (Group A); Acceptance Criteria #2
- **Owner / Profile:** `code-worker` / `complex_implementation`
- **Depends / Wave:** None | Wave 1
- **Write Scope:**
  - `skills/research-engineering-mode/playbooks/paper-parity.md`
  - `skills/research-engineering-mode/playbooks/defect-diagnosis.md`
  - `skills/research-engineering-mode/playbooks/runtime-forensics.md`
  - `skills/research-engineering-mode/playbooks/trace-forensics.md`
  - `skills/research-engineering-mode/playbooks/compute-performance.md`
  - `skills/research-engineering-mode/playbooks/prototype.md`
  - `skills/research-engineering-mode/playbooks/refactoring.md`
  - `skills/research-engineering-mode/playbooks/research-feature.md`
  - `skills/research-engineering-mode/playbooks/data-preparation.md`
  - `skills/research-engineering-mode/playbooks/model-implementation.md`
  - `skills/research-engineering-mode/playbooks/evaluation-implementation.md`
- **Inputs:** Current 11 playbook files at `e843bac`, `SPEC.md`, exemplar playbooks (`reproduction.md`, `autonomous-run.md`), `skills/research-engineering-mode/references/task-contract.md`
- **Steps:**
  - Upgrade each of the 11 playbooks to `12–22` lines following the compact operational contract: (1) Entry trigger / prerequisites (disambiguating `defect-diagnosis` vs `runtime-forensics` vs `trace-forensics` vs `compute-performance`), (2) Worker & reviewer roles (using canonical role names from `agents/*.md`), (3) Core ordered steps, (4) Failure / abort / escalation branch, (5) Target artifact(s) and explicit `Exit:` uppercase state enum (e.g., `VERIFIED | REVISED | BLOCKED | INCONCLUSIVE` or domain-matched states).
  - In `research-feature.md`, link `T1`/`T2`/`T3` directly to `../references/task-contract.md#required-task-details` and require an approved spec/plan before implementation.
  - In `prototype.md`, require scratch/isolated worktree separation and an explicit promotion gate (`spec` -> `plan`) before any prototype code enters production paths.
  - Keep zero `\bcheap[a-z]*\b` wording and zero broken relative Markdown links.
- **Deliverables:** Updated 11 playbooks in Write Scope (`12–22` lines each) with explicit trigger, roles, failure branch, target artifact, and `Exit:` state enum.
- **Budget & Do Not:** `CPU`, `< 10 min`; Do not edit files outside the 11 listed playbooks; do not exceed `22` lines per playbook or add tutorial prose; do not invent non-canonical agent role names; do not introduce `\bcheap[a-z]*\b`.
- **Verify Command & Tier:** `python3 -c "import pathlib, re; files = ['paper-parity.md', 'defect-diagnosis.md', 'runtime-forensics.md', 'trace-forensics.md', 'compute-performance.md', 'prototype.md', 'refactoring.md', 'research-feature.md', 'data-preparation.md', 'model-implementation.md', 'evaluation-implementation.md']; base = pathlib.Path('skills/research-engineering-mode/playbooks'); bt = chr(96); exit_re = re.compile(r'(?m)^(?:- )?(?:\*\*Exit:\*\*|\*\*Exit\*\*:|Exit:)\s*' + bt + r'?[A-Z][A-Z0-9_]+'); bad = []; [bad.append((f, len(t.splitlines()), len([l for l in t.splitlines() if l.strip()]), bool(exit_re.search(t)))) for f in files for t in [(base/f).read_text()] if not (12 <= len(t.splitlines()) <= 22 and len([l for l in t.splitlines() if l.strip()]) >= 8 and exit_re.search(t))]; rf = (base/'research-feature.md').read_text(); assert not bad, f'contract check failed: {bad}'; assert '../references/task-contract.md#required-task-details' in rf, 'research-feature.md missing #required-task-details anchor'; print('OK: 11 Group A playbooks verified')" && python3 scripts/validate.py && git diff --check` (`T1`)
- **Execution Gate:** `VALID:` All 11 playbooks are `12–22` lines (`>= 8` non-empty) with standardized `Exit:` uppercase enum, `research-feature.md` links `../references/task-contract.md#required-task-details`, `validate.py` (including zero `cheap*` & link/anchor checks) + `git diff --check` pass | `INVALID:` Line-envelope violation, missing roles/failure/exit fields, broken anchor, or `cheap*` hit | `INCONCLUSIVE:` Environment/tool failure
- **Independent Review:** `code-reviewer` (`complex_review`), `scope-reviewer` (`routine_review`)
- **Review Attack Focus:** Check that (1) `defect-diagnosis`, `runtime-forensics`, `trace-forensics`, and `compute-performance` have genuinely non-overlapping entry triggers, (2) named roles match canonical `agents/*.md` permissions (e.g., offline `code-explorer`/`data-worker` vs writable `code-worker`), (3) no playbook weakens locked protocols, immutability, or review gates, and (4) `research-feature.md` link anchor resolves cleanly.

### W2-T3: Upgrade 5 skill-paired discover/analyze playbooks with thin Master orchestration hooks
- **Spec Ref:** `SPEC.md` — In Scope #2 (Group B); Acceptance Criteria #2
- **Owner / Profile:** `code-worker` / `simple_implementation`
- **Depends / Wave:** None | Wave 1
- **Write Scope:**
  - `skills/research-engineering-mode/playbooks/hypothesis-design.md`
  - `skills/research-engineering-mode/playbooks/experiment-design.md`
  - `skills/research-engineering-mode/playbooks/interpretability.md`
  - `skills/research-engineering-mode/playbooks/error-analysis.md`
  - `skills/research-engineering-mode/playbooks/model-improvement.md`
- **Inputs:** Current 5 playbook files and their 5 companion skills (`skills/research-{hypothesis-design,experiment-design,interpretability,error-analysis,model-improvement}/SKILL.md`) at `e843bac`, `SPEC.md`
- **Steps:**
  - Upgrade each of the 5 playbooks to `12–22` lines as thin Master orchestration contracts: link its companion `../../research-<name>/SKILL.md` for methodology instead of repeating skill prose, and specify entry trigger/prereqs, worker & reviewer roles (including `biology-reviewer`/`evaluation-reviewer`/`novelty-reviewer` where relevant), core orchestration sequence, failure/abort branch (e.g., alignment failure in `error-analysis.md`, execution-validity audit before interpreting metrics in `model-improvement.md`, red-team gate before locking a novel hypothesis), target canonical artifact(s), and explicit `Exit:` uppercase state enum.
  - Keep zero `\bcheap[a-z]*\b` wording and zero broken relative Markdown links.
- **Deliverables:** Updated 5 Group B playbooks (`12–22` lines each) linked cleanly to companion `../../research-*/SKILL.md` with explicit roles, failure branch, artifact target, and `Exit:` state enum.
- **Budget & Do Not:** `CPU`, `< 5 min`; Do not edit any `skills/research-*/SKILL.md` files; do not copy methodology prose from companion skills into playbooks; do not exceed `22` lines per playbook; do not introduce `\bcheap[a-z]*\b`.
- **Verify Command & Tier:** `python3 -c "import pathlib, re; pairs = [('hypothesis-design.md', '../../research-hypothesis-design/SKILL.md'), ('experiment-design.md', '../../research-experiment-design/SKILL.md'), ('interpretability.md', '../../research-interpretability/SKILL.md'), ('error-analysis.md', '../../research-error-analysis/SKILL.md'), ('model-improvement.md', '../../research-model-improvement/SKILL.md')]; base = pathlib.Path('skills/research-engineering-mode/playbooks'); bt = chr(96); exit_re = re.compile(r'(?m)^(?:- )?(?:\*\*Exit:\*\*|\*\*Exit\*\*:|Exit:)\s*' + bt + r'?[A-Z][A-Z0-9_]+'); bad = []; [bad.append((f, len(t.splitlines()), lnk in t, bool(exit_re.search(t)))) for f, lnk in pairs for t in [(base/f).read_text()] if not (12 <= len(t.splitlines()) <= 22 and len([l for l in t.splitlines() if l.strip()]) >= 8 and lnk in t and exit_re.search(t))]; assert not bad, f'Group B check failed: {bad}'; print('OK: 5 Group B playbooks verified')" && python3 scripts/validate.py && git diff --check` (`T1`)
- **Execution Gate:** `VALID:` All 5 playbooks are `12–22` lines, link their companion `../../research-*/SKILL.md`, include `Exit:` state enum, and pass `validate.py` + `git diff --check` | `INVALID:` Missing companion link, duplicated methodology bloat, missing exit/roles, or validator failure | `INCONCLUSIVE:` Environment/tool failure
- **Independent Review:** `scope-reviewer` (`routine_review`)
- **Review Attack Focus:** Verify each playbook stays thin (no copy-paste duplication of `skills/research-*/SKILL.md`), preserves `Execution Gate` vs `Scientific Target` separation (especially `model-improvement.md` and `experiment-design.md`), and uses valid canonical reviewer roles.

### W2-T4: Upgrade 9 operate/deliver skeleton playbooks with roles, failure recovery, and safety gates
- **Spec Ref:** `SPEC.md` — In Scope #2 (Group C); Acceptance Criteria #2
- **Owner / Profile:** `code-worker` / `complex_implementation`
- **Depends / Wave:** None | Wave 1
- **Write Scope:**
  - `skills/research-engineering-mode/playbooks/autopilot-parallel.md`
  - `skills/research-engineering-mode/playbooks/autopilot-stack.md`
  - `skills/research-engineering-mode/playbooks/run-babysit.md`
  - `skills/research-engineering-mode/playbooks/session-pickup.md`
  - `skills/research-engineering-mode/playbooks/pause-safely.md`
  - `skills/research-engineering-mode/playbooks/urgent-plan-amendment.md`
  - `skills/research-engineering-mode/playbooks/milestone-shipping.md`
  - `skills/research-engineering-mode/playbooks/open-pr.md`
  - `skills/research-engineering-mode/playbooks/workspace-cleanup.md`
- **Inputs:** Current 9 playbook files at `e843bac`, `SPEC.md`, `skills/research-engineering-mode/playbooks/autonomous-run.md`, `skills/handoff/SKILL.md`, `scripts/validate.py`, `evals/test_validate.py`
- **Steps:**
  - Upgrade each of the 9 playbooks to `12–22` lines with entry trigger/prereqs (disambiguating `autopilot-parallel`, `autopilot-stack`, and `run-babysit` from `autonomous-run.md`), worker/reviewer roles, core steps, concrete failure/abort/recovery branch (e.g., transient infra vs fatal scientific/gate failure in `run-babysit.md`; merge/integration conflict in `autopilot-parallel.md`/`autopilot-stack.md`; dirty worktree & running jobs in `pause-safely.md`; authority boundary requiring operator approval in `urgent-plan-amendment.md`), target artifact(s), and explicit `Exit:` uppercase state enum.
  - In `session-pickup.md`, preserve EVERY Wave 1 marker enforced by `scripts/validate.py` and exact `evals/test_validate.py` fixtures (`read \`HANDOFF.md\` first`, `Never read \`handoffs/\` archive files by default`, `Check optional \`CODEBASE.md\` when present`, live-state reconciliation, standalone vs guarded bridge) while adding explicit Roles/Failure/Exit fields.
  - In `open-pr.md`, require explicit operator authorization before pushing branches or opening remote PRs, plus passing verification & reviewer gates.
  - In `workspace-cleanup.md`, require explicit operator confirmation and safety check before deleting unmerged branches, stashes, or experiment checkpoints/artifacts.
  - Keep zero `\bcheap[a-z]*\b` wording and zero broken relative Markdown links.
- **Deliverables:** Updated 9 Group C playbooks (`12–22` lines each) passing `scripts/validate.py`, `evals/test_validate.py`, and safety-gate checks.
- **Budget & Do Not:** `CPU`, `< 10 min`; Do not break any Wave 1 `session-pickup.md` validator/test assertion or the 3 verbatim `evals/test_validate.py` substrings listed above; do not omit operator confirmation gates in `open-pr.md`, `workspace-cleanup.md`, or `urgent-plan-amendment.md`; do not exceed `22` lines per playbook; do not introduce `\bcheap[a-z]*\b`.
- **Verify Command & Tier:** `python3 -c "import pathlib, re; files = ['autopilot-parallel.md', 'autopilot-stack.md', 'run-babysit.md', 'session-pickup.md', 'pause-safely.md', 'urgent-plan-amendment.md', 'milestone-shipping.md', 'open-pr.md', 'workspace-cleanup.md']; base = pathlib.Path('skills/research-engineering-mode/playbooks'); bt = chr(96); exit_re = re.compile(r'(?m)^(?:- )?(?:\*\*Exit:\*\*|\*\*Exit\*\*:|Exit:)\s*' + bt + r'?[A-Z][A-Z0-9_]+'); bad = []; [bad.append((f, len(t.splitlines()), len([l for l in t.splitlines() if l.strip()]), bool(exit_re.search(t)))) for f in files for t in [(base/f).read_text()] if not (12 <= len(t.splitlines()) <= 22 and len([l for l in t.splitlines() if l.strip()]) >= 8 and exit_re.search(t))]; assert not bad, f'Group C check failed: {bad}'; print('OK: 9 Group C playbooks verified')" && python3 scripts/validate.py && python3 -m unittest evals/test_validate.py && git diff --check` (`T1`)
- **Execution Gate:** `VALID:` All 9 playbooks are `12–22` lines (`>= 8` non-empty) with standardized `Exit:` uppercase enum, `validate.py` + `evals/test_validate.py` + `git diff --check` pass (semantic safety gates in `open-pr.md`, `workspace-cleanup.md`, and `urgent-plan-amendment.md` verified by `code-reviewer`) | `INVALID:` Broken `session-pickup.md` invariant, missing safety confirmation gate, missing exit/failure fields, or validator failure | `INCONCLUSIVE:` Environment/tool failure
- **Independent Review:** `code-reviewer` (`complex_review`), `scope-reviewer` (`routine_review`)
- **Review Attack Focus:** Check that (1) `open-pr.md`, `workspace-cleanup.md`, and `urgent-plan-amendment.md` cannot authorize unapproved remote pushes, destructive deletions, or silent protocol edits, (2) `autopilot-parallel`, `autopilot-stack`, and `run-babysit` clearly separate recoverable infra retries from scientific/review gates (matching `autonomous-run.md`), and (3) `session-pickup.md` preserves every Wave 1 `HANDOFF.md`/`CODEBASE.md`/bridge rule intact.

### W2-T5: Sharpen 7 aphoristic principle leaves with concrete rules, anti-patterns, and tie-breakers
- **Spec Ref:** `SPEC.md` — In Scope #3; Acceptance Criteria #3
- **Owner / Profile:** `code-worker` / `simple_implementation`
- **Depends / Wave:** None | Wave 1
- **Write Scope:**
  - `skills/research-engineering-mode/principles/usefulness-first.md`
  - `skills/research-engineering-mode/principles/build-the-lever.md`
  - `skills/research-engineering-mode/principles/sequence-verifiable-units.md`
  - `skills/research-engineering-mode/principles/outcome-oriented-execution.md`
  - `skills/research-engineering-mode/principles/redesign-from-first-principles.md`
  - `skills/research-engineering-mode/principles/model-the-domain.md`
  - `skills/research-engineering-mode/principles/minimize-reader-load.md`
- **Inputs:** Current 7 principle files plus overlapping siblings (`minimal-change.md`, `migrate-then-delete.md`, `type-discipline.md`, `progressive-disclosure.md`) at `e843bac`, `SPEC.md`
- **Steps:**
  - Sharpen each of the 7 principle files to `6–10` lines keeping `# <Title>` on line 1 and packing 3 concrete elements: (1) operational rule/checklist or selection criteria, (2) concrete anti-pattern/failure mode to avoid, and (3) explicit conflict tie-breaker distinguishing it from overlapping siblings (`build-the-lever` & `redesign-from-first-principles` vs `minimal-change`; `outcome-oriented-execution` vs `migrate-then-delete`; `model-the-domain` vs `type-discipline`; `minimize-reader-load` vs `progressive-disclosure`; `usefulness-first` resolving scientific value vs implementation convenience).
  - Keep zero `\bcheap[a-z]*\b` wording and do not add or remove any file in `principles/` (count stays `31`).
- **Deliverables:** Updated 7 principle leaves (`6–10` lines each) with concrete operational criteria, anti-patterns, and conflict tie-breakers.
- **Budget & Do Not:** `CPU`, `< 5 min`; Do not edit any other file in `principles/` (leave the other 24 untouched); do not add/delete principle files; do not exceed `10` lines per file; do not introduce `\bcheap[a-z]*\b`.
- **Verify Command & Tier:** `python3 -c "import pathlib; files = ['usefulness-first.md', 'build-the-lever.md', 'sequence-verifiable-units.md', 'outcome-oriented-execution.md', 'redesign-from-first-principles.md', 'model-the-domain.md', 'minimize-reader-load.md']; base = pathlib.Path('skills/research-engineering-mode/principles'); bad = [(f, len(t.splitlines()), len([l for l in t.splitlines() if l.strip()])) for f in files for t in [(base/f).read_text()] if not (6 <= len(t.splitlines()) <= 10 and len([l for l in t.splitlines() if l.strip()]) >= 4 and t.startswith('# '))]; assert not bad, f'Principle check failed: {bad}'; print('OK: 7 principles sharpened')" && python3 scripts/validate.py && git diff --check` (`T1`)
- **Execution Gate:** `VALID:` All 7 principle files are `6–10` lines starting with `# `, principle count stays `31`, `validate.py` + `git diff --check` pass | `INVALID:` Line-envelope violation, broken heading, `cheap*` match, or validator failure | `INCONCLUSIVE:` Environment/tool failure
- **Independent Review:** `scope-reviewer` (`routine_review`)
- **Review Attack Focus:** Verify each sharpened principle adds real decision power beyond its `SKILL.md` trigger (concrete checklist/anti-pattern/tie-breaker) rather than padding prose, and introduces zero contradictions with `minimal-change.md`, `migrate-then-delete.md`, `type-discipline.md`, or `progressive-disclosure.md`.

### W2-T6: Add 24,000-byte body guard, Wave 2 validator invariants, negative tests, and behavior evals
- **Spec Ref:** `SPEC.md` — In Scope #4; Acceptance Criteria #4, #5, #6
- **Owner / Profile:** `code-worker` / `complex_implementation`
- **Depends / Wave:** `W2-T1, W2-T2, W2-T3, W2-T4, W2-T5` | Wave 2
- **Write Scope:**
  - `scripts/validate.py`
  - `evals/test_validate.py`
  - `evals/behavior-cases.json`
- **Inputs:** Accepted Wave 1 files (`W2-T1`..`W2-T5`), `SPEC.md`, `scripts/validate.py`, `evals/test_validate.py`, `evals/behavior-cases.json`
- **Steps:**
  - Update `scripts/validate.py`:
    - Enforce `len(body.encode("utf-8")) <= 24000` on every `skills/*/SKILL.md` (stripping YAML frontmatter via `text.replace("\r\n", "\n")`, checking `startswith("---\n")`, and taking `text[end + 5:]` after closing `\n---\n` — matching `agy plugin validate --strict`).
    - Verify `skills/research-engineering-mode/SKILL.md` states the transferability routing rule, links all `39` playbooks under `skills/research-engineering-mode/playbooks/*.md`, and preserves all `>= 44` unique routed skill links across `body` (`>= 42` inside `## Routed skills`).
    - Verify all 25 upgraded playbooks (Groups A, B, C — scoped strictly to those 25 files so the 14 untouched playbooks remain unaffected) stay within `12–22` lines and retain a standardized `Exit:` uppercase state-enum line, and that the 5 Group B playbooks link their companion `../../research-*/SKILL.md`.
    - Keep all existing Wave 1 and baseline validator assertions strictly intact.
  - Update `evals/test_validate.py` with isolated temp-tree negative tests proving `scripts/validate.py` fails when:
    - Any `skills/*/SKILL.md` body exceeds `24,000` UTF-8 bytes.
    - The transferability routing rule, a playbook link, or a routed skill link is removed from `skills/research-engineering-mode/SKILL.md`.
    - `Exit:` or a companion skill link is stripped from an upgraded playbook, or an upgraded playbook exceeds `22` lines.
  - Update `evals/behavior-cases.json` with 2 new schema-valid behavior cases (`id`, `kind`, `flow`, `prompt`, `assertions >= 2`):
    1. Transferable cross-stage invocation of a principle/skill outside a linear workflow phase (e.g., invoking `attack-the-premise` or `research-blast-radius` mid-debug or mid-design without refusing due to phase grouping).
    2. Disambiguating overlapping diagnostic/forensic playbooks (`defect-diagnosis` vs `runtime-forensics` vs `trace-forensics` vs `compute-performance`) based on symptom class.
  - Run full `T4` verification suite (`python3 scripts/validate.py && python3 -m unittest discover -s evals && git diff --check`).
- **Deliverables:** Updated `scripts/validate.py`, `evals/test_validate.py`, and `evals/behavior-cases.json`, plus verbatim full `T4` suite output.
- **Budget & Do Not:** `CPU`, `< 10 min`; Do not leave staging artifacts in `.compio/`; do not relax any existing validator assertion or delete existing behavior cases; do not test `SKILL.md` body bytes using line count as a proxy; do not introduce `\bcheap[a-z]*\b`.
- **Verify Command & Tier:** `python3 scripts/validate.py && python3 -m unittest discover -s evals && git diff --check` (`T4`)
- **Execution Gate:** `VALID:` `scripts/validate.py` PASS (enforcing `<= 24,000` body bytes + Wave 2 invariants), full `unittest discover -s evals` PASS (including new negative tests in `evals/test_validate.py` and `test_stage_plugin.py` `agy plugin validate --strict`), and `git diff --check` PASS | `INVALID:` Any validator, unittest, negative-test, or staging failure | `INCONCLUSIVE:` Environment/tool failure
- **Independent Review:** `code-reviewer` (`complex_review`)
- **Review Attack Focus:** Verify (1) the `24,000`-byte body check parses YAML frontmatter identically to `agy plugin validate --strict` (UTF-8 body bytes after closing `---`, not total file bytes), (2) all new negative tests in `evals/test_validate.py` genuinely trip `validate.ERRORS` on isolated temp trees without mutating live files, (3) zero existing invariants were weakened, and (4) the 2 new `behavior-cases.json` cases test realistic routing/transferability failures.
