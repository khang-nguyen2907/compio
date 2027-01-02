#!/usr/bin/env python3
"""Stage the shared Compio package into a portable or provider-native local installation source."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from provider_bridge import (  # noqa: E402
    GEMINI_DELEGATION_TOOLS,
    GEMINI_MCP_TOOLS,
    GEMINI_READ_TOOLS,
    GEMINI_SHELL_TOOLS,
    GEMINI_WEB_TOOLS,
    GEMINI_WRITE_TOOLS,
)

ROOT = SCRIPT_DIR.parent
PACKAGE_PATHS = (
    ".claude-plugin",
    ".codex-plugin",
    "agents",
    "assets",
    "docs",
    "scripts",
    "skills",
    "LICENSE",
    "README.md",
    "plugin.json",
)
TARGETS = ("portable", "claude", "gemini", "codex")
WRITE_TOOLS = frozenset({"Write", "Edit", "NotebookEdit"})
EXTERNAL_RESEARCH_ROLES = frozenset({"literature-worker", "novelty-reviewer", "biology-reviewer"})
CLAUDE_EXTERNAL_DENY_TOOLS = ("WebSearch", "WebFetch", "mcp__*")


def parse_canonical_agent(path: Path) -> dict[str, object]:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    if not text.startswith("---\n"):
        raise ValueError(f"missing YAML frontmatter in {path}")
    end = text.find("\n---\n", 4)
    if end < 0:
        raise ValueError(f"unterminated YAML frontmatter in {path}")
    meta: dict[str, object] = {}
    active_list: str | None = None
    for raw in text[4:end].splitlines():
        if not raw.strip():
            continue
        list_item = re.fullmatch(r"\s+-\s+(.+)", raw)
        if list_item and active_list:
            items = meta.setdefault(active_list, [])
            assert isinstance(items, list)
            items.append(list_item.group(1).strip().strip('"\''))
            continue
        match = re.fullmatch(r"([A-Za-z][A-Za-z0-9_-]*):\s*(.*)", raw)
        if not match:
            raise ValueError(f"unsupported frontmatter line in {path}: {raw!r}")
        key, value = match.groups()
        if value:
            meta[key] = value.strip().strip('"\'')
            active_list = None
        else:
            meta[key] = []
            active_list = key
    name = meta.get("name")
    description = meta.get("description")
    disallowed_raw = meta.get("disallowedTools", "")
    skills = meta.get("skills", [])
    if not isinstance(name, str) or not name:
        raise ValueError(f"missing agent name in {path}")
    if not isinstance(description, str) or not description:
        raise ValueError(f"missing agent description in {path}")
    if not isinstance(disallowed_raw, str):
        raise ValueError(f"invalid disallowedTools in {path}")
    if not isinstance(skills, list) or not all(isinstance(s, str) for s in skills):
        raise ValueError(f"invalid skills list in {path}")
    disallowed = [tool.strip() for tool in disallowed_raw.split(",") if tool.strip()]
    disallowed_set = frozenset(disallowed)
    return {
        "name": name,
        "description": description,
        "disallowed_raw": ", ".join(disallowed),
        "disallowed": disallowed_set,
        "skills": list(skills),
        "writable": not bool(WRITE_TOOLS.intersection(disallowed_set)),
        "shell": "Bash" not in disallowed_set,
        "body": text[end + len("\n---\n"):],
    }


def resolve_role_policy(policy: dict, target: str, role: str) -> tuple[str, str]:
    agent_profiles = policy.get("agent_profiles")
    if not isinstance(agent_profiles, dict) or role not in agent_profiles:
        raise ValueError(f"missing agent_profiles entry for {role}")
    profile = agent_profiles[role]
    spec = policy["providers"][target]["role_defaults"][profile]
    return spec["model"], spec["effort"]


def _yaml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def render_claude_agent(agent: dict[str, object], model: str, effort: str) -> str:
    lines = [
        "---",
        f"name: {agent['name']}",
        f"description: {_yaml_string(str(agent['description']))}",
        f"model: {model}",
        f"effort: {effort}",
    ]
    disallowed = [tool.strip() for tool in str(agent["disallowed_raw"]).split(",") if tool.strip()]
    if str(agent["name"]) not in EXTERNAL_RESEARCH_ROLES:
        disallowed.extend(CLAUDE_EXTERNAL_DENY_TOOLS)
    disallowed = list(dict.fromkeys(disallowed))
    if disallowed:
        lines.append(f"disallowedTools: {', '.join(disallowed)}")
    skills = agent["skills"]
    assert isinstance(skills, list)
    if skills:
        lines.append("skills:")
        for skill in skills:
            lines.append(f"  - {skill}")
    lines.append("---")
    return "\n".join(lines) + "\n" + str(agent["body"])


def render_gemini_agent(agent: dict[str, object], model: str) -> str:
    tier = "flash" if model.startswith(("gemini-helium", "gemini-4-hydrogen")) else "pro"
    writable = bool(agent["writable"])
    shell = bool(agent["shell"])
    allow_external = str(agent["name"]) in EXTERNAL_RESEARCH_ROLES
    tools = list(GEMINI_READ_TOOLS)
    if writable:
        tools.extend(GEMINI_WRITE_TOOLS)
    if shell:
        tools.extend(GEMINI_SHELL_TOOLS)
    if allow_external:
        tools.extend(GEMINI_WEB_TOOLS)
        tools.extend(GEMINI_MCP_TOOLS)
    if overlap := GEMINI_DELEGATION_TOOLS.intersection(tools):
        raise ValueError(f"delegation tools must never be emitted: {sorted(overlap)}")
    exec_policy = "sandbox" if shell else "off"
    lines = [
        "---",
        f"name: {agent['name']}",
        f"description: {_yaml_string(str(agent['description']))}",
        "subagent: true",
        "mainAgent: false",
        f"model: {tier}",
        f'commandExecutionPolicy: "{exec_policy}"',
        f"inheritMcp: {'true' if allow_external else 'false'}",
        f"tools: {json.dumps(tools)}",
        "---",
    ]
    return "\n".join(lines) + "\n" + str(agent["body"])


def _toml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def render_codex_agent(agent: dict[str, object], model: str, effort: str) -> str:
    sandbox_mode = "workspace-write" if agent["writable"] else "read-only"
    web_search = "live" if str(agent["name"]) in EXTERNAL_RESEARCH_ROLES else "disabled"
    instructions = str(agent["body"]).strip()
    skills = agent["skills"]
    assert isinstance(skills, list)
    if skills:
        instructions += f"\n\nDefault skills: {', '.join(skills)}."
    lines = [
        f"name = {_toml_string(str(agent['name']))}",
        f"description = {_toml_string(str(agent['description']))}",
        f"model = {_toml_string(model)}",
        f"model_reasoning_effort = {_toml_string(effort)}",
        f"sandbox_mode = {_toml_string(sandbox_mode)}",
        f"web_search = {_toml_string(web_search)}",
        f"developer_instructions = {_toml_string(instructions)}",
    ]
    return "\n".join(lines) + "\n"


def should_copy(path: Path, target: str) -> bool:
    top = path.parts[0]
    if target == "portable":
        return True
    if target == "claude":
        return top != ".codex-plugin"
    if target == "gemini":
        return top not in {".claude-plugin", ".codex-plugin"}
    if target == "codex":
        if top == "agents":
            return False
        if path == Path(".claude-plugin/plugin.json"):
            return False
        return True
    raise ValueError(f"unsupported target: {target}")


def stage(destination: Path, target: str = "portable") -> Path:
    listed = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *PACKAGE_PATHS],
        cwd=ROOT,
    )
    paths = sorted({Path(path) for path in listed.decode().split("\0") if path and (ROOT / path).exists()})
    for path in paths:
        source = ROOT / path
        if not source.is_file() or source.resolve() != source:
            raise ValueError(f"package member must be a regular checkout file: {path}")

    policy = json.loads((ROOT / "assets" / "model-policy.json").read_text(encoding="utf-8"))
    destination.mkdir(parents=True, exist_ok=False)

    for path in paths:
        if not should_copy(path, target):
            continue
        dest_file = destination / path
        dest_file.parent.mkdir(parents=True, exist_ok=True)
        if target in {"claude", "gemini"} and path.parent == Path("agents") and path.suffix == ".md":
            agent = parse_canonical_agent(ROOT / path)
            model, effort = resolve_role_policy(policy, target, str(agent["name"]))
            rendered = (
                render_claude_agent(agent, model, effort)
                if target == "claude"
                else render_gemini_agent(agent, model)
            )
            dest_file.write_text(rendered, encoding="utf-8")
        elif target == "claude" and path == Path(".claude-plugin/marketplace.json"):
            marketplace = json.loads((ROOT / path).read_text(encoding="utf-8"))
            plugins = marketplace.get("plugins")
            if isinstance(plugins, list):
                for entry in plugins:
                    if isinstance(entry, dict):
                        entry.pop("policy", None)
            dest_file.write_text(json.dumps(marketplace, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        else:
            shutil.copy2(ROOT / path, dest_file)

    if target == "codex":
        codex_dir = destination / "codex-agents"
        codex_dir.mkdir(parents=True, exist_ok=True)
        for path in paths:
            if path.parent == Path("agents") and path.suffix == ".md":
                agent = parse_canonical_agent(ROOT / path)
                role = str(agent["name"])
                model, effort = resolve_role_policy(policy, "codex", role)
                (codex_dir / f"{role}.toml").write_text(
                    render_codex_agent(agent, model, effort),
                    encoding="utf-8",
                )

    return destination


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new directory for the local package")
    parser.add_argument(
        "--target",
        choices=TARGETS,
        default="portable",
        help="package format to emit (default: portable)",
    )
    args = parser.parse_args()
    destination = args.destination.resolve()
    if destination.is_relative_to(ROOT) and not destination.is_relative_to(ROOT / ".compio"):
        parser.error("use a destination outside the checkout or under its ignored .compio directory")

    try:
        stage(destination, target=args.target)
    except FileExistsError:
        parser.error("select a new destination for this package snapshot")
    except ValueError as exc:
        parser.error(str(exc))
    print(destination)


if __name__ == "__main__":
    main()
