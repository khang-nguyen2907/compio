# Codebase Map

- **Indexed @ `<short-sha>`** (`<YYYY-MM-DD>`) — Target `<= 120` lines when populated.
- **Refresh:** Run `git diff --name-only <short-sha>..HEAD` (plus `git status --short` for uncommitted edits) before trusting this map; update only changed sections and bump `<short-sha>` via a delegated `code-worker`.
- **Boundary:** Optional, on-demand repository navigation index. Do **not** auto-create on empty greenfield repos. Distinct from `research/ARCH.md` (which records ML/scientific architecture, dimensions, and representation states); link instead of duplicating.

## Scope & Mode

- **Mode:** `software` | `research`
- **Codebase configuration:** `<software repo | research: immutable baseline sources/ + new code | research: immutable baseline + mutable working code | research: mutable handed-over codebase without frozen baseline>`
- **Immutable paths:** `<none | registered baseline/reference paths in research/sources/SOURCES.tsv, e.g., B001>`
- **Mutable code paths:** `<src/, scripts/, tests/, etc.>`

## Directory Topology

- `<path/>` — <one-line responsibility>
- `<path/>` — <one-line responsibility>

## Entrypoints & Run/Test Commands

- **Primary entrypoint(s):** `<CLI, script, package, or train/eval runner>`
- **Targeted check / unit test:** `<command>`
- **Full suite / smoke check:** `<command>`
- **Environment / runtime:** `<venv, conda, uv, container, GPU note>`

## Core Modules & Boundaries

| Module / Path | Responsibility | Key Interfaces / Contracts |
|---|---|---|
| `<path>` | <what it owns> | <public functions, CLI flags, schemas, invariants> |

## Data/Config/Artifact Paths

- **Configs:** `<paths and precedence>`
- **Inputs / data / snapshots:** `<paths; note read-only vs writable>`
- **Generated outputs / logs / checkpoints:** `<paths; note gitignored/scratch locations>`

## Known Gotchas

- <Non-obvious coupling, import/path quirk, seed/cache trap, or fragile contract — or `None recorded.`>
