# Compio

A provider-agnostic orchestration framework for spec-driven software engineering and computational biology / ML research, shipped as a unified package (`54` skills, `12` agents) with two logical layers:

- **Core Engineering Engine:** general spec-driven engineering (`spec` → `plan` → `build`), Master/worker/reviewer protocol, optional local provider bridge, and code/scope/reproducibility review.
- **CompBio Research Domain Pack:** `RESEARCH.md` project index, immutable source registry, research checkpoints, scientific investigation and domain review skills, and research playbooks.

The Master collaborates with the operator, routes work, challenges assumptions, and accepts evidence. Specialized workers execute bounded tasks; independent reviewers check code, scope, reproducibility, and (in research mode) biology, evaluation, and novelty.

| Layer | Agents | Skill families | Key artifacts |
|---|---|---|---|
| **Core Engineering Engine** (5 agents) | `code-worker`, `code-explorer`, `code-reviewer`, `scope-reviewer`, `reproducibility-reviewer` | `spec-driven-development` (`spec`, `plan`, `build`), control plane & handoff (`research-engineering-mode`, `research-help`, `customize-research-mode`, `handoff`), explanation, design & challenge (except `research-red-team`), core review (`research-code-review`, `research-scope-review`, `research-reproducibility-review`, `research-constraint-review`), verification/TDD, writing | `SPEC.md`, `tasks/plan.md`, `tasks/todo.md`, `HANDOFF.md`, optional `CODEBASE.md` |
| **CompBio Research Domain Pack** (7 agents) | `biology-reviewer`, `data-worker`, `evaluation-reviewer`, `experiment-worker`, `literature-worker`, `novelty-reviewer`, `paper-analyst` | `research-setup`, `scientific-investigation` (13 skills: data/claim/eval audits, paper study, literature, hypothesis, experiment, interpretability, error analysis, metric audit), `research-red-team`, `research-biology-review`, `research-evaluation-review` | `RESEARCH.md`, `research/sources/SOURCES.tsv`, `research/SPEC.md`, `research/PLAN.md`, checkpoints, optional `CODEBASE.md` |

Compio adapts workflows and principles from the original **pstack** project. See the [Compio capability map](docs/COMPIO_CAPABILITY_MAP.md) for how those capabilities were carried forward.

## Quick start

> **Standalone-only mode (default):** Compio currently operates in single-provider standalone mode (native plugin + [handoff](skills/handoff/SKILL.md) across sessions/providers). The optional cross-provider bridge (`scripts/compio.py`) is temporarily soft-locked by default (`CROSS_PROVIDER_DISABLED`); set `COMPIO_ENABLE_BRIDGE=1` to re-enable it for the bridge commands in steps 2, 4, and 6.

### 1. Make `compio` available in your terminal

Clone the Compio repository to any convenient local path. The same committed skills, roles, model policy and runtime are used on every machine. Install Python 3 and sign in to the native CLIs you want to use: Claude Code, Codex, and Antigravity CLI. Use your existing subscriptions and disable paid overage. The local bridge targets macOS and Linux; native Windows is not currently supported, and WSL has not been verified.

```bash
git clone <repository-url> compio
cd compio
python3 scripts/validate.py
```

Cloning transfers the framework, not subscription credentials, CLI installations, machine-specific qualification records, active Master sessions, or research project state. Set up the local CLIs and review/register the relevant qualifications on each machine and project. Do not copy `.compio/` or any local credentials into GitHub.

From the Compio package directory:

```bash
export COMPIO_ROOT="$PWD"
alias compio='python3 "$COMPIO_ROOT/scripts/compio.py"'
```

To keep the command across terminal sessions, add the export (with the absolute package path) and alias to `~/.zshrc`.

> **Single-provider standalone usage (no bridge):** If you want to use Compio on a single provider (for either a research project or an ordinary software project, without the cross-provider bridge), see the `scripts/stage_plugin.py --target claude|gemini|codex` plugin staging commands and standalone project instructions in [docs/INSTALLATION.md](docs/INSTALLATION.md). To update installed plugins in one command from any directory (with optional `--target gemini`, `--target {codex,gemini}`, `--no-pull`, `--dry-run`), run `python3 scripts/update_plugin.py` — see [one-command plugin update](docs/INSTALLATION.md#one-command-plugin-update).

For an existing project, see [upgrading the local registry](docs/INSTALLATION.md#upgrading-the-local-registry).

### 2. Open your target project (optional bridge; requires `COMPIO_ENABLE_BRIDGE=1`)

Move to the **target project** (a general software repo or a research project), not the Compio package directory. For research-specific layout details, see [SETUP_RESEARCH_PROJECT](docs/SETUP_RESEARCH_PROJECT.md). Choose the provider that will be your Master:

```bash
cd /path/to/your-project
compio master claude
# Alternatively: compio master codex or compio master gemini
```

Compio opens the provider's native interactive CLI, grants Master authority, verifies it, and reconstructs the relevant project context. No manual token transfer, task JSON authoring, or separate worker sessions are required from the operator. `compio master claude` loads the local Compio plugin directory (`--plugin-dir`) and session-local coordination guard automatically, `compio master gemini` adds the package's `skills/` and `agents/` via `--add-dir` for skill and role discovery, and other launchers reference the canonical skill file. See the installation guide for native plugin and skill discovery.

### 3. Choose your Quick Start path

- **Software project (`Core Engineering Engine`):** No `RESEARCH.md` or `research-setup` is needed. In the Master session, run:
  1. [spec](skills/spec/SKILL.md) to draft and approve `SPEC.md`.
  2. [plan](skills/plan/SKILL.md) to draft and approve `tasks/plan.md` and `tasks/todo.md`.
  3. [build](skills/build/SKILL.md) to execute the approved task graph with independent review to completion.
- **Research project (`CompBio Research Domain Pack`):** Tell the Master once:

> Use research-setup to initialize this research project.

The Master identifies the codebase configuration (immutable baseline `sources/` + new code, immutable baseline + mutable working code, or mutable handed-over codebase without a frozen baseline), confirms any immutable sources (never registering mutable project code as `B001`), and creates only missing core artifacts (`RESEARCH.md` and `research/sources/SOURCES.tsv`). Then run baseline investigation or `spec` → `plan` → `build` (which stops at each reviewed research checkpoint). Do not repeat setup on an existing project unless something actually needs to change.

- **Optional `CODEBASE.md` (either mode):** For existing, handed-over, or multi-module repos, delegate a `code-worker` to create and incrementally refresh `CODEBASE.md` (`<= 120` lines target, stamped with `Indexed @ <short-sha>`, refreshed via `git diff --name-only <short-sha>..HEAD`, and distinct from `research/ARCH.md`). Omit it on empty greenfield repos.

### 4. Enable cross-provider workers (optional bridge; requires `COMPIO_ENABLE_BRIDGE=1`)

Provider availability and worker qualification are different. The initial live tests used a disposable synthetic project; its qualification records do not automatically authorize a real research project. Before delegating, review the account, effective permissions, approved data scope and evidence for each provider, model and access profile you intend to use. Register the applicable qualification once per project/profile, and renew it only when relevant conditions change. An example, after reviewing suitable qualification evidence for the selected project:

```bash
compio qualify codex --model gpt-6.2-sol --effort medium \
  --access candidate-write --evidence /absolute/path/to/qualification.md --confirm
```

Repeat only for the provider/model/profile combinations you need. Do not reuse synthetic-only evidence as blanket approval for private or real research data, other models, or external services. See [qualification and bridge usage](docs/INSTALLATION.md) for the exact procedure. Keep `.compio/` private and out of version control and shared backups. Until a suitable worker is qualified, the Master can still discuss research and perform permitted targeted checks, but the bridge blocks that worker route.

**One, two, or three providers all work.** Install and qualify only the providers you intend to use; the runtime does not require all three. A single provider can serve as Master and run multiple independent workers; two providers can collaborate and cross-check each other. The Master routes tasks only to approved, available and qualified routes. When alternatives are unavailable, independent same-provider reasoning and deterministic verification remain useful, but do not claim that cross-provider review occurred. If no eligible route can satisfy the task's acceptance criteria, leave the task blocked or incomplete rather than lowering the criteria.

### 5. Research in natural language

Start by describing your objective; you do not need to remember all the skill names or manually select a provider for every task.

| Example request | How Compio helps |
|---|---|
| Explain the model's biological mechanism. | Master explains and consults relevant evidence. |
| Investigate the dataset for leakage. | Master plans and delegates a bounded data investigation. |
| Plan a baseline reproduction. Do not run training yet. | Master establishes the plan and acceptance criteria. |
| Implement the approved change and verify it independently. | Master selects execution and review roles and qualified routes. |
| Challenge my hypothesis and identify alternative explanations. | Master applies the appropriate research and red-team skills. |

The Master plans execution requests and delegates project preflight, implementation, and runs. Workers use native tools and report evidence without delegating recursively. The Master answers focused questions directly and accepts work based on evidence. Scientific integrity and the task's acceptance criteria take precedence over resource savings. See the [user guide](docs/USER_GUIDE.md) for the full workflow and skill catalog.

For spec-driven work, use [spec](skills/spec/SKILL.md), [plan](skills/plan/SKILL.md), and [build](skills/build/SKILL.md) in the Master session. Approve the spec and plan in order. Build runs an approved software plan automatically. Research runs the current round through build, train, eval, and reviewed reporting, then stops for the next decision.

### 6. Switch Master or inspect progress (optional bridge; requires `COMPIO_ENABLE_BRIDGE=1`)

From a normal terminal in the same research project:

```bash
compio master codex --takeover
# Or: compio master claude --takeover
# Or: compio master gemini --takeover

compio status --summary
```

Use `--takeover` to resume or switch when an active Master is already recorded, including after its previous native session has closed. The runtime rotates authority and preserves tasks, results and project state; the new Master does not have to repeat completed tasks or receive a manually copied token. Use `status --summary` for outstanding work and `status` for full task and attempt history. The operator chooses the destination Master; the launcher does not autonomously replace an unavailable provider.

For standalone usage without enabling the cross-provider bridge, use [handoff](skills/handoff/SKILL.md) to reset a long session or switch providers independently (Claude Code, Codex, Antigravity) via `HANDOFF.md` (checked first on pickup and reconciled against live git/disk state; search `handoffs/INDEX.tsv` only for historical context, never reading `handoffs/` archives by default).

## Project and development notes

Install Compio as a standalone plugin in [Claude Code, Codex, or Antigravity](docs/INSTALLATION.md). This checkout's `AGENTS.md` applies the same workflow to Compio development.

Registered baseline and reference sources stay immutable outside generated research artifacts; mutable working or handed-over project code stays editable under accepted task scope (never registered as `B001`). Project evidence, plans, decisions, and experiment contracts live under `research/`.

Run `python3 scripts/validate.py` before packaging or installing a revision.

Version 0.2 introduces an optional local provider bridge for Claude Code, Codex and Antigravity. The standalone skills remain usable. Live synthetic pilot results and remaining verification limits are documented in the [verification report](docs/VERIFICATION_REPORT.md).
