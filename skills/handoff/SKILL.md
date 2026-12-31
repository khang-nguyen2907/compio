---
name: handoff
description: Write a compact 3-layer Master handoff snapshot or resume cleanly across sessions and providers (Claude Code, Codex, Antigravity) using plain project files without requiring the bridge.
---

# Handoff

Transfer or reset Master session state cleanly using plain project files and ordinary git/workspace checks.

- **Standalone-first across Claude Code, Codex, and Antigravity:** Requires no cross-provider bridge, no `.compio/` runtime, and no provider-specific chat export.
- **Same workflow everywhere:** Works identically when resetting an overloaded Master context window on the same provider or switching Master to another provider (e.g., Codex -> Gemini or Claude) on quota limits.
- **Software & research modes:** Links to active software files (`SPEC.md`, `tasks/plan.md`, `tasks/todo.md`) or research files (`RESEARCH.md`, `research/SPEC.md`, `research/PLAN.md`, `research/decisions/DECISIONS.tsv`).

## 3-Layer File Layout

1. `HANDOFF.md` (project root, `<= 80 lines`): Rolling self-contained current snapshot. Always overwritten with the latest state so a new Master reads **only one file** to resume immediately. Never duplicate full `SPEC`, `PLAN`, `todo`, or `RESEARCH.md` contents — link to them instead.
2. `handoffs/INDEX.tsv` (created progressively only when archiving the first prior snapshot or session record): Tab-separated index with header:
   `handoff_id	date	provider	mode	git_head	area_tags	summary	next_step	path`
3. `handoffs/<YYYY-MM-DD>-<NN>-<slug>.md`: Append-only archive of prior handoffs and session details. Never read by default on startup; search `handoffs/INDEX.tsv` by `area_tags` or `git_head` only when historical context is needed.

## Mode 1 — Write a Handoff (`handoff` / before ending or switching Master)

1. **Freeze & gather live ground truth.** Stop new dispatches and collect `git branch --show-current`, `git rev-parse --short HEAD`, `git status --short`, and any running background/GPU jobs. Run `compio status --summary` **only** if `.compio/` exists.
2. **Archive progressively (if needed).** If an older `HANDOFF.md` exists (or when preserving a session archive), save it to `handoffs/<YYYY-MM-DD>-<NN>-<slug>.md` (never overwrite an existing archive file) and append one row to `handoffs/INDEX.tsv` (creating the header if new). Keep `handoffs/` uncreated if no archive is needed yet.
3. **Write fresh `HANDOFF.md` (`<= 80 lines`)** using the exact 7-section template below.
4. **Give a 1-line pickup prompt** the operator can paste into Claude Code, Codex, or Antigravity:
   `Use handoff to resume this project from HANDOFF.md.`

### `HANDOFF.md` Template (`<= 80 lines`)

```markdown
# Handoff

## 1. Live State
- **Timestamp:** <YYYY-MM-DD HH:MM TZ>
- **Outgoing Provider:** claude | codex | antigravity
- **Mode:** software | research
- **Git:** `<branch>` @ `<short-sha>`
- **Dirty / Uncommitted:** <none or short file list>
- **Running Background / GPU Jobs:** <none or job ID/command/log>
- **Optional `.compio/` State:** <omit if unused, or summary>

## 2. Current Objective & Active Links
<1-2 sentence objective.>
- **Spec:** `SPEC.md` or `research/SPEC.md`
- **Plan / Todo / Index:** `tasks/plan.md`, `tasks/todo.md`, or `RESEARCH.md`, `research/PLAN.md`
- **Codebase Map (if present):** `CODEBASE.md` *(note `Indexed @ <short-sha>` and whether stale)*
- **Decisions:** `research/decisions/DECISIONS.tsv` (if applicable)

## 3. Done & Verified
- <Completed item — commit hash or exact test/gate evidence>

## 4. In-Progress / Unaccepted / Dirty State
- <Unfinished task, unaccepted candidate, or uncommitted edit; or "None">

## 5. Locked Decisions & Gotchas
- <Recent decision or trap not yet captured in spec/plan; or "None">

## 6. Blockers & Operator Decisions
- <Open question or research checkpoint awaiting approval; or "None">

## 7. Exact Resume Point
1. <Concrete next step>
2. <Concrete next step>
- **Verify:** `<exact verification command>`
- **Bridge Takeover (only if `.compio/` is active):** `compio master <provider> --takeover`
```

## Mode 2 — Resume / Pickup (`handoff resume` / starting a new Master session)

1. **Read `HANDOFF.md` first.** Do **not** read `handoffs/` archive files by default.
2. **Reconcile with live reality.** For standalone sessions, run `git status --short`, `git log -n 3 --oneline`, and check running processes. For guarded bridge sessions (when `.compio/` is active), run `compio status --summary` and delegate any needed git or process checks to a worker. **If `HANDOFF.md` disagrees with live git/disk state, trust live reality and report the discrepancy before acting.**
3. **Open only what is needed.** If `CODEBASE.md` is present, check its `Indexed @ <short-sha>` header via `git diff --name-only <short-sha>..HEAD` (directly in standalone mode, or delegated to `code-worker` when a Master guard restricts shell/git); delegate any map refresh to `code-worker`. Read only the linked spec, plan, todo, or research sections required for `Exact Resume Point`. Search `handoffs/INDEX.tsv` by `area_tags` or `git_head` only if a specific historical decision or prior failure needs lookup, then read only the matching archive file.
4. **Report a concise 5-line pickup summary** and proceed per operator instruction:
   - **Current state:** branch, `HEAD`, mode, and any discrepancy vs `HANDOFF.md`
   - **Still valid:** verified completed work and active objective
   - **Dirty / unaccepted:** uncommitted edits, in-progress tasks, or unaccepted candidates
   - **Blockers:** open operator decisions or checkpoints
   - **Exact next action:** the immediate next step and verification gate
