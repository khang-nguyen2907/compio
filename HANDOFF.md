# Compio handoff

## Resume this checkout

The latest changes are in the working tree on top of `6553a74`. Start Claude Code or Gemini from the same Compio folder and read this file and the current diff. The checkout contains the work. A chat export or a Compio Master takeover is unnecessary for editing the plugin.

## Current changes

- [Master workflow](skills/research-engineering-mode/SKILL.md) separates coordination from execution, plans by scope, dispatches ready independent tasks, and owns review and acceptance.
- [Task contract](skills/research-engineering-mode/references/task-contract.md#worker-dispatch-prompt) provides the spec-driven kickoff. It uses an accepted task ID and quotes its gate verbatim. Default role skills preload. Project files and additional guidance use paths and contextual links.
- [Launcher](scripts/compio.py) supplies canonical role IDs and write-capable roles. The [Claude hook](scripts/claude_master_guard.py) limits direct execution and accepts ordinary quoted evidence for coordination commands.
- [Provider adapter](scripts/provider_bridge.py) gives Gemini read-only access to the package's skill library from a separate research workspace. Earlier bridge qualifications are tied to the adapter fingerprint.

## Verification

`python3 scripts/validate.py`, `python3 -m unittest discover -s evals` (37 tests), and `git diff --check` passed. The latest live test ran in a disposable workspace. Claude Master ran a Codex `code-worker` and a Claude `data-worker` with 27.86 seconds of observed overlap. Gemini `reproducibility-reviewer` returned PASS for both. Master recorded both as ACCEPTED after the quote-handling fix. It did read the two dummy input files before dispatch.

Sanitized evidence is in the temporary file `/private/var/folders/r9/7q9bfy2x5g50slllz24lprrw0000gn/T/compio-master-routing-log-gw_qeu97/verification.json`. The live run finished. No production routes were registered in `foundation-mhc-ii`. The temporary test registry and local credentials are outside the handoff.

## General software projects

The orchestration, task contracts, code workers, and code or scope review also fit ordinary software work. A generic task can use an engineering acceptance gate and `N/A` for biological claims. The current onboarding and main skill still assume a research project index and often an immutable baseline. A lightweight general-engineering entry point would reuse the same dispatch and review machinery with an ordinary project plan.
