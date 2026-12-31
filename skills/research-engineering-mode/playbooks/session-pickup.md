# Research session pickup

- **Trigger:** Starting a fresh Master session, resetting context, or switching providers on an existing project; complements [pause safely](pause-safely.md) and [handoff](../../handoff/SKILL.md).
- **Roles:** Master (reads `HANDOFF.md`, reconciles state, reports brief); `code-worker` (delegated git/process checks in guarded bridge mode and any repo-map refresh).

1. Start with [handoff](../../handoff/SKILL.md): read `HANDOFF.md` first and reconcile it against live git/disk state. Never read `handoffs/` archive files by default; search `handoffs/INDEX.tsv` only when specific historical context is needed.
2. Check optional `CODEBASE.md` when present (distinct from `research/ARCH.md`): verify its `Indexed @ <short-sha>` stamp against live `HEAD` via `git diff --name-only <sha>..HEAD` plus `git status --short` for uncommitted edits (delegated to `code-worker` when Master shell/git is guarded in bridge mode) before relying on it; delegate refresh or warranted initial creation (existing/handed-over or multi-module repos, not empty greenfield repos) to `code-worker`.
3. Verify live state: in standalone mode run `git status --short`, `git log -n 3 --oneline`, and check running processes, worktrees, branches, and active run manifests/fingerprints; when `.compio/` bridge state is active, run `compio status --summary` and delegate any needed git/process checks to a worker.
4. Open only the `RESEARCH.md`, `SPEC.md`, active `PLAN.md`, recent `DECISIONS.tsv` rows, and last accepted task slices needed for the active resume point — do not dump full files unconditionally.
5. Distinguish accepted, candidate, stale, partial, failed, and unknown work, and reconcile state before resuming or dispatching.
6. Report the current objective, live discrepancies, still-valid evidence, dirty/unaccepted work, blockers, and immediate next action with its verify gate.

- **Failure / abort:** If `HANDOFF.md` disagrees with live git/disk state, trust live reality, pause dispatch, and report the discrepancy first. If `HANDOFF.md` is missing/corrupt or `.compio/` conflicts with live git state, escalate to the operator and inspect only targeted live manifests or `handoffs/INDEX.tsv`.
- **Artifacts:** Reconciled pickup brief (plus refreshed repo map only if delegated and updated).
- **Exit:** `READY_TO_RESUME` | `DISCREPANCY_REPORTED` | `BLOCKED_BY_MISSING_STATE` | `AWAITING_OPERATOR`
