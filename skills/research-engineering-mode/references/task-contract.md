# Task contract

## Worker dispatch prompt

For spec-driven implementation, use an existing task ID from the accepted plan. If it is missing, report the gap and skip implementation. Use this kickoff for native dispatch or the bridge's `contract`.

```text
Read <path to accepted plan file> and execute ticket <id> only.
Write Scope: <exact files/dirs>.
Inputs: <exact frozen files/commits/configs>.
Deliverables: <exact output files + required schema>.
Verify & Execution Gate: <quote Verify Command and Execution Gate verbatim>.
Budget & Do Not: <resource/time cap and forbidden shortcuts>.
Guidance: <optional links to relevant skills and playbook sections>.
Stop at the verification gate and return candidate evidence (with real artifact/log paths) to Master.
Report INVALID or INCONCLUSIVE if the execution gate fails.
Never alter inputs, thresholds, or tests to force a green gate or target.
Do not choose the next lever.
```

Include `Scientific Claim:` and `Scientific Target:` verbatim (plus *"A valid negative or inconclusive scientific result satisfies Execution Gate."*) only on scientific, evaluation, or experiment tickets—omit on software tickets and non-scientific infra/tooling tickets.

For bridge tasks, list the task file in `inputs` so the bridge fingerprints it. **A green verify command from the worker is necessary, never sufficient.** Give independent reviewers a **Review Packet** containing the original ticket ID, verbatim contract, `Review Attack Focus`, `Scientific Claim` / `Scientific Target` (when applicable), `git diff`, actual generated artifact/log paths (never worker prose summaries alone), and targeted blast-radius pointers (callers, interfaces, manifests, or configs).

## Routine bounded dispatch

- **When allowed:** Only for operator-authorized, bounded ad-hoc tasks outside `PLAN.md` (e.g., tiny mechanical text/fixture/doc/link fixes, updating documentation, or adding figure reading guides or report clarifications; for pure read-only preflight/audits, use [ad-hoc read-only discovery dispatch](#ad-hoc-read-only-discovery-dispatch)).
- **Hard disqualifiers (MUST use `spec -> plan -> build` or protocol revision instead):** any `T<id>` spec-driven task, editing immutable baseline/reference sources or existing `research/sources/SOURCES.tsv` rows, changing splits/metrics/thresholds/losses/training/eval code, feature/architecture/multi-step code changes, altering locked protocols/configs or public interfaces, changing scientific conclusions/dispositions, multi-wave work, or compute beyond small local `CPU` checks.
- **Compact contract template (strict projection of the full contract; never drop safety fields):**

```text
Execute this operator-authorized routine task only.
Write Scope: <exact files/dirs>.
Inputs: <exact files; for figure/report guides include plotting/eval scripts, EVAL.md/metrics JSON, and Reader & Depth>.
Deliverables: <exact output files or report updates>.
Verify & Execution Gate: <exact check command and pass criteria>.
Budget & Do Not: Resource: CPU; baseline/reference sources immutable; <task-specific prohibitions>.
Guidance: <optional links, e.g. skills/research-technical-writing/SKILL.md>.
Report INVALID or INCONCLUSIVE if the execution gate fails; never alter inputs, thresholds, or tests to force a green check.
Stop at the verification gate and return candidate evidence (with real file/diff/log paths) to Master. Do not self-accept.
```

- **Proportional independent review (mandatory unless operator-approved `NONE`):** mechanical/formatting/link-only doc fixes -> `scope-reviewer` (`routine_review`); report edits explaining metrics, figure axes, or "so what" interpretations -> `evaluation-reviewer` (and `scope-reviewer` / `biology-reviewer` if scope or bio claims are affected) on `complex_review`, verifying claims against source scripts/data; executable script/code edits -> `code-reviewer`; reproducibility-command changes -> `reproducibility-reviewer`. Pure read-only discovery raised in chat uses [ad-hoc read-only discovery dispatch](#ad-hoc-read-only-discovery-dispatch) (no post-edit reviewer needed). Record any operator-approved `NONE` rationale in the accepted plan or `research/decisions/DECISIONS.tsv`—never Master-invented `NONE`.

### Ad-hoc read-only discovery dispatch

- **When allowed:** Any operator-authorized ad-hoc external database/dataset availability check, literature or library/API documentation lookup, local data/code audit, or read-only server/environment probe raised directly in chat. No `SPEC.md` or `PLAN.md` is required, but every lane must still clear all hard disqualifiers above (no `T<id>` gate execution, no compute beyond small local `CPU` non-mutating probes, and no changing locked protocols or scientific dispositions).
- **Mandatory decomposition:** If the request spans `>= 2` independent sources/questions or crosses role permission boundaries, decompose it into `2–4` parallel role-matched lanes before dispatching—never send a multi-part request to one catch-all worker. Keep online lookups (`literature-worker`) separate from offline probes (`code-worker` read-only shell using non-mutating checks only—no package installs, scripts, or mutating/heavy model smokes—plus `data-worker`, `code-explorer`, and `paper-analyst`).
- **`CODEBASE.md` & scope discipline:** For local code discovery lanes, check optional `CODEBASE.md` when present (reconciling its `Indexed @ <short-sha>` stamp against `HEAD` via `git diff --name-only <sha>..HEAD` plus `git status --short` for uncommitted edits when shell/git is available; for shell-less `code-explorer`, supply live `HEAD` and dirty-tree status or have the worker flag freshness as stale/unverified). Define `Inclusion & Stop Rule` by evidence-sufficiency rather than blind file-count caps, and require soft early escalation to Master if scope proves materially broader than assigned.
- **Compact read-only prompt template:**

```text
Execute this operator-authorized read-only discovery lane only.
Lane & Question: <single bounded question this lane answers>.
Source Scope & Tools: <exact local paths (include optional CODEBASE.md, live HEAD SHA, and dirty-tree status when available for local code lanes), URLs, databases, or repos; for literature-worker name approved scientific MCPs/domain skills; offline roles make no external calls>.
Inclusion & Stop Rule: <evidence-sufficiency criteria: stop once the lane question is answered with verified pointers—never use blind file caps or skip invariants/failure modes; record out-of-scope leads in 1 line; escalate early if scope proves materially broader than assigned>.
Expected Evidence: <resolvable pointers (file:line, DOI/PMID/URL, MCP/DB record, command output), versions/limits, contradictions, and unknowns>.
Read-only: no writes, package installs, scripts, or mutating/heavy model smokes (prompt-enforced on native `code-worker`, which retains write tools; use `access: "read-only"` on the bridge). Never alter project files, credentials, or baseline sources. Do not delegate.
```

- **Review boundary:** No post-edit reviewer is needed for pure read-only discovery; Master reconciles cross-lane evidence pointers, contradictions, and unknowns directly (targeted `file:line` spot-checks on key pointers as needed). Ad-hoc discovery never substitutes for ticket verification or independent review of candidate changes/reports. If the operator requests a follow-up written report, inventory, or code change, dispatch one bundled `code-worker` using `Routine bounded dispatch` (or `spec -> plan -> build` if it crosses a hard disqualifier) with proportional independent review.

## Review efficiency, profiles, and bounded revise loop

- **Diff-first, NOT diff-only:** reviewers start from the Review Packet and batch targeted reads in parallel, tracing callers, module boundaries, and silent domain, math, or architectural failure modes outside the diff (including ML/bio invariants in research code).
- **Review model profiles (`assets/model-policy.json`):**
  - `routine_review`: docs, skill prose, simple scope checks, and small mechanical re-verifications (target `4–6` tool steps).
  - `complex_review`: ML/math/tensor/training code, `biology-reviewer`, `evaluation-reviewer`, `reproducibility-reviewer`, and security or architecture changes (target `8–12` tool steps; full blast-radius tracing).
- **Fail-closed budget:** if a reviewer exhausts its turn budget before verifying required evidence, it must return `VERDICT: INCONCLUSIVE` (`REVIEW_BUDGET_EXCEEDED`) listing checked vs unchecked items—never relax standards or emit `PASS`.
- **Bounded code-mediated revise loop:** mechanical fixes within a locked contract and write scope may run up to `<= 2` `REVISE` rounds before escalating; escalate immediately to Master on `BLOCK`, `INCONCLUSIVE`, protocol/architecture/hypothesis issues, or max rounds. Master always owns final acceptance.

## Guidance for subagents

Preload the role's default `skills`. Share project files by path. Link to task-specific guidance so subagents can [read it on demand](../worker.md#find-guidance-during-the-task).

- **Native:** Include the role and worker contract source paths for relative links.
- **Bridge:** Optionally set `guides` with package-relative pointers, such as `skills/research-engineering-mode/playbooks/environment-setup.md#verify-the-runtime`. The bridge supplies the source paths.
- **Scientific MCPs and domain skills:** Before dispatching external research roles (`literature-worker`, `novelty-reviewer`, `biology-reviewer`), check which scientific MCP servers and domain search skills are available in the active host session (Claude Code, Codex, or Antigravity — e.g., Consensus, PubMed, OpenAlex, UniProt, ClinVar) and name the approved ones explicitly in the dispatch prompt. Keep offline code, scope, data, evaluation, and reproducibility roles free of unapproved external calls.

## Required task details

Every executable ticket declares:

- ID, objective, type, owner/profile, write scope, and dependencies.
- Concrete `Inputs` and immutable fingerprints (no unresolved `<placeholder>` paths in ready tickets).
- Concrete `Steps` and `Deliverables` (exact canonical artifact paths and required schema).
- `Budget & Do Not`: resource class (`CPU`, `GPU`, `MIXED`, or `EXTERNAL`), time/token/compute/storage cap, and forbidden shortcuts.
- `Verify Command` and verification tier (`T0`–`T5`), plus `Execution Gate` (`VALID`, `INVALID`, `INCONCLUSIVE`).
- Independent reviewers, review profile, and explicit `Review Attack Focus` naming the cheat vectors or silent failure modes to inspect—or an operator-approved `NONE` with a recorded rationale.
- On scientific/experiment/evaluation tickets only: `Scientific Claim` (with boundary) and `Scientific Target` (`SUPPORTS`, `FALSIFIES`, `INCONCLUSIVE`), evaluated separately from `Execution Gate`.
- Evidence invalidated by a change and decisions the worker may make without the operator.

Verification tiers:

- `T0`: syntax, import, schema, and static checks.
- `T1`: targeted deterministic unit checks.
- `T2`: impacted integration checks.
- `T3`: small end-to-end smoke on representative data.
- `T4`: full relevant software suite at a phase or merge gate.
- `T5`: full accepted scientific protocol.

Do not use `T4` or `T5` as an inner-loop check. A task is not ready when a required field is absent.

Select review by consequence. Use code and scope for material changes, biology for biological interpretation, evaluation for metrics or splits, reproducibility for releases or scientific runs, and novelty review for novelty claims. Routine review can use one targeted check. Review exceptions must respect the locked plan and protocol.


## Provider-independent execution

Keep the same role, task ID, specification, and frozen inputs across provider attempts. Changing an objective, frozen input, gate, or protocol requires a revised task. A model switch changes the specification only when the protocol fixes the model.

Within the active provider, match each task to its `role_defaults` tier in `assets/model-policy.json` (`complex_implementation`, `simple_implementation`, `review`, `routine_review`, or `complex_review`) rather than letting lighter subagents inherit the Master's heavier model/effort. Bridge tasks can pass optional `model_profile` in the task JSON (overridable by explicit `models` or `efforts`), and the Master should verify effective subagent model/effort on quota-sensitive runs.

Use the existing [bridge reference](provider-orchestration.md) for routing, scopes, and retries. Keep scientific claims, evidence, and decisions in the project artifacts.
