#!/usr/bin/env python3
"""Deterministic, dependency-free validation for Compio."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ERRORS: list[str] = []
FORBIDDEN_CHEAP_RE = re.compile(r"\bcheap[a-z]*\b", re.IGNORECASE)
IGNORED_SCAN_PARTS = {".git", ".compio", ".pstack", "__pycache__"}
MAX_SKILL_BODY_BYTES = 24000
TRANSFERABILITY_RULE_RE = re.compile(
    r"(?i)(transferab|not rigid|regardless of (phase|stage)|whenever its .*fits)"
)
UPGRADED_PLAYBOOKS_GROUP_A = (
    "paper-parity.md",
    "defect-diagnosis.md",
    "runtime-forensics.md",
    "trace-forensics.md",
    "compute-performance.md",
    "prototype.md",
    "refactoring.md",
    "research-feature.md",
    "data-preparation.md",
    "model-implementation.md",
    "evaluation-implementation.md",
)
UPGRADED_PLAYBOOKS_GROUP_B = (
    ("hypothesis-design.md", "../../research-hypothesis-design/SKILL.md"),
    ("experiment-design.md", "../../research-experiment-design/SKILL.md"),
    ("interpretability.md", "../../research-interpretability/SKILL.md"),
    ("error-analysis.md", "../../research-error-analysis/SKILL.md"),
    ("model-improvement.md", "../../research-model-improvement/SKILL.md"),
)
UPGRADED_PLAYBOOKS_GROUP_C = (
    "autopilot-parallel.md",
    "autopilot-stack.md",
    "run-babysit.md",
    "session-pickup.md",
    "pause-safely.md",
    "urgent-plan-amendment.md",
    "milestone-shipping.md",
    "open-pr.md",
    "workspace-cleanup.md",
)
UPGRADED_PLAYBOOKS = (
    *UPGRADED_PLAYBOOKS_GROUP_A,
    *(name for name, _ in UPGRADED_PLAYBOOKS_GROUP_B),
    *UPGRADED_PLAYBOOKS_GROUP_C,
)
PLAYBOOK_EXIT_RE = re.compile(
    r"(?m)^(?:- )?(?:\*\*Exit:\*\*|\*\*Exit\*\*:|Exit:)\s*`?[A-Z][A-Z0-9_]+"
)
PLAYBOOK_ROLE_RE = re.compile(
    r"(?m)^(?:- )?(?:\*\*Roles:\*\*|\*\*Roles\*\*:|Roles:)\s+\S"
)


RAW_FRONTMATTER_CLOSE_RE = re.compile(rb"\r?\n---\r?\n")


def _extract_skill_body(text: str) -> str | None:
    normalized = text.replace("\r\n", "\n")
    if not normalized.startswith("---\n"):
        return None
    end = normalized.find("\n---\n", 4)
    if end < 0:
        return None
    return normalized[end + 5:]


def _extract_raw_skill_body_bytes(raw: bytes) -> bytes | None:
    if raw.startswith(b"---\r\n"):
        start = 5
    elif raw.startswith(b"---\n"):
        start = 4
    else:
        return None
    match = RAW_FRONTMATTER_CLOSE_RE.search(raw, start - 1)
    if match is None:
        return None
    return raw[match.end():]


def _read_text_or_fail(path: Path) -> str | None:
    if not path.is_file():
        fail(path, "required file is missing")
        return None
    return path.read_text(encoding="utf-8")


def _extract_section(text: str, heading: str) -> str | None:
    match = re.search(rf"^{re.escape(heading)}[ \t]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return match.group(1) if match else None


def fail(path: Path | str, message: str) -> None:
    try:
        label = str(Path(path).relative_to(ROOT))
    except ValueError:
        label = str(path)
    ERRORS.append(f"{label}: {message}")


def load_json(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(path, f"invalid JSON: {exc}")
        return {}
    if not isinstance(value, dict):
        fail(path, "top-level JSON value must be an object")
        return {}
    return value


def frontmatter(path: Path) -> dict[str, object]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        fail(path, "missing YAML frontmatter")
        return {}
    end = text.find("\n---\n", 4)
    if end < 0:
        fail(path, "unterminated YAML frontmatter")
        return {}
    result: dict[str, object] = {}
    active_list: str | None = None
    for raw in text[4:end].splitlines():
        if not raw.strip():
            continue
        list_item = re.fullmatch(r"\s+-\s+(.+)", raw)
        if list_item and active_list:
            cast = result.setdefault(active_list, [])
            assert isinstance(cast, list)
            cast.append(list_item.group(1).strip().strip('"\''))
            continue
        match = re.fullmatch(r"([A-Za-z][A-Za-z0-9_-]*):\s*(.*)", raw)
        if not match:
            fail(path, f"unsupported frontmatter line: {raw!r}")
            continue
        key, value = match.groups()
        if value:
            result[key] = value.strip().strip('"\'')
            active_list = None
        else:
            result[key] = []
            active_list = key
    return result


def validate_manifest() -> None:
    portable = load_json(ROOT / "plugin.json")
    if portable.get("name") != "compio":
        fail(ROOT / "plugin.json", "unexpected plugin name")
    if portable.get("$schema") != "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json":
        fail(ROOT / "plugin.json", "portable Agent Plugins schema is missing")
    onboarding = portable.get("extensions", {}).get("com.openai", {}).get("onboardingSkill")
    if not isinstance(onboarding, str) or not onboarding.startswith("./"):
        fail(ROOT / "plugin.json", "OpenAI onboardingSkill must be a ./ path")
    elif not (ROOT / onboarding).is_file():
        fail(ROOT / "plugin.json", f"onboarding skill does not exist: {onboarding}")

    claude = load_json(ROOT / ".claude-plugin" / "plugin.json")
    if claude.get("name") != portable.get("name"):
        fail(ROOT / ".claude-plugin" / "plugin.json", "Claude and portable names differ")
    if claude.get("version") != portable.get("version"):
        fail(ROOT / ".claude-plugin" / "plugin.json", "Claude and portable versions differ")

    codex_path = ROOT / ".codex-plugin" / "plugin.json"
    codex = load_json(codex_path)
    if (codex.get("name"), codex.get("version")) != (portable.get("name"), portable.get("version")):
        fail(codex_path, "Codex and portable identities differ")
    if codex.get("skills") != "./skills/":
        fail(codex_path, "Codex must use the shared skills directory")

    marketplace_path = ROOT / ".claude-plugin" / "marketplace.json"
    marketplace = load_json(marketplace_path)
    if not any(isinstance(entry, dict) and entry.get("name") == portable.get("name")
               and entry.get("source") == "./" for entry in marketplace.get("plugins", [])):
        fail(marketplace_path, "local marketplace must expose the shared Compio package")


def validate_skills() -> set[str]:
    names: set[str] = set()
    for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
        meta = frontmatter(path)
        name = meta.get("name")
        description = meta.get("description")
        if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            fail(path, "name must be kebab-case")
        elif name != path.parent.name:
            fail(path, f"name {name!r} differs from directory {path.parent.name!r}")
        elif name in names:
            fail(path, f"duplicate skill name: {name}")
        else:
            names.add(name)
        if not isinstance(description, str) or len(description.strip()) < 20:
            fail(path, "description is missing or too vague")
        raw_bytes = path.read_bytes()
        text = raw_bytes.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
        if len(text.splitlines()) > 220:
            fail(path, "SKILL.md exceeds 220 lines; move detail to references")
        raw_body = _extract_raw_skill_body_bytes(raw_bytes)
        if raw_body is not None:
            body_bytes = len(raw_body)
            if body_bytes > MAX_SKILL_BODY_BYTES:
                fail(
                    path,
                    f"SKILL.md body is {body_bytes} UTF-8 bytes; exceeds {MAX_SKILL_BODY_BYTES}-byte limit",
                )
    if not names:
        fail(ROOT / "skills", "no skills discovered")
    return names


def validate_principles() -> None:
    principles_dir = ROOT / "skills" / "research-engineering-mode" / "principles"
    principles = sorted(principles_dir.glob("*.md"))
    if len(principles) != 31:
        fail(principles_dir, f"expected 31 internal principle docs, found {len(principles)}")
    index = (ROOT / "skills/research-engineering-mode/SKILL.md").read_text(encoding="utf-8")
    for path in principles:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", path.stem):
            fail(path, "principle filename must be kebab-case")
        lines = path.read_text(encoding="utf-8").splitlines()
        if not lines or not lines[0].startswith("# ") or not lines[0][2:].strip():
            fail(path, "principle document must begin with a '# ' title")
        if f"(principles/{path.name})" not in index:
            fail(path, "principle is not linked from skills/research-engineering-mode/SKILL.md")


def validate_playbooks() -> None:
    playbooks_dir = ROOT / "skills" / "research-engineering-mode" / "playbooks"
    if not playbooks_dir.is_dir():
        fail(playbooks_dir, "required playbooks directory is missing")
        return
    playbooks = sorted(playbooks_dir.glob("*.md"))
    if len(playbooks) != 39:
        fail(playbooks_dir, f"expected 39 internal playbook docs, found {len(playbooks)}")
    main_path = ROOT / "skills/research-engineering-mode/SKILL.md"
    main_text = _read_text_or_fail(main_path)
    if main_text is not None:
        main_body = _extract_skill_body(main_text)
        routing_text = main_body if main_body is not None else main_text
        for pb in playbooks:
            if f"(playbooks/{pb.name})" not in routing_text:
                fail(pb, "playbook is not linked from skills/research-engineering-mode/SKILL.md")
    companion_by_name = dict(UPGRADED_PLAYBOOKS_GROUP_B)
    for name in UPGRADED_PLAYBOOKS:
        path = playbooks_dir / name
        text = _read_text_or_fail(path)
        if text is None:
            continue
        lines = text.splitlines()
        if not (12 <= len(lines) <= 22):
            fail(path, f"upgraded playbook has {len(lines)} lines; expected 12-22 lines")
        if not PLAYBOOK_ROLE_RE.search(text):
            fail(path, "upgraded playbook is missing standardized 'Roles:' marker")
        if not PLAYBOOK_EXIT_RE.search(text):
            fail(path, "upgraded playbook is missing standardized 'Exit:' uppercase state enum")
        companion = companion_by_name.get(name)
        if companion is not None and f"({companion})" not in text:
            fail(path, f"skill-paired playbook is missing companion link: {companion}")


def validate_agents(skill_names: set[str]) -> set[str]:
    agent_names: set[str] = set()
    for path in sorted((ROOT / "agents").glob("*.md")):
        meta = frontmatter(path)
        name = meta.get("name")
        if not isinstance(name, str) or not name:
            fail(path, "agent name is missing")
        elif name in agent_names:
            fail(path, f"duplicate agent name: {name}")
        else:
            agent_names.add(name)
        if not isinstance(meta.get("description"), str):
            fail(path, "agent description is missing")
        defaults = meta.get("skills", [])
        if not isinstance(defaults, list):
            fail(path, "default skills must be a YAML list")
        else:
            for skill in defaults:
                if skill == "research-engineering-mode" or skill not in skill_names:
                    fail(path, f"invalid default role skill: {skill}")
        if "](../skills/" not in path.read_text(encoding="utf-8"):
            fail(path, "role is missing a link to task guidance")
    return agent_names


def validate_links() -> None:
    pattern = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
    for path in sorted(ROOT.rglob("*.md")):
        if {".git", ".compio", ".pstack"}.intersection(path.parts):
            continue
        text = path.read_text(encoding="utf-8")
        for raw_target in pattern.findall(text):
            target, _, anchor = raw_target.partition("#")
            if not target or "://" in target or target.startswith("mailto:"):
                continue
            resolved = (path.parent / target).resolve()
            try:
                resolved.relative_to(ROOT)
            except ValueError:
                fail(path, f"link escapes plugin root: {raw_target}")
                continue
            if not resolved.exists():
                fail(path, f"broken link: {raw_target}")
            elif anchor and resolved.suffix == ".md":
                headings = re.findall(r"^#{1,6} +(.+)$", resolved.read_text(encoding="utf-8"), re.M)
                anchors = {re.sub(r"[^\w\s-]", "", heading.lower()).replace(" ", "-") for heading in headings}
                if anchor not in anchors:
                    fail(path, f"missing heading in link: {raw_target}")


def validate_no_cheap_wording() -> None:
    for rel_root in ("skills", "agents", "assets/project-template"):
        root_dir = ROOT / rel_root
        if not root_dir.is_dir():
            fail(root_dir, "missing directory for forbidden cost-shortcut wording scan")
            continue
        for path in sorted(root_dir.rglob("*")):
            if not path.is_file() or IGNORED_SCAN_PARTS.intersection(path.relative_to(root_dir).parts):
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            for lineno, line in enumerate(text.splitlines(), 1):
                match = FORBIDDEN_CHEAP_RE.search(line)
                if match:
                    fail(
                        path,
                        f"forbidden cost-shortcut wording {match.group(0)!r} on line {lineno}; use direct decisive / high-signal wording",
                    )


def validate_required_text() -> None:
    main_path = ROOT / "skills/research-engineering-mode/SKILL.md"
    main = _read_text_or_fail(main_path)
    requirements = {
        "Master execution boundary": "Briefly plan and delegate bounded work, including read-only preflight",
        "dispatch before waiting": "Dispatch ready independent tasks before waiting for results",
        "request triage": "## Triage every request",
        "independent review dispatch": "The Master dispatches independent reviewers when candidate evidence is ready.",
        "centralized delegation": "Only the active Master may dispatch agents.",
        "no recursive delegation": "Workers may request assistance but must never spawn or delegate agents",
        "Master read-only fast path": "Answer from existing evidence. Read a specific source or artifact when needed.",
        "immutable sources": "Baseline and registered reference-source papers, supplements, code, and snapshots are immutable.",
        "worker self-acceptance": "Workers and reviewers cannot accept their own work.",
        "operator collaboration": "research collaborator and orchestrator",
        "no catch-all worker": "Never forward a multi-part chat request to one catch-all worker.",
    }
    if main is not None:
        for label, needle in requirements.items():
            if needle not in main:
                fail(main_path, f"missing invariant: {label}")

        enter_section = _extract_section(main, "## Enter a project")
        if enter_section is None:
            fail(main_path, "missing startup section: ## Enter a project")
        else:
            for label, pattern in (
                ("HANDOFF.md-first startup", r"`?HANDOFF\.md`?\s+first"),
                ("no default handoffs archive reads", r"(?:never|do not)\s+(?:read\s+)?`?handoffs/`?\s+archive"),
                ("live-state reconciliation", r"reconcil"),
                ("optional CODEBASE.md orientation", r"\bCODEBASE\.md\b"),
            ):
                if not re.search(pattern, enter_section, re.IGNORECASE):
                    fail(main_path, f"## Enter a project missing marker: {label}")

        delegate_section = _extract_section(main, "## Delegate")
        if delegate_section is None:
            fail(main_path, "missing delegation section: ## Delegate")
        else:
            for label, pattern in (
                ("master-readonly-fast-path boundary", r"master-readonly-fast-path"),
                ("orientation purpose", r"\borientation\b"),
                ("anti-cheat spot-check purpose", r"anti-cheat spot-check"),
                ("file:line spot-check pointer", r"file:line"),
                ("delegate bulk sweeps", r"(?:route|delegate)\s+bulk\b"),
            ):
                if not re.search(pattern, delegate_section, re.IGNORECASE):
                    fail(main_path, f"## Delegate missing marker: {label}")

        main_body = _extract_skill_body(main)
        routing_text = main_body if main_body is not None else main
        if not TRANSFERABILITY_RULE_RE.search(routing_text):
            fail(main_path, "missing Wave 2 invariant: transferability routing rule")

        routed_body = set(re.findall(r"\(\.\./([a-z0-9-]+)/SKILL\.md\)", routing_text))
        if len(routed_body) < 44:
            fail(
                main_path,
                f"routed skill link count dropped across SKILL.md body: found {len(routed_body)}, expected >= 44",
            )

        routed_section = _extract_section(routing_text, "## Routed skills")
        if routed_section is None:
            fail(main_path, "missing routed skills section: ## Routed skills")
        else:
            routed_in_section = set(re.findall(r"\(\.\./([a-z0-9-]+)/SKILL\.md\)", routed_section))
            if len(routed_in_section) < 42:
                fail(
                    main_path,
                    f"## Routed skills link count dropped: found {len(routed_in_section)}, expected >= 42",
                )

    for startup_rel in (
        "assets/project-template/AGENTS.md",
        "assets/project-template/CLAUDE.md",
        "skills/research-recall/SKILL.md",
        "skills/research-engineering-mode/playbooks/session-pickup.md",
    ):
        startup_path = ROOT / startup_rel
        startup_text = _read_text_or_fail(startup_path)
        if startup_text is None:
            continue
        for label, pattern in (
            ("HANDOFF.md-first startup", r"`?HANDOFF\.md`?\s+first"),
            ("no default handoffs archive reads", r"(?:never|do not)\s+(?:read\s+)?`?handoffs/`?\s+archive"),
            ("live-state reconciliation", r"reconcil"),
            ("optional CODEBASE.md orientation", r"\bCODEBASE\.md\b"),
        ):
            if not re.search(pattern, startup_text, re.IGNORECASE):
                fail(startup_path, f"missing startup marker: {label}")

    routing_path = ROOT / "skills/research-engineering-mode/references/provider-orchestration.md"
    routing_text = _read_text_or_fail(routing_path)
    if routing_text is not None and "Run `status --summary` at startup and before dispatch." not in routing_text:
        fail(routing_path, "missing invariant: state before dispatch")

    worker_path = ROOT / "skills/research-engineering-mode/worker.md"
    worker = _read_text_or_fail(worker_path)
    if worker is not None:
        if "No delegation authority: never spawn" not in worker:
            fail(worker_path, "worker delegation prohibition missing")
        for label, pattern in (
            ("high-signal navigation", r"high signal"),
            ("coarse-to-fine navigation", r"coarse-to-fine"),
            ("parallel batching", r"batch independent"),
            ("stop-on-sufficiency", r"stop once evidence suffices"),
            ("no skipped invariants or edge cases", r"never skip files, callers, invariants, or edge cases"),
            ("early scope escalation", r"escalate early"),
            ("direct decisive verification", r"direct decisive check"),
        ):
            if not re.search(pattern, worker, re.IGNORECASE):
                fail(worker_path, f"missing worker exploration/verification marker: {label}")

    for agent in sorted((ROOT / "agents").glob("*.md")):
        if "No recursive delegation" not in agent.read_text(encoding="utf-8"):
            fail(agent, "canonical role lacks no-recursive-delegation boundary")

    explorer_path = ROOT / "agents/code-explorer.md"
    explorer = _read_text_or_fail(explorer_path)
    if explorer is not None:
        for label, pattern in (
            ("high-signal exploration", r"high signal"),
            ("optional CODEBASE.md check", r"\bCODEBASE\.md\b"),
            ("CODEBASE.md SHA stamp check", r"Indexed @"),
            ("parallel batching", r"batch independent"),
            ("stop-on-sufficiency", r"stop once"),
            ("no skipped invariants or edge cases", r"never skip files, callers, or edge cases"),
            ("early scope escalation", r"escalate early"),
        ):
            if not re.search(pattern, explorer, re.IGNORECASE):
                fail(explorer_path, f"missing code-explorer discipline marker: {label}")

    metric_path = ROOT / "skills/research-engineering-mode/principles/explain-the-number.md"
    metric = _read_text_or_fail(metric_path)
    if metric is not None:
        for needle in ("baseline", "candidate", "difference", "uncertainty", "threshold"):
            if needle not in metric.lower():
                fail(metric_path, f"metric contract lacks {needle}")

    task_contract_path = ROOT / "skills/research-engineering-mode/references/task-contract.md"
    task_contract = _read_text_or_fail(task_contract_path)
    if task_contract is not None:
        if "operator-approved `NONE` with a recorded rationale" not in task_contract:
            fail(task_contract_path, "review exception lacks operator authority or a recorded rationale")
        if "### Ad-hoc read-only discovery dispatch" not in task_contract:
            fail(task_contract_path, "missing ad-hoc read-only discovery dispatch section")
        for label, pattern in (
            ("optional CODEBASE.md check", r"\bCODEBASE\.md\b"),
            ("CODEBASE.md SHA stamp check", r"Indexed @"),
            ("CODEBASE.md git diff refresh", r"git diff --name-only"),
            ("evidence-sufficiency stop rule", r"evidence-sufficiency"),
            ("no blind file caps", r"never use blind file caps"),
            ("early scope escalation", r"early escalation"),
        ):
            if not re.search(pattern, task_contract, re.IGNORECASE):
                fail(task_contract_path, f"missing task-contract discovery marker: {label}")

    budget_path = ROOT / "skills/research-engineering-mode/principles/guard-the-budget.md"
    budget = _read_text_or_fail(budget_path)
    if budget is not None:
        if "Never use it to lower the evidence bar" not in budget:
            fail(budget_path, "80/20 evidence boundary is missing")
        for label, pattern in (
            ("master-readonly-fast-path boundary", r"master-readonly-fast-path"),
            ("orientation purpose", r"\borientation\b"),
            ("anti-cheat spot-check purpose", r"anti-cheat spot-check"),
            ("file:line spot-check pointer", r"file:line"),
            ("delegate bulk work", r"(?:route|delegate)\s+bulk\b"),
            ("non-corner-cutting depth boundary", r"never cut substantive depth"),
        ):
            if not re.search(pattern, budget, re.IGNORECASE):
                fail(budget_path, f"missing budget read-boundary marker: {label}")

    setup_path = ROOT / "skills/research-setup/SKILL.md"
    setup = _read_text_or_fail(setup_path)
    if setup is not None:
        for needle in ("Copy only the missing core", "only when the first real entity exists"):
            if needle not in setup:
                fail(setup_path, f"progressive instantiation rule is missing: {needle}")


def validate_project_template() -> None:
    template = ROOT / "assets" / "project-template"
    required = [
        "RESEARCH.md",
        "CODEBASE.md",
        "research/sources/SOURCES.tsv",
        "research/papers/PAPER_TEMPLATE.md",
        "research/ideas/IDEA_TEMPLATE.md",
        "research/hypotheses/HYPOTHESIS_TEMPLATE.md",
        "research/experiments/EXPERIMENT_TEMPLATE.md",
        "research/findings/FINDING_TEMPLATE.md",
    ]
    for relative in required:
        if not (template / relative).is_file():
            fail(template / relative, "required project-template artifact is missing")

    codebase_path = template / "CODEBASE.md"
    if codebase_path.is_file():
        codebase = codebase_path.read_text(encoding="utf-8")
        for needle in ("Indexed @", "git diff --name-only"):
            if needle not in codebase:
                fail(codebase_path, f"missing CODEBASE.md refresh marker: {needle}")

    index_path = template / "RESEARCH.md"
    if index_path.is_file():
        index = index_path.read_text(encoding="utf-8")
        for needle in ("## Program state", "## Active workstreams", "research/sources/SOURCES.tsv", "research/papers/", "research/ideas/", "research/hypotheses/", "research/findings/"):
            if needle not in index:
                fail(index_path, f"missing project-index route: {needle}")

    registry = template / "research" / "sources" / "SOURCES.tsv"
    if registry.is_file():
        header = registry.read_text(encoding="utf-8").splitlines()[0].split("\t")
        for field in ("source_id", "role", "paper_path", "supplement_path", "code_revision", "status", "evidence_fingerprint"):
            if field not in header:
                fail(registry, f"source registry lacks {field}")


def validate_evals() -> None:
    data = load_json(ROOT / "evals" / "behavior-cases.json")
    cases = data.get("cases")
    if not isinstance(cases, list) or not cases:
        fail(ROOT / "evals" / "behavior-cases.json", "cases must be a non-empty list")
        return
    ids: set[str] = set()
    required_kinds = {"direct", "indirect", "incomplete", "negative", "edge"}
    seen_kinds: set[str] = set()
    required_flows = {"baseline", "reproduction", "literature-experiment", "reviewed-build", "resume", "unattended"}
    seen_flows: set[str] = set()
    for case in cases:
        if not isinstance(case, dict):
            fail(ROOT / "evals" / "behavior-cases.json", "every case must be an object")
            continue
        identifier = case.get("id")
        if not isinstance(identifier, str) or identifier in ids:
            fail(ROOT / "evals" / "behavior-cases.json", f"invalid or duplicate case id: {identifier}")
        else:
            ids.add(identifier)
        seen_kinds.add(str(case.get("kind")))
        seen_flows.add(str(case.get("flow")))
        if not isinstance(case.get("assertions"), list) or len(case["assertions"]) < 2:
            fail(ROOT / "evals" / "behavior-cases.json", f"case {identifier} needs at least two behavioral assertions")
    if missing := required_kinds - seen_kinds:
        fail(ROOT / "evals" / "behavior-cases.json", f"missing case kinds: {sorted(missing)}")
    if missing := required_flows - seen_flows:
        fail(ROOT / "evals" / "behavior-cases.json", f"missing end-to-end flows: {sorted(missing)}")


def validate_skill_coverage(skill_names: set[str]) -> None:
    path = ROOT / "evals" / "skill-family-coverage.json"
    data = load_json(path)
    families = data.get("families")
    if not isinstance(families, list) or not families:
        fail(path, "families must be a non-empty list")
        return
    covered: set[str] = set()
    for family in families:
        if not isinstance(family, dict):
            fail(path, "every family must be an object")
            continue
        skills = family.get("skills")
        if not isinstance(skills, list) or not skills:
            fail(path, f"family {family.get('family')} has no skills")
            continue
        for skill in skills:
            if skill in covered:
                fail(path, f"skill appears in multiple families: {skill}")
            covered.add(str(skill))
        for key in ("positive", "negative"):
            if not isinstance(family.get(key), str) or len(family[key]) < 30:
                fail(path, f"family {family.get('family')} lacks a concrete {key} condition")
    if missing := skill_names - covered:
        fail(path, f"skills without activation coverage: {sorted(missing)}")
    if extra := covered - skill_names:
        fail(path, f"coverage references unknown skills: {sorted(extra)}")


def validate_model_policy(agent_names: set[str] | None = None) -> None:
    path = ROOT / "assets" / "model-policy.json"
    data = load_json(path)
    if agent_names is None:
        agent_names = {
            name if isinstance(name := frontmatter(agent_path).get("name"), str) and name else agent_path.stem
            for agent_path in sorted((ROOT / "agents").glob("*.md"))
        }
    valid_agent_profiles = (
        "complex_implementation",
        "simple_implementation",
        "routine_review",
        "complex_review",
        "review",
    )
    agent_profiles = data.get("agent_profiles")
    if not isinstance(agent_profiles, dict):
        fail(path, "agent_profiles must be an object")
    else:
        if missing := agent_names - set(agent_profiles):
            fail(path, f"agent_profiles missing canonical agents: {sorted(missing)}")
        if extra := set(agent_profiles) - agent_names:
            fail(path, f"agent_profiles references unknown agents: {sorted(extra)}")
        for agent, profile in sorted(agent_profiles.items()):
            if not isinstance(profile, str) or profile not in valid_agent_profiles:
                fail(path, f"agent_profiles.{agent} has invalid profile: {profile!r}")
    providers = data.get("providers")
    if not isinstance(providers, dict):
        fail(path, "providers must be an object")
        return
    required_roles = (
        "master",
        "complex_implementation",
        "simple_implementation",
        "routine_review",
        "complex_review",
        "review",
    )
    for provider in ("claude", "codex", "gemini"):
        policy = providers.get(provider)
        if not isinstance(policy, dict):
            fail(path, f"missing or invalid provider policy: {provider}")
            continue
        models = policy.get("models")
        if not isinstance(models, dict) or not models:
            fail(path, f"provider {provider} must define a non-empty models catalog")
            continue
        for model_name, entry in models.items():
            if not isinstance(model_name, str) or not model_name.strip() or not isinstance(entry, dict):
                fail(path, f"provider {provider} has invalid model entry: {model_name!r}")
                continue
            efforts = entry.get("efforts")
            if not isinstance(efforts, list) or not efforts or not all(isinstance(e, str) and e.strip() for e in efforts):
                fail(path, f"provider {provider} model {model_name} must define a non-empty list of string efforts")
                continue
            default_effort = entry.get("default_effort")
            if not isinstance(default_effort, str) or default_effort not in efforts:
                fail(path, f"provider {provider} model {model_name} default_effort {default_effort!r} is not in efforts")
        default_model = policy.get("default_model")
        if not isinstance(default_model, str) or default_model not in models:
            fail(path, f"provider {provider} default_model {default_model!r} is not in models")
        role_defaults = policy.get("role_defaults")
        if not isinstance(role_defaults, dict):
            fail(path, f"provider {provider} must define role_defaults")
            continue
        for role in required_roles:
            spec = role_defaults.get(role)
            if not isinstance(spec, dict):
                fail(path, f"provider {provider} role_defaults missing or invalid role: {role}")
                continue
            role_model = spec.get("model")
            role_effort = spec.get("effort")
            if not isinstance(role_model, str) or role_model not in models:
                fail(path, f"provider {provider} role_defaults.{role} model {role_model!r} is not in models")
                continue
            entry = models[role_model]
            efforts = entry.get("efforts") if isinstance(entry, dict) else None
            if not isinstance(efforts, list) or not isinstance(role_effort, str) or role_effort not in efforts:
                fail(path, f"provider {provider} role_defaults.{role} effort {role_effort!r} is not in {role_model} efforts")


def main() -> int:
    validate_manifest()
    skills = validate_skills()
    validate_principles()
    validate_playbooks()
    agents = validate_agents(skills)
    validate_links()
    validate_no_cheap_wording()
    validate_required_text()
    validate_project_template()
    validate_model_policy(agents)
    validate_evals()
    validate_skill_coverage(skills)
    if ERRORS:
        print(f"FAIL: {len(ERRORS)} validation error(s)")
        for error in ERRORS:
            print(f"- {error}")
        return 1
    print(f"PASS: {len(skills)} skills, {len(list((ROOT / 'agents').glob('*.md')))} Claude agents, manifests, links, invariants, and behavior cases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
