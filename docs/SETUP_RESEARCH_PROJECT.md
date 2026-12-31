# How to set up a research project

Match setup to your codebase configuration so immutable reference sources and mutable project code stay clearly separated.

## 1. Choose your codebase configuration

`RESEARCH.md` records one of three configurations:

- **`immutable_baseline_plus_new_code`:** frozen baseline paper/code in `sources/baseline/` (`B001`) plus new implementation code you write.
- **`immutable_baseline_plus_mutable_code`:** frozen baseline paper/code in `sources/baseline/` (`B001`) plus separate mutable working code (editable under accepted task scope).
- **`mutable_handed_over_no_baseline`:** a mutable handed-over codebase (for example, a colleague's active ML repo) with no frozen paper baseline. Record `NONE` (with rationale) in `RESEARCH.md` and **never** register mutable project code as `B001`; register external reference papers or snapshots separately as they arrive.

## 2. Layout A — Immutable baseline sources

```text
my-project/
├── sources/
│   ├── baseline/
│   │   ├── paper.pdf
│   │   └── code/
│   └── references/
│       └── <paper-id>/
│           ├── paper.pdf
│           └── code/        # if available
└── src/                     # optional separate mutable working code
```

Start a Master at the project root and say:

```text
Set up this repository as a new research project.

The baseline paper and its original code are in `sources/baseline/`.
A separate reference paper and its accompanying code are in
`sources/references/<paper-id>/`.

Treat all registered source materials under `sources/` as read-only.
If separate working code exists under `src/`, keep it distinct as mutable
working code rather than registering it as `B001`.

Register the baseline as `B001` in `research/sources/SOURCES.tsv`.
Register the other paper as a reference source, without assuming that its
method, claims, or code apply to the baseline.

Create only the minimum core project state. Do not analyze, compare,
implement, or run experiments yet.
```

## 3. Layout B — Mutable handed-over codebase (no frozen baseline)

```text
my-project/
├── src/                     # mutable handed-over project code
├── configs/
├── data/
└── sources/
    └── references/          # optional; add external papers as they arrive
```

Start a Master at the project root and say:

```text
Set up this repository as a research project with codebase configuration
`mutable_handed_over_no_baseline`.

Project code under `src/` is mutable handed-over code — do not register or
freeze it as `B001`. Record `NONE` (with rationale) for the immutable
baseline in `RESEARCH.md`. Register any external papers under
`sources/references/` as read-only reference sources.

Create only the minimum core project state. Do not analyze, modify code,
or run experiments yet.
```

## 4. Optional `CODEBASE.md` and thin adapters

- **Optional `CODEBASE.md`:** Do **not** auto-create `CODEBASE.md` during empty greenfield setup. When onboarding an existing, handed-over, or multi-module repo, delegate a `code-worker` to create `CODEBASE.md` from [assets/project-template/CODEBASE.md](../assets/project-template/CODEBASE.md) (`<= 120` lines target, stamped with `Indexed @ <short-sha>`, refreshed incrementally via `git diff --name-only <short-sha>..HEAD`). Keep it distinct from `research/ARCH.md` (which records ML/scientific architecture, dimensions, and representation states).
- **Thin adapters:** `research-setup` configures `AGENTS.md` and `CLAUDE.md` to check `HANDOFF.md` first when resuming prior work (reconciled against live git/disk state; never reading `handoffs/` archives by default), check optional `CODEBASE.md` when present, and read only needed sections of `RESEARCH.md`.
