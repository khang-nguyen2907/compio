#!/usr/bin/env python3
"""Deterministic, dependency-free validation for Compio."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ERRORS: list[str] = []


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
        if len(path.read_text(encoding="utf-8").splitlines()) > 220:
            fail(path, "SKILL.md exceeds 220 lines; move detail to references")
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


def validate_required_text() -> None:
    main = (ROOT / "skills/research-engineering-mode/SKILL.md").read_text(encoding="utf-8")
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
    for label, needle in requirements.items():
        if needle not in main:
            fail(ROOT / "skills/research-engineering-mode/SKILL.md", f"missing invariant: {label}")

    routing_path = ROOT / "skills/research-engineering-mode/references/provider-orchestration.md"
    if "Run `status --summary` at startup and before dispatch." not in routing_path.read_text(encoding="utf-8"):
        fail(routing_path, "missing invariant: state before dispatch")

    worker = (ROOT / "skills/research-engineering-mode/worker.md").read_text(encoding="utf-8")
    if "No delegation authority: never spawn" not in worker:
        fail(ROOT / "skills/research-engineering-mode/worker.md", "worker delegation prohibition missing")
    for agent in sorted((ROOT / "agents").glob("*.md")):
        if "No recursive delegation" not in agent.read_text():
            fail(agent, "canonical role lacks no-recursive-delegation boundary")

    metric_path = ROOT / "skills/research-engineering-mode/principles/explain-the-number.md"
    metric = metric_path.read_text(encoding="utf-8")
    for needle in ("baseline", "candidate", "difference", "uncertainty", "threshold"):
        if needle not in metric.lower():
            fail(metric_path, f"metric contract lacks {needle}")

    task_contract = (ROOT / "skills/research-engineering-mode/references/task-contract.md").read_text(encoding="utf-8")
    if "operator-approved `NONE` with a recorded rationale" not in task_contract:
        fail(ROOT / "skills/research-engineering-mode/references/task-contract.md", "review exception lacks operator authority or a recorded rationale")
    if "### Ad-hoc read-only discovery dispatch" not in task_contract:
        fail(ROOT / "skills/research-engineering-mode/references/task-contract.md", "missing ad-hoc read-only discovery dispatch section")

    budget_path = ROOT / "skills/research-engineering-mode/principles/guard-the-budget.md"
    budget = budget_path.read_text(encoding="utf-8")
    if "Never use it to lower the evidence bar" not in budget:
        fail(budget_path, "80/20 evidence boundary is missing")

    setup = (ROOT / "skills/research-setup/SKILL.md").read_text(encoding="utf-8")
    for needle in ("Copy only the missing core", "only when the first real entity exists"):
        if needle not in setup:
            fail(ROOT / "skills/research-setup/SKILL.md", f"progressive instantiation rule is missing: {needle}")


def validate_project_template() -> None:
    template = ROOT / "assets" / "project-template"
    required = [
        "RESEARCH.md",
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

    index = (template / "RESEARCH.md").read_text(encoding="utf-8")
    for needle in ("## Program state", "## Active workstreams", "research/sources/SOURCES.tsv", "research/papers/", "research/ideas/", "research/hypotheses/", "research/findings/"):
        if needle not in index:
            fail(template / "RESEARCH.md", f"missing project-index route: {needle}")

    registry = template / "research" / "sources" / "SOURCES.tsv"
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
    agents = validate_agents(skills)
    validate_links()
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
