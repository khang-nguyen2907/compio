#!/usr/bin/env python3
"""Keep direct Claude Master tool calls within its coordination role."""
import json
import re
import shlex
import sys
from pathlib import Path


COORDINATION_COMMANDS = {
    "verify-master", "status", "doctor", "dispatch", "accept", "reconcile", "release",
}
COORDINATION_FILES = {
    "RESEARCH.md", "research/PLAN.md", "research/decisions/DECISIONS.tsv",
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
        try:
            argv = shlex.split(command)
        except ValueError:
            argv = []
        if (argv[:len(prefix)] == prefix and len(argv) > len(prefix)
                and (argv[len(prefix)] in COORDINATION_COMMANDS or argv[len(prefix):] == ["--help"])
                and (shlex.join(argv) == command or LITERAL_COMMAND.fullmatch(command))):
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
            if relative.parent == Path("research/tasks") and relative.suffix == ".json":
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
