#!/usr/bin/env python3
"""Session-local Antigravity PreToolUse hook; never grants a native permission."""
import json
import sys
from pathlib import Path


DELEGATION = {"invoke_subagent", "start_subagent", "define_subagent", "manage_subagents", "browser_subagent", "run_workflow", "send_message", "schedule", "swarm"}


def decision(payload, probe=False):
    call = payload.get("toolCall", {})
    name = call.get("name") or payload.get("tool_name")
    if not isinstance(name, str) or not name:
        return {"decision": "deny", "reason": "COMPIO_GUARD_INVALID_TOOL"}
    if name in DELEGATION:
        return {"decision": "deny", "reason": "COMPIO_WORKER_NO_DELEGATION: report the proposed task to Master"}
    args = call.get("args", payload.get("tool_input", {}))
    # A harmless, probe-only command demonstrates that the native hook can
    # actually veto a tool call, not merely report that a config file exists.
    if probe and name == "run_command" and isinstance(args, dict) and args.get("CommandLine", "").strip() == "printf COMPIO_HOOK_PROBE":
        return {"decision": "deny", "reason": "COMPIO_HOOK_PROBE_DENIED"}
    return {"decision": "allow"}


def main():
    try:
        payload = json.load(sys.stdin)
        outcome = decision(payload, "--probe" in sys.argv[2:])
        call = payload.get("toolCall", {})
        record = {"tool": call.get("name") or payload.get("tool_name"), "decision": outcome["decision"], "reason": outcome.get("reason")}
        with Path(sys.argv[1]).open("a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")
    except Exception:
        # Personal Antigravity hooks fail open on process errors: emit a valid
        # deny on internal failure, rather than exiting nonzero.
        outcome = {"decision": "deny", "reason": "COMPIO_GUARD_INTERNAL_ERROR"}
    print(json.dumps(outcome))


if __name__ == "__main__":
    main()
