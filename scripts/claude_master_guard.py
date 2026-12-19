#!/usr/bin/env python3
"""Keep direct Claude Master tool calls within its coordination role."""
import json
import re
import shlex
import sys
from pathlib import Path


COORDINATION_COMMANDS = {
    "verify-master", "status", "doctor", "dispatch", "review-loop", "accept", "reconcile", "release",
}
COORDINATION_FILES = {
    "CLAUDE.md", "AGENTS.md", "HANDOFF.md", "handoffs/INDEX.tsv",
    "RESEARCH.md", "SPEC.md", "research/SPEC.md", "research/PLAN.md",
    "tasks/plan.md", "tasks/todo.md", "research/decisions/DECISIONS.tsv",
    "research/sources/SOURCES.tsv",
}
# Literal shell words only. Reject operators and expansion in unquoted or
# double-quoted text while allowing harmless differences in quoting.
SHELL_WORD = r"""(?:[A-Za-z0-9_@%+=:,./-]|'[^'\r\n]*'|"[^"\\$`!\r\n]*")+"""
LITERAL_COMMAND = re.compile(rf"{SHELL_WORD}(?:[ \t]+{SHELL_WORD})*")


def denial(event, prefix):
    # Native subagents retain their separately configured worker permissions.
    if event.get("agent_id"):
        return None
    tool = event["tool_name"]
    inputs = event["tool_input"]
    if tool == "Bash":
        command = inputs.get("command", "")
        if not isinstance(command, str):
            return ("Master Bash is for the exact Compio coordination command only. "
                    "Delegate shell checks and project execution to workers.")
        trimmed = command.strip(" \t")
        trimmed = trimmed[:-1].strip(" \t") if trimmed.endswith("\n") else trimmed
        if "\r" in trimmed or "\n" in trimmed:
            argv = []
        else:
            try:
                argv = shlex.split(trimmed)
            except ValueError:
                argv = []
        if (argv[:len(prefix)] == prefix and len(argv) > len(prefix)
                and (argv[len(prefix)] in COORDINATION_COMMANDS or argv[len(prefix):] == ["--help"])
                and (shlex.join(argv) == trimmed or LITERAL_COMMAND.fullmatch(trimmed))):
            if argv[len(prefix)] == "review-loop":
                rest = argv[len(prefix) + 1:]
                for arg in rest:
                    opt = arg.split("=", 1)[0]
                    if len(opt) > 2 and "--check-cmd".startswith(opt):
                        return ("Master Bash cannot pass --check-cmd to review-loop; "
                                "delegate shell checks to sandboxed workers.")
            return None
        return ("Master Bash is for the exact Compio coordination command only. "
                "Delegate shell checks and project execution to workers.")
    if tool in {"Write", "Edit", "MultiEdit", "NotebookEdit"}:
        project = Path(prefix[prefix.index("--project") + 1])
        path = Path(inputs.get("file_path") or inputs.get("notebook_path") or ".")
        path = (Path(event["cwd"]) / path).resolve()
        if path.is_relative_to(project):
            relative = path.relative_to(project)
            if relative.as_posix() in COORDINATION_FILES:
                return None
            if relative.parent == Path("tasks") and re.fullmatch(r"todo-[A-Za-z0-9_-]+\.md", relative.name):
                return None
            if relative.parent == Path("handoffs") and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.md", relative.name):
                return None
            if relative.parent in {Path("research/tasks"), Path("tasks/dispatch")} and relative.suffix == ".json":
                return None
        return "Master edits only coordination files and task contracts. Delegate project file changes."
    if tool in {"Glob", "Grep", "WebSearch", "WebFetch", "PowerShell"} or tool.startswith("mcp__"):
        return "Delegate discovery and execution tools to a qualified worker. Use bounded Read for evidence review."
    return None


def main():
    try:
        reason = denial(json.load(sys.stdin), sys.argv[1:])
    except (KeyError, ValueError, TypeError, AttributeError, OSError, RuntimeError):
        reason = "Compio could not verify that this tool call is Master coordination."
    if reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }}))


if __name__ == "__main__":
    main()
