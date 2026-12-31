# Research session pickup

1. Start with [handoff](../../handoff/SKILL.md): read `HANDOFF.md` first and reconcile it against live git/disk state. Never read `handoffs/` archive files by default; search `handoffs/INDEX.tsv` only when specific historical context is needed.
2. Check optional `CODEBASE.md` when present (distinct from `research/ARCH.md`): verify its `Indexed @ <short-sha>` stamp against live `HEAD` via `git diff --name-only <sha>..HEAD` plus `git status --short` for uncommitted edits (delegated to `code-worker` when Master shell/git is guarded in bridge mode) before relying on it; delegate incremental refresh (or initial creation when warranted for existing/handed-over or multi-module repos, not empty greenfield repos) to `code-worker`. Open only the `RESEARCH.md`, `SPEC.md`, active `PLAN.md`, recent `DECISIONS.tsv` rows, and last accepted task slices needed for the active resume point—do not dump full files unconditionally.
3. Verify live state: in standalone mode run `git status --short`, `git log -n 3 --oneline`, and check running processes, worktrees, or branches (plus run manifests and output fingerprints relevant to the active resume point); when `.compio/` bridge state is active, run `compio status --summary` and delegate any needed git/process checks to a worker.
4. Distinguish accepted, candidate, stale, partial, failed, and unknown work.
5. Reconcile state before resuming or dispatching; if `HANDOFF.md` disagrees with live git/disk state, trust live reality and report the discrepancy first.
6. State the current objective, next ready tasks, blockers, and evidence that remains valid.

