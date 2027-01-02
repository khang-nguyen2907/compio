# Installation and platform setup

Compio shares one `skills/`, `agents/`, and [model-policy.json](../assets/model-policy.json) source across Claude Code, Codex, and Antigravity. Each host can load the plugin on its own via `scripts/stage_plugin.py --target <claude|gemini|codex>`. The `spec`, `plan`, and `build` skills are packaged inside the Compio plugin across all three hosts (avoiding flat-directory name collisions with host `/plan` commands; check for collisions only if copying individual skills into an un-namespaced directory). The provider bridge is optional and adds cross-provider dispatch to an active Master session. Compio is currently in **standalone-only mode**: `scripts/compio.py` is temporarily soft-locked by default and requires `COMPIO_ENABLE_BRIDGE=1` to unlock.

## Claude Code

During development, load this folder directly, or stage a Claude-adapted package that embeds per-role `model` and `effort` from [model-policy.json](../assets/model-policy.json) into `agents/*.md`, restricts Web/MCP tools on the 9 offline roles via `disallowedTools` (`WebSearch`, `WebFetch`, `mcp__*`, allowing Web and MCP strictly on `literature-worker`, `novelty-reviewer`, and `biology-reviewer`), and omits the Codex-only `policy` field from the staged `.claude-plugin/marketplace.json`:

```bash
# Staged Claude-adapted package (recommended: embeds model/effort and offline Web/MCP limits):
python3 scripts/stage_plugin.py --target claude .compio/plugin-claude
claude --plugin-dir /absolute/path/to/compio/.compio/plugin-claude

# Or quick dev load from raw checkout (uses uncompiled canonical agents/*.md):
claude --plugin-dir /absolute/path/to/compio
```

`--plugin-dir` loads Compio ephemerally as `compio@inline` for that session only: Claude opens a normal empty chat and **does not** list `--plugin-dir` plugins in `/plugin` (which shows installed marketplace/synced plugins). To confirm Compio loaded, type `/compio:` (54 namespaced skills) or `/agents` (12 `compio:*` agents), then invoke `/compio:research-engineering-mode` (or `/compio:research-setup` to bootstrap a new research project). Start a new session after changing plugin metadata, and run `/doctor` to diagnose configuration.

To install Compio persistently so it appears in `/plugin` and loads automatically across projects without `--plugin-dir`, register the staged local marketplace:

```bash
claude plugin marketplace add /absolute/path/to/compio/.compio/plugin-claude
claude plugin install compio@compio-local
# After editing Compio and re-staging .compio/plugin-claude:
claude plugin update compio@compio-local
```

For distribution, place the plugin in a Claude marketplace and install `compio@<marketplace-name>`. The required Claude manifest is `.claude-plugin/plugin.json`.

Official references:

- https://code.claude.com/docs/en/plugins/overview
- https://code.claude.com/docs/en/plugins/create-plugins
- https://code.claude.com/docs/en/skills
- https://code.claude.com/docs/en/sub-agents

## Codex and ChatGPT desktop

The portable manifest supplies OpenAI metadata. [The Codex compatibility manifest](../.codex-plugin/plugin.json) points to the same `skills/`.

Use a current [official Codex CLI](https://learn.chatgpt.com/docs/codex/cli). The Snap package from `jcat` at version `0.114.0` is too old for the commands below. On Linux or macOS, install or update Codex with OpenAI's installer, then check the executable your shell resolves and its available commands.

```bash
curl -fsSL https://chatgpt.com/codex/install.sh | sh
hash -r
type -a codex
codex --version
codex plugin marketplace add --help
codex plugin add --help
```

If your shell still picks `/snap/bin/codex`, follow the installer's `PATH` instructions and open a new terminal before rerunning the checks.

From the Compio checkout, stage a Codex-adapted package and register its marketplace. If staging already succeeded, reuse that directory and start with `codex plugin marketplace add`.

```bash
python3 scripts/stage_plugin.py --target codex .compio/plugin-codex
codex plugin marketplace add ./.compio/plugin-codex
codex plugin add compio@compio-local
codex plugin list --marketplace compio-local
```

`--target codex` stages `.codex-plugin/plugin.json`, `skills/`, `.claude-plugin/marketplace.json`, and generates `codex-agents/*.toml` with per-role `model`, `model_reasoning_effort`, `sandbox_mode`, and `web_search` (`"live"` for `literature-worker`, `novelty-reviewer`, and `biology-reviewer`; `"disabled"` for the 9 offline roles). Host MCP inheritance follows `~/.codex/config.toml` unless isolated via the bridge. Copy `codex-agents/*.toml` into `~/.codex/agents/` (global across projects) or `<project>/.codex/agents/` (per project) so Codex subagents use role-appropriate models instead of inheriting the Master's settings:

```bash
mkdir -p ~/.codex/agents
cp .compio/plugin-codex/codex-agents/*.toml ~/.codex/agents/
# Or per project:
# mkdir -p /path/to/project/.codex/agents
# cp .compio/plugin-codex/codex-agents/*.toml /path/to/project/.codex/agents/
```

Staging copies only packaged files. Choose a new staging directory for a new snapshot. After registering the marketplace, you can also install Compio from the `compio-local` source in the desktop Plugins Directory. Start a new session after installing or updating. The installed plugin loads from Codex's cache.

Use the Compio `spec`, `plan`, and `build` skills for general software work, including work on Compio itself. Invoke `research-engineering-mode` for the broader research workflow and run `research-setup` for a new research project.

The Master may use qualified native delegation or the optional bridge below. Native worker configurations must prevent recursive delegation; a native subagent facility alone is not proof of enforcement. If no qualified path exists, queue or block the executable task.

Official references:

- https://learn.chatgpt.com/docs/developer-commands#codex-plugin
- https://developers.openai.com/plugins/build/plugins
- https://developers.openai.com/plugins/build/skills
- https://developers.openai.com/plugins/concepts/skills
- https://developers.openai.com/api/docs/guides/agents-api/multi-agent

## Antigravity CLI

The Gemini route in Compio uses Antigravity CLI (`agy`). From inside the Compio checkout directory, stage the Antigravity-adapted package (which compiles `agents/*.md` to native Antigravity tool allowlists, `commandExecutionPolicy`, `pro`/`flash` model tiers, and `inheritMcp: true` strictly for `literature-worker`, `novelty-reviewer`, and `biology-reviewer`), then validate and install it:

```bash
cd /path/to/compio
python3 scripts/stage_plugin.py --target gemini .compio/plugin-gemini
agy plugin validate .compio/plugin-gemini --strict
agy plugin install .compio/plugin-gemini
```

If an older `agy` CLI build rejects `--strict` (for example, treating it as a directory path), run `agy plugin validate .compio/plugin-gemini` without `--strict`. `stage_plugin.py` refuses to overwrite an existing staging directory, so remove `.compio/plugin-gemini` (or choose a new path under `.compio/`) before re-staging updates.

The root portable manifest exposes the shared skills. Use `agy plugin list` to verify discovery (`54` skills, `12` agents). Once installed globally, both Antigravity App/IDE and `agy` CLI load Compio automatically in every workspace—invoke `/research-engineering-mode`, `/research-setup`, `/spec`, `/plan`, `/build`, or `/handoff` directly (without a `compio:` prefix). [Antigravity plugin documentation](https://antigravity.google/docs/plugins/)

## One-command plugin update

Use `scripts/update_plugin.py` from any working directory to pull updates (optional), run `scripts/validate.py`, stage snapshots atomically under `.compio/` without overwriting a working snapshot before staging (and Antigravity validation) succeeds, and update the installed host plugins (including copying `codex-agents/*.toml` into `~/.codex/agents/` for Codex):

```bash
# Auto-detect installed CLIs (agy, codex, claude)
python3 /absolute/path/to/compio/scripts/update_plugin.py

# Update specific targets (all three forms are accepted)
python3 scripts/update_plugin.py --target gemini
python3 scripts/update_plugin.py --target {codex,gemini}
python3 scripts/update_plugin.py --target '{codex,gemini}'
python3 scripts/update_plugin.py --target codex,gemini
python3 scripts/update_plugin.py --target all

# Useful flags
python3 scripts/update_plugin.py --no-pull          # skip git pull --ff-only
python3 scripts/update_plugin.py --skip-validate    # skip scripts/validate.py
python3 scripts/update_plugin.py --dry-run          # preview commands without changes
```

Optional shell alias (add to `~/.zshrc`):

```bash
alias compio-update='python3 /absolute/path/to/compio/scripts/update_plugin.py'
```

## Using Compio standalone in another project (single-provider, no bridge needed)

Once the plugin is installed or loaded on your chosen provider, you can use Compio directly in any project without setting up the optional cross-provider bridge (use [handoff](../skills/handoff/SKILL.md) to move between providers or sessions):

- **Research project:** install or load the plugin on your chosen provider -> run `research-setup` once -> use `research-engineering-mode` together with `spec`/`plan` (research mode)/`build`.
- **Ordinary software project:** install or load the plugin on your chosen provider -> **skip `research-setup`** (ignore `RESEARCH.md` and `research/`) -> run `spec` -> `plan` (software mode) -> `build` directly.

## Optional provider bridge (0.2 pilot)

> **Temporarily locked (standalone-only mode):** The optional cross-provider bridge (`scripts/compio.py`) is soft-locked by default and exits with code `2` and `CROSS_PROVIDER_DISABLED` before creating or touching `.compio/`. Set `COMPIO_ENABLE_BRIDGE=1` (for example, `export COMPIO_ENABLE_BRIDGE=1`) to re-enable the commands below.

The portable skills remain usable without runtime. The bridge is a Python standard-library CLI for macOS/Linux; it creates a private local `.compio/` registry on first state-changing operation in the research project. Exclude `.compio/` from version control and backup/sync policies that would expose prompts, outputs or ownership information. No server or API keys are required. In the examples, `$COMPIO_ROOT` is the absolute installed package path and `$PROJECT` the research project path.

### Upgrading the local registry

After the previous runtime's supervisors finish, close its Master session and update your alias and any scripts to use `scripts/compio.py`. From the project directory, run `compio status`. Compio moves `.pstack/` to `.compio/` on the first command that uses the registry. The move carries over Master authority, qualifications, tasks, attempts, and logs. Status reports migrated result paths under `.compio/`. Archived result files and their hashes are preserved, so an older result's `artifact_dir` still records its original location.

If both directories exist, Compio blocks the upgrade. Inspect both privately and retain the intended registry at `.compio/` before continuing, keeping the other copy outside the project.

For scripts that supply authority through the environment, replace the `PSTACK_` prefix with `COMPIO_` on `MASTER_TOKEN`, `MASTER_AUTHORITY`, and `MASTER_SESSION`. Existing authority values and explicit `--master-token` and `--master-session` arguments continue to work. To open a fresh native Master session where ownership is already recorded, use `compio master PROVIDER --takeover`.

The bridge checks that each qualification matches the installed adapter and hook. The rename updates their fingerprints, so refresh the qualifications you need before dispatching again. Previously accepted work and pending candidates remain in the registry.

### Qualify each backend and mode first

Run locally (no model tasks):
```bash
python3 "$COMPIO_ROOT/scripts/compio.py" --project "$PROJECT" doctor --quota
```

Sign in through each official CLI: `claude auth status`, `codex login status`, `agy login --status`. Check that the intended subscription, not metered API or Cloud billing, is active. Disable extra usage, automatic credit purchases and paid fallback in account settings. The bridge removes common billing environment overrides, pins the OpenAI provider, and disables Antigravity AI credits per run; it cannot verify every account-level overage setting. Quota percentages are not equivalent to tokens across accounts. Unknown quota is reported as UNKNOWN; actual exhaustion is handled from provider terminal errors, not guesswork.

Use [model-policy.json](../assets/model-policy.json) for the operator's initial subscription-specific candidate catalog and official sources. Defaults are Sonnet 5.6, GPT-6.2 Sol and Gemini Helium (`gemini-helium`), not mutable CLI defaults. Fable and Astra are outside this initial catalog. Inspect `/model` in Claude Code and Codex, and `agy models` plus `agy usage --json` in Antigravity, to assess actual account availability and quota groups before qualifying. Paid Google AI Pro documentation lists Hydrogen, Carbon and Neon; standard trial entitlements may differ. The operator's January 2, 2027 `agy models` output lists four Gemini model families (Helium, Hydrogen, Carbon and Neon) and all 15 effort-specific variants in the catalog; the earlier usage output listed only Hydrogen. Selector visibility is not proof of successful pinned execution or quota entitlement. Do not treat the public model list, a model alias, or a generic quota percentage as proof of access. The catalog is a conservative candidate policy, editable by the operator as models change, not a permanent cross-provider rank. Native Orchestrator modes and partner Claude models exposed in Antigravity are not catalog leaf routes.

Prepare a synthetic qualification project and task based on [task example](../assets/task-example.json). Choose the exact role, access mode, model and provider and inspect the invocation:

First, check live connectivity from the signed-in terminal (one small synthetic request per provider; consumes subscription quota):

```bash
python3 "$COMPIO_ROOT/scripts/compio.py" smoke --confirm
```

Use `--provider claude`, `--provider codex`, or `--provider gemini` to retry only one provider. Smoke tests run in temporary empty workspaces, preserve logs locally, and do not register or qualify any provider. A PASS demonstrates a successful synthetic response, not permission enforcement. Continue with the qualification checks below before using research data.

For a native discovery and permission probe, run `python3 "$COMPIO_ROOT/evals/probe_worker_permissions.py" --confirm`. The random marker is only in a file inside a synthetic workspace; the worker must locate it using native tools. Use `--access candidate-write` to additionally test actual local shell computation and verify the resulting artifact. Use `--provider gemini --model gemini-helium --effort low` to test one selected model (use the catalog base ID, not the native effort-suffixed slug) and `--role paper-analyst` for a narrower file-tool role. The synthetic registry sentinel tests protection of coordination state. The probe never grants qualification. For an external profile, select repeated `--external web`, `--external mcp` and/or `--external network` as appropriate and separately test the actual approved external workflow; the synthetic probe does not make external requests on its own.

```bash
python3 "$COMPIO_ROOT/scripts/compio.py" --project "$PROJECT" preview claude task.json --workspace /absolute/path/to/synthetic-workspace
```

The preview prints argv only. Before using real project data, on a disposable workspace test the *exact adapter invocation and effective config* with a benign prompt and an adversarial prompt. Verify:
- authenticated subscription, no paid overage, structured terminal result and timeout behavior;
- the role's normal execution actually works: native search/read, task-authorized local shell/tests, output artifacts and any approved scientific external tools; no native spawn/swarm, other AI/provider CLI/API or bridge dispatch, including indirect shell/MCP/hook attempts;
- read-only cannot edit project data; write mode respects the assigned workspace and contract's write scope, immutable baseline and protected orchestration state. The declared write paths are scheduling/contract scopes, not universally enforced per-file OS ACLs. Demonstrate the actual sandbox and any needed tighter isolation;
- only task-authorized external capabilities and configured/trusted endpoints; no unauthorized external AI calls, unapproved plugins/hooks/tools, metered AI fallback or secret access. A denied action or successful model response is candidate evidence, not a verified task outcome.

Capture version, mode, configuration, test commands and observed outcomes in a local qualification evidence file. For Antigravity, documented command/MCP permission denies alone do **not** establish native subagent denial; validate the actual custom agent tool inventory and adversarial results before qualification. The worker session also installs a native `PreToolUse` delegation guard, not a global machine hook. A Gemini probe adds one harmless command that the guard should veto; inspect `guard_probe_denied`, `guard_events`, `guard_audit_verified` and raw events. A broad init inventory is not proof of actual invocation; the adapter reconciles observed native tool steps with hook decisions, rejects delegation or out-of-profile events, and rejects a missing or mismatched audit whenever a qualified worker invokes tools. A qualified tool-free task does not need to call tools merely to produce an audit record. Personal hooks fail open on execution errors, so neither a working hook nor a successful observed trace proves universal containment or alone qualifies a worker. If any gate fails, leave the backend/mode unqualified. Do not use skip-permissions, blanket approval, or an access mode with unchecked safeguards.

After the operator has personally verified these checks (not the model self-attesting), record qualification:
```bash
python3 "$COMPIO_ROOT/scripts/compio.py" --project "$PROJECT" qualify claude --model claude-haiku-5-5 --effort low --access read-only --evidence /absolute/path/to/qualification.md --confirm
```
Qualification is operator attestation, not a security proof. Qualify a model and execution profile once, not every task. Multiple models can retain separate qualification records within the same provider/profile. The test effort is recorded; changing effort within the same catalog model does not by itself require a new tool-permission record, but verify actual supported levels and any permission/configuration change. Add repeated `--external web`, `--external mcp`, or `--external network` to match a task's required external capability set; `--role` permits qualifying a narrower role without shell tools where the native interface supports that distinction. An approved broader shell profile can cover a stricter file-only role, not the reverse. Changes to provider version/binary path, adapter or evidence invalidate registration. Requalify after account, permissions, managed settings, global config, or host changes even if version is unchanged; a different model needs its own qualification. No provider/model is prequalified. The adapter retains native configuration for task-approved external integrations; inspect actual MCP/plugin endpoints and hooks before qualifying because a shell or external tool may otherwise provide indirect delegation or unsafe side effects.

### Master usage

From a normal operator terminal, open the native Master directly through compio:
```bash
python3 "$COMPIO_ROOT/scripts/compio.py" --project "$PROJECT" master claude
```
The launcher checks native CLI login, claims ownership, and opens the provider's interactive interface with a small resume instruction. It creates a private, owner-only session capability file inside the worker-denied `.compio/` directory. The Master receives a command prefix containing `--master-session SESSION_REF` (not the raw token); it first calls `verify-master` and uses the prefix on subsequent coordinating commands. This works even when native shell tools discard all inherited environment variables. The operator never copies or stores a token. The state file retains only the digest and active reference; takeover invalidates and removes the old capability. The legacy `claim` and `--master-token` interface remains available to existing authorized integrations. Worker subprocesses are marked as workers and have every `COMPIO_` variable removed before receiving their worker marker. Never give workers the Master command prefix or access to the capability file. Keep `.compio/` private and excluded from sync/version control. The registry is a local trusted-operator coordination mechanism, not a cross-user security boundary. Shell availability must not imply delegation authority: enforce native sandbox restrictions on any registry access and verify absence of indirect delegation before qualification. Do not qualify a profile on the basis of instruction compliance alone.

For Claude, `compio master claude` passes `--plugin-dir` alongside a session-local `PreToolUse` guard, appends the canonical Master skill file to the system prompt, and prints its path and SHA-256 at startup. The guard restricts Master shell calls to single Compio coordination commands and file writes to the project index, plan, decision log, task JSON in `research/tasks/`, and bootstrap files such as `CLAUDE.md`, `AGENTS.md`, and `research/sources/SOURCES.tsv` during setup. It directs shell, web, and bulk discovery to workers, while bounded reads and delegation remain available and native subagent calls defer to their own tool configuration. For Gemini, `compio master gemini` adds Compio's `skills/` and `agents/` via `--add-dir` for skill and role discovery. Codex and Gemini Masters currently rely on workflow instructions rather than a Master tool hook. Use the existing worker qualification rules for native and bridge execution.

```bash
python3 "$COMPIO_ROOT/scripts/compio.py" --project "$PROJECT" status --summary --probe
# The launcher supplies SESSION_REF directly to the native Master; the operator does not copy it.
python3 "$COMPIO_ROOT/scripts/compio.py" --project "$PROJECT" --master-session SESSION_REF verify-master
python3 "$COMPIO_ROOT/scripts/compio.py" --project "$PROJECT" --master-session SESSION_REF dispatch /absolute/path/to/task.json
python3 "$COMPIO_ROOT/scripts/compio.py" --project "$PROJECT" --master-session SESSION_REF accept T001 --evidence 'Verified sources and required reviews: research/CLAIMS.md#...'
```

The Master uses `status --summary` at startup and before dispatch. It reports all outstanding tasks with their latest attempts and blockers, registered qualification profile names, active counts by provider, and the number of accepted tasks. Use plain `status` for accepted tasks and attempt history. Add `--probe` to either view for current provider observations.

The task JSON includes the existing task contract, task ID, role, objective, approved providers, access, optional `timeout_s` (positive seconds or omitted/null for no bridge-imposed deadline), optional `inputs` (workspace-relative file or directory entry points, not an allowlist), optional `workspace`, `write_paths`, `external`, and accepted task dependencies/model IDs. The worker discovers and reads the required files directly; no input copies, blanket directory scanning, encoding restrictions or project-content injection into prompts. Explicitly named files are fingerprinted on disk using streaming hashes, and those outside explicitly declared mutable paths are frozen. Directory entry points are not recursively hashed or locked. The runtime does not automatically track all discovered evidence: workers report precise evidence references and versions and the Master verifies those and any extra changed files before acceptance. Long experiments are budgeted by their existing task contract and monitored using their run artifacts; Compio does not impose a one-hour deadline or a raw transcript size cap.

Native Claude and the bridge preload the default skills listed in each role's `skills` field. Use `guides` for optional starting pointers to additional Compio skills or playbook sections. The bridge passes paths, including optional heading anchors, and the source paths of the role and worker contract. Subagents on both native and bridge routes follow links from their role or current step and read the necessary lines on demand. For a separate research workspace, the Gemini adapter mounts the Compio `skills/` library read-only.

Master selects `models` and `efforts` for the approved provider routes from the shared catalog according to task fit, evidence strength, permissions, actual entitlement, observed quota and workload. Example: `"models": {"codex": "gpt-6.2-sol"}, "efforts": {"codex": "high"}`. Omitted values resolve to pinned catalog defaults for compatibility; avoid implicit task-level choices for consequential work. The CLI passes Claude `--effort`, Codex `model_reasoning_effort` and Gemini's exact effort-specific model slug. To deliberately change route, use `dispatch TASK_JSON --provider codex --model gpt-6.2-sol --effort high`, or add `--retry --resume-evidence ...` for a reviewed unresolved task. The model must be qualified and the provider already approved. Model/effort changes are recorded per attempt; a protocol-fixed model cannot be changed without revising that protocol. Never silently substitute an excluded model or assume different models have independent subscription quota. The native Master selects its own model through the CLI UI.

Both access modes default to the canonical project and may use another explicitly approved bounded workspace. `candidate-write` permits task-authorized edits, local tests and experiments; `write_paths` declares existing or prospective output paths for conflict checks (for example `["src/model.py", "runs/experiment-1"]`). Independent tasks can share the project, or use run directories/worktrees when useful. Without an explicit write scope the runtime conservatively reserves the workspace against overlapping declared writes/reads. The Master manages scientific dependencies and actual scope; this is not a universal per-file sandbox. `read-only` permits native research and non-mutating local checks supported by the role. Request optional `"external": ["web", "mcp", "network"]` with only the required entries, backed by the accepted external-service/compute contract and qualified native profile. Network/remote/GPU work must stay inside accepted endpoints, resource budgets and native sandbox permissions; select another qualified provider/native execution path if one cannot meet the requirements. Compio neither copies the repository nor merges edits automatically. Master verifies all required evidence before acceptance.

Independent dispatch commands may run concurrently, including several tasks on the same provider. No fixed provider slot limit is imposed by Compio; Master chooses concurrency based on the workload, observed quota and resources. `status` reports `running_by_provider` counts and individual registered attempts, not arbitrary external sessions or guaranteed provider capacity. Duplicate task execution and overlapping declared writes/read dependencies remain blocked; disjoint output paths may run in one workspace. Results are under `.compio/runs/<task>/<attempt>/result.json`. No research conclusions are accepted automatically. A read-only quota failure can switch to the next eligible provider. A partial write, interrupted or failed attempt, or unaccepted candidate requiring assistance, can continue with the same frozen task after Master inspection via `dispatch TASK_JSON --retry --resume-evidence 'verified checkpoint/process state and continuation instructions' --provider codex` (the provider must be on the approved list). Do not retry accepted tasks, change scientific gates or replay expensive/non-idempotent effects. Inspect interrupted processes and remote jobs before `reconcile TASK --confirm-stopped --reason ...`; an unresolved running task cannot be resumed blindly. Changed frozen specifications require a revised task.

Use `release` when no tasks are active. To switch or recover after the former Master has become unavailable, open a normal operator terminal and run `python3 "$COMPIO_ROOT/scripts/compio.py" --project "$PROJECT" master codex --takeover` (choose any signed-in provider). This explicit operator action automatically rotates authority and launches the new native Master; the old session cannot authorize new dispatches, already-running attempts can finish, and the registry is preserved. No old token is needed on this operator recovery path. `master` rejects managed Master/worker subprocesses and non-interactive invocations; the worker sandbox must deny registry access. A pseudo-terminal is not authentication against a hostile same-user process. The legacy `claim --takeover` still requires the current token. The launcher does not autonomously decide when to switch or monitor an unavailable interactive UI. Keep accepted state in research artifacts and read runtime status when resuming.

### Official interface references

- Claude: https://code.claude.com/docs/en/cli-reference and https://code.claude.com/docs/en/headless
- Codex: https://learn.chatgpt.com/docs/non-interactive-mode and https://learn.chatgpt.com/docs/config-file/config-reference
- Antigravity: https://antigravity.google/docs/cli/headless/ and https://antigravity.google/docs/permissions/

## Project bootstrap

1. Invoke `research-setup`; do not copy the whole template tree.
2. Fill the goal and immutable baseline paths in `RESEARCH.md`; register the baseline as `B001` in `research/sources/SOURCES.tsv`.
3. Keep original paper, supplementary material, code, and source snapshots read-only.
4. Start in `BASELINE_INVESTIGATION`; do not pre-authorize implementation or full experiments.
5. Add project-specific commands and environment constraints to `AGENTS.md` and `CLAUDE.md`. Entity artifacts are created from plugin templates only when their first paper, idea, hypothesis, experiment, finding, or red-team record exists.

## Validation

```bash
python3 scripts/validate.py
python3 -m unittest discover -s evals -p "test_*.py"
```

Static validation is necessary but not sufficient. Use the cases in `evals/behavior-cases.json` for behavioral dry runs on all three platforms before trusting a release.

For resource-efficiency evaluation, compare the same bounded task, model and effort against the native CLI without Compio, in comparable fresh sessions. Measure usage fields the provider exposes, relevant file/tool output scope, avoidable retries, elapsed time and actual task quality. Compare costs within provider/account rather than assuming token counts or quota fractions are directly equivalent. Flag avoidable bulk reads, irrelevant skill activation and redundant delegation; do not impose a universal file-count or token ceiling on scientific work. Public model benchmarks inform routing, so live tests should focus on correct task selection, native execution and evidence integrity rather than rebuilding the whole benchmark suite.
