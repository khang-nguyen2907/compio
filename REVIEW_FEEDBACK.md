# Compio Framework & Diff Review Feedback

- **Reviewed against:** `HEAD` (`3472af8`) + uncommitted working-tree diff (`spec`/`plan`/`build`, `research-checkpoints.md`, `compio checkpoint`, `claude_master_guard.py` updates)
- **Baseline checks run:** `python3 scripts/validate.py` (PASS: 84 -> 53 top-level skills + 31 internal principles, 12 agents), `python3 -m unittest discover -s evals` (PASS: 38 -> 63 tests after fixes)
- **Status (2026-12-20):**
  - **Resolved & verified (P0 + P1 + P2 #13, #14 + Token/Review Efficiency):** Items **#1–#14** (`#2`, `#3`, `#11` by Codex; `#1`, `#4–#10`, `#12`, `#13`, within-provider `model_profile`/`routine_review`/`complex_review`, Review Packet + fail-closed budgets, and `compio review-loop` by Gemini Master + tiered workers/reviewers; `#14` Core Engineering Engine vs CompBio Research Domain Pack logical layering across manifests, contracts, 5 Core agents / 2 Core review skills, CLI help, and docs).
  - **Open (P2 architectural follow-ups):** Item **#15**.
- **Audience:** Codex / Gemini / Claude Compio builders. Each finding includes exact code pointers, concrete failure modes, and acceptance criteria for fixes.

---

## Executive Summary

Compio's core design is strong: strict separation between `CANDIDATE` and `ACCEPTED`, zero-dependency locked registry (`flock` + atomic writes), fail-closed output parsing, honest qualification boundaries, and a clean software-vs-research split in the new `spec` -> `plan` -> `build` workflow.

However, the review found:
1. **High-priority guard & integrity gaps** in both the current diff (`checkpoint` enforcement semantics, shallow staleness checks, software-mode `plan`/`worker` contract mismatch) and runtime (`swarm` missing from Gemini delegation guard, Claude worker `Grep`/`Glob` on `.compio/`, README Quick Start deadlock under `claude_master_guard.py`, Gemini Master missing `--add-dir`, symlink output bypass, permanent `BLOCKED` task-ID lock-in).
2. **Naming and documentation drift** in the current diff (flat-namespace collision risk for `spec`/`plan`/`build` on Antigravity/Codex, missing catalog/handoff updates).
3. **Structural context overhead** (84 top-level skills including 31 internal `principle-*` skills = ~13.9 KB of frontmatter injected on every turn across platforms).

---

## P0 — Fix Before Committing Current Diff

### 1. `gemini_worker_guard.py` is missing Antigravity's `swarm` delegation tool
- **Location:** `scripts/gemini_worker_guard.py` line 8 (`DELEGATION`)
- **Issue:** `DELEGATION` currently lists `{"invoke_subagent", "start_subagent", "define_subagent", "manage_subagents", "browser_subagent", "run_workflow", "send_message", "schedule"}`. Antigravity also exposes `swarm` (`swarm(action="add", ...)`), which spawns worker agents. Currently the `PreToolUse` hook allows `swarm` to execute during the run; `parse_result` only detects it after the fact as `UNAUTHORIZED_TOOL_EVENT`.
- **Fix & Acceptance:**
  - Add `"swarm"` to `DELEGATION` in `scripts/gemini_worker_guard.py`.
  - Add a regression test in `evals/test_provider_bridge.py` confirming `gemini_worker_guard.py` denies `swarm` and `parse_result` classifies a `swarm` step as `UNAUTHORIZED_DELEGATION_EVENT`.
  - Note: modifying `gemini_worker_guard.py` updates `adapter_digest()` (expected; refresh live Gemini qualifications afterward).

### 2. Clarify or harden `compio checkpoint` authority (currently Master can self-unlock)
- **Location:**
  - `scripts/claude_master_guard.py` lines 10-12 (`COORDINATION_COMMANDS` includes `"checkpoint"`)
  - `scripts/compio.py` line 644 (`checkpoint` authorized via `--master-session`)
  - `skills/research-engineering-mode/references/research-checkpoints.md` lines 9-19 ("Bridge enforcement")
- **Issue:** `research-checkpoints.md` presents `compio checkpoint` as bridge enforcement of the human-in-the-loop stop between research rounds. In practice, because Master holds `--master-session` and `claude_master_guard.py` permits `checkpoint`, an over-eager Master running `build` or `autonomous-run` can call `accept R1-REPORT`, immediately call `checkpoint R1 --after R1-REPORT --decision '...'`, and dispatch R2 without operator input. Compare with `qualify` and `master`, which explicitly reject Master sessions and require an operator terminal.
- **Options (pick one intentionally):**
  - **Option A (True bridge enforcement):** Require operator terminal (`sys.stdin.isatty()` and not `COMPIO_EXECUTION_ROLE` / `COMPIO_MASTER_SESSION`, matching `master`) or remove `"checkpoint"` from `COORDINATION_COMMANDS` in `claude_master_guard.py`, so only the operator can open a checkpoint after discussing the report.
  - **Option B (Master-recorded decision, honest contract):** Keep Master able to run `compio checkpoint` for UX convenience, **but** revise `research-checkpoints.md` to state explicitly that the bridge enforces *report acceptance, evidence freshness, and an explicit decision log*, while the pause-for-operator-discussion gate is a *Master workflow policy* (not a technical lock against Master self-continuation).

### 3. `require_ready_inputs` and `record_checkpoint` only check direct staleness (not transitive upstream dependencies)
- **Location:** `scripts/compio.py` lines 369-389 (`require_ready_inputs`, `record_checkpoint`)
- **Issue:**
  - `record_checkpoint` calls `assert_current(store, report)` on `R1-REPORT`, and `require_ready_inputs` calls `assert_current` on direct `dependencies` and `checkpoint["report_task"]`. Neither walks upstream `dependencies` or `after_checkpoints` transitively.
  - Example: `R1-TRAIN` -> `R1-EVAL` -> `R1-REPORT` -> checkpoint `R1` -> `R2-TASK`. If `R1-TRAIN`'s frozen input or output fingerprint changes after `R1-REPORT` was accepted, and `R1-REPORT` did not re-list `R1-TRAIN`'s files in its own `inputs`, `R2-TASK` dispatches and accepts without error.
  - Also note: `output_fingerprints` (`scripts/compio.py` line 469) only hashes `write_paths` entries where `(workspace / p).is_file()`. If `R1-REPORT` declares a directory like `write_paths: ["research/reports"]`, its generated report file is not fingerprinted at all.
- **Fix & Acceptance:**
  - Make `require_ready_inputs` recursively validate upstream `dependencies` and `after_checkpoints` (with a `visited` set to guard against cycles), and call `require_ready_inputs(store, state, report["task"])` inside `record_checkpoint`.
  - Document clearly in `research-checkpoints.md` that report tasks **must** list the concrete report file path (not just a parent directory) in `write_paths` (and concrete upstream artifacts in `inputs`) if they want bridge-enforced staleness detection on the report itself.
  - Add a unit test in `evals/test_provider_bridge.py` where an upstream dependency of `R1-REPORT` goes stale and blocks `checkpoint` / `R2` dispatch / `R2` acceptance.

### 4. Software-mode `plan/SKILL.md` conflicts with `worker.md`'s `SPECIFICATION_INCOMPLETE` rule
- **Location:**
  - `skills/plan/SKILL.md` line 10
  - `skills/research-engineering-mode/worker.md` line 8
  - `skills/research-engineering-mode/references/task-contract.md` lines 29-40
- **Issue:** `plan/SKILL.md` tells Master to give each task: *stable ID, spec reference, expected output, dependencies, write scope, and exact verification gate* (omitting `resource class` and `reviewer`). Meanwhile `worker.md` instructs every worker: *"Return `SPECIFICATION_INCOMPLETE` if a required input, output, gate, resource class, or reviewer is missing."* A strict worker executing a software plan written per `plan/SKILL.md` will abort with `SPECIFICATION_INCOMPLETE`.
- **Fix & Acceptance:**
  - Either include reviewer and resource class (or default `CPU` for software tasks) in `plan/SKILL.md`, **or** align `worker.md` and `task-contract.md` so software-mode tasks have explicit minimal required fields (e.g., `resource class` defaults to `CPU` if omitted in software mode, and review assignment is explicit).

### 5. Flat-namespace skill collision risk for `spec`, `plan`, `build`
- **Location:** `skills/spec/SKILL.md`, `skills/plan/SKILL.md`, `skills/build/SKILL.md`, `docs/INSTALLATION.md` line 48
- **Issue:** All other 81 Compio skills are prefixed (`research-*`, `principle-*`, `create-*`, `maintain-*`, `customize-*`). Naming the new skills bare `spec`, `plan`, and `build` is fine under Claude Code plugin namespacing (`/compio:plan`), but collides with built-in commands or other installed skills on Antigravity (`~/.agents/skills/<skill-name>/SKILL.md`) and Codex (`$plan`).
- **Fix & Acceptance:**
  - Decide whether to prefix them (e.g., `compio-spec`, `compio-plan`, `compio-build`) for safe cross-platform flat installation, or document the collision caveat explicitly in `docs/INSTALLATION.md`.

### 6. Documentation & handoff sync for the current diff
- **Locations:**
  - `docs/USER_GUIDE.md` section 3 ("User-facing skills"): `spec`, `plan`, `build` are mentioned in section 2 but missing from the section 3 skill tables.
  - `skills/research-engineering-mode/SKILL.md` ("Routed skills"): add `spec`, `plan`, `build` (or their renamed IDs) to the routed skills index so the routing table stays complete.
  - `HANDOFF.md`: currently reflects `3472af8` ("on top of `6553a74`", "37 tests") and does not describe the uncommitted `spec`/`plan`/`build` + `checkpoint` changes (38 tests). Update before handing off or committing.
  - `docs/VERIFICATION_REPORT.md`: update skill/test counts when refreshing the report, or clearly date-stamp the 81 skills / 33 tests snapshot.

---

## P1 — Runtime Security, Reliability & Onboarding Fixes

### 7. README Quick Start deadlocks / stumbles under `claude_master_guard.py`
- **Location:**
  - `README.md` steps 1-4 (lines 11-65)
  - `scripts/compio.py` lines 595-606 (`launch_master`)
  - `scripts/claude_master_guard.py` lines 13-16 (`COORDINATION_FILES`)
  - `skills/research-setup/SKILL.md` lines 11-18
- **Issue:**
  1. Quick Start tells a new user to clone Compio, alias `compio`, run `compio master claude` (step 2), and immediately say *"Use research-setup to initialize this research project"* (step 3) — **before** installing the Claude plugin separately and **before** qualifying any bridge workers (step 4).
  2. `launch_master` for Claude does **not** pass `--plugin-dir <ROOT>`, so Claude Code lacks Compio's skills (`research-setup`, `spec`, `plan`, `build`) and the 12 named agents unless installed separately.
  3. Even with the plugin loaded, `claude_master_guard.py` denies `Glob`, `Grep`, `Bash(ls)`, and writes to `CLAUDE.md`, `AGENTS.md`, and `research/sources/SOURCES.tsv` (none of which are in `COORDINATION_FILES`), so Master cannot perform setup directly and has no qualified bridge worker yet at step 3.
- **Fix & Acceptance:**
  - Pass `--plugin-dir <ROOT>` in `launch_master` when `provider == "claude"` (verify compatibility with the installed Claude CLI version and existing plugin installs).
  - Either allow `research-setup` bootstrap artifacts (`CLAUDE.md`, `AGENTS.md`, `research/sources/SOURCES.tsv`) or explicitly document/sequence Quick Start so either native plugin subagents (`--plugin-dir`) or bridge qualification (step 4) are ready before step 3.
  - Add a unit test checking `launch_master` argv for `--plugin-dir`.

### 8. Gemini Master (`compio master gemini`) lacks read access to Compio's `skills/` and `agents/`
- **Location:** `scripts/compio.py` lines 583-596 (`launch_master`) vs `scripts/provider_bridge.py` lines 242-249
- **Issue:** `launch_master` invokes Gemini as `[obs["binary"], "--prompt-interactive", prompt]` with `cwd = store.project`, and immediately instructs it to read `{ROOT / "skills/research-engineering-mode/SKILL.md"}` and `{ROOT / "agents"}`. Unlike the Gemini worker adapter (which mounts `ROOT / "skills"` via `--add-dir`), Gemini Master does not pass `--add-dir` for `ROOT / "skills"` or `ROOT / "agents"`. In a separate research project workspace, Antigravity's workspace boundary can block Gemini Master from reading those files.
- **Fix & Acceptance:**
  - Pass `--add-dir` for `ROOT / "skills"` and `ROOT / "agents"` (when outside `store.project`) for `provider == "gemini"` in `launch_master`.
  - Also note in docs (or add parity hooks when supported) that only Claude Master currently has a `PreToolUse` coordination guard; Codex and Gemini Masters rely on prompt instructions.

### 9. Claude worker `deny_rules` does not deny `Grep` / `Glob` on `.compio/`
- **Location:** `scripts/provider_bridge.py` lines 164, 182-185
- **Issue:** Claude workers are granted `tools = ["Read", "Glob", "Grep", "Skill", ...]`, while `deny_rules` only adds `Read(/{state_root}/**)`, `Edit(/{state_root}/**)`, `Write(/{state_root}/**)`. If a worker invokes `Grep` with an explicit path inside `.compio/` (such as `.compio/.master-session-*.json`), `Read` deny rules may not block `Grep`.
- **Fix & Acceptance:**
  - Add `Grep` and `Glob` to the denied tool tuple for `state_root`: `for t in ("Read", "Edit", "Write", "Grep", "Glob")`.
  - Add a unit test verifying `Grep` and `Glob` deny rules appear in Claude's `--settings` when `_state_root` is set.

### 10. Task ID permanently locked after a pre-attempt `BLOCKED` dispatch
- **Location:** `scripts/compio.py` lines 421-436 and 486-490 (`dispatch`)
- **Issue:** If `dispatch T1.json` fails before launching any worker (`WORKSPACE_BUSY` or `UNQUALIFIED_OR_CHANGED`), `tasks["T1"]` is persisted with `status="BLOCKED"`, `attempts=[]`, and a fixed `spec_sha256`. Subsequently:
  - Plain `dispatch T1.json` fails (requires `--retry` even though zero attempts ran).
  - If Master edits `T1.json` (e.g., narrows overlapping `write_paths` or adjusts `providers`), `--retry` also fails because `spec_sha256` changed. There is no command to clear or overwrite a `BLOCKED` task that has never executed an attempt.
- **Fix & Acceptance:**
  - When `existing["status"] == "BLOCKED"` and `not existing["attempts"]`, allow re-dispatching `tid` cleanly (updating `task`/`spec_sha256`/`inputs`) without requiring `--retry` or forcing a throwaway task ID.
  - Add a regression test in `evals/test_provider_bridge.py`: dispatch blocked by `WORKSPACE_BUSY` or unqualified provider -> adjust task or qualify provider -> re-dispatch same ID succeeds.

### 11. Symlink created in `write_paths` silently bypasses `output_fingerprints` integrity checks
- **Location:** `scripts/compio.py` lines 361-367 (`check_fingerprints`) and lines 469-471 (`dispatch`)
- **Issue:** If a `candidate-write` worker creates a symlink at a path listed in `write_paths` pointing to a regular file, `(workspace / p).is_file()` evaluates to `True`, so `p` enters `output_paths`. Then `check_fingerprints` sees `path.resolve() != path` and stores `None`. Later, `assert_current` compares `None == None`, passing even if the symlink target's content changes or escapes the workspace.
- **Fix & Acceptance:**
  - Reject symlinks in `output_paths` (fail candidate with e.g. `SYMLINK_OUTPUT_FORBIDDEN` or refuse acceptance if any output path `is_symlink()`).
  - Add a unit test covering a worker creating a symlink in `write_paths`.

### 12. Minor runtime & repo polish
- **`claude_master_guard.py` whitespace handling** (`scripts/claude_master_guard.py` lines 29-38): `command.strip(" \t\n")` (or stripping leading/trailing spaces and a trailing newline only) prevents harmless false denials when Claude emits a command with a trailing space/newline. Keep internal newlines rejected by `LITERAL_COMMAND`.
- **Gemini `--print-timeout 0s`** (`scripts/provider_bridge.py` line 260): When `timeout_s` is `None`, verify whether current `agy` treats `--print-timeout 0s` as unlimited or immediate expiry; if `--print-timeout` is optional in `agy`, omit the flag when `timeout_s is None`.
- **Schema consistency in `status` vs `status --summary`** (`scripts/compio.py` lines 153, 544, 663-675): `Store.read()` initializes `{"master": None, "providers": {}, "tasks": {}}` without `"checkpoints"`, whereas `summarize_status` always emits `"checkpoints": {}`. Include `"checkpoints": {}` in the default/read state for consistency.
- **Stale empty root directories**: Remove the 6 leftover empty top-level directories from the pre-`skills/` layout: `research-engineering-mode/`, `research-how/`, `research-teach/`, `research-technical-writing/`, `research-unslop/`, `research-why/`.

---

## P2 — Architectural Improvements (Next Iteration)

### 13. Reduce always-on skill catalog overhead (84 skills -> ~53 skills)
- **Observation:** Across all 84 `skills/*/SKILL.md` files, YAML frontmatter alone totals **13,933 bytes** (~3.5k tokens), of which **31 skills are internal `principle-*` leaves** that operators never invoke directly. In addition, `skills/research-engineering-mode/SKILL.md` is **15.6 KB** and duplicates links/triggers for all 31 principles, 39 playbooks, and routed skills.
- **Recommendation:** Move the 31 `principle-*` files from top-level `skills/principle-*/SKILL.md` into `skills/research-engineering-mode/principles/` (an empty directory already exists there!) and load them on demand via links from `research-engineering-mode/SKILL.md` and `agents/*.md` (just like playbooks). This cuts top-level skill catalog bloat by ~37% across Claude Code, Codex, and Antigravity with zero loss of guidance.
- **Note:** Update `scripts/compio.py` (`role_prompt`, `guide_path`), `scripts/validate.py`, `agents/*.md` (`skills:` default preloads that currently reference `principle-*`), and `evals/skill-family-coverage.json` as one coordinated migration.

### 14. Clean separation between Core Engineering Engine and CompBio Domain Pack
- **Observation:** `HANDOFF.md` notes that Compio's orchestration fits general software projects, and the current diff adds `spec`/`plan`/`build` with a `software` mode. Yet `plugin.json`, `worker.md`, `task-contract.md` (e.g., mandatory `Biological claim:` line in the dispatch template), and agent descriptions still hard-code computational biology terminology.
- **Recommendation:** Keep the current lightweight `software` mode working now, and plan a cleaner layering later:
  - **Core layer:** Master/worker/reviewer protocol, `compio.py`, `spec`/`plan`/`build`, `code-worker`, `code-reviewer`, `scope-reviewer`, `reproducibility-reviewer`.
  - **CompBio research pack:** `RESEARCH.md` index, immutable source registry, `research-checkpoints`, `biology-reviewer`, `evaluation-reviewer`, `novelty-reviewer`, and research playbooks.

### 15. Improve qualification UX (`compio doctor --qualifications`)
- **Observation:** Project-local `.compio/` registries plus `adapter_digest()` invalidation provide strong safety, but after every edit to `provider_bridge.py` or `gemini_worker_guard.py`, every project's qualifications silently become `UNQUALIFIED_OR_CHANGED` until dispatch fails.
- **Recommendation:** Add a read-only diagnostic flag (e.g., `compio status --probe` or `compio doctor --qualifications`) that reports *why* each recorded qualification is invalid (`VERSION_CHANGED`, `ADAPTER_CHANGED`, `EVIDENCE_CHANGED`, `BINARY_CHANGED`) so the operator knows immediately what needs re-qualification.

---

## Suggested Implementation Order for Codex

1. **Immediate (before committing current diff):** Items **#1**, **#2** (confirm Option A vs B with operator), **#3**, **#4**, **#5** (confirm naming with operator), **#6**.
2. **Next PR (runtime hardening & onboarding):** Items **#7**, **#8**, **#9**, **#10**, **#11**, **#12**.
3. **Follow-up refactor (context & layering):** Items **#13**, **#14**, **#15**.
