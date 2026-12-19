"""Official CLI adapters. No model/API calls other than a qualified CLI invocation."""
from __future__ import annotations

from collections import Counter
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import tempfile
import sys
from pathlib import Path
from gemini_worker_guard import DELEGATION as GEMINI_DELEGATION_TOOLS

PROVIDERS = {"claude": "claude", "codex": "codex", "gemini": "agy"}
MODEL_POLICY = json.loads((Path(__file__).resolve().parents[1] / "assets/model-policy.json").read_text())
ROLE_PROFILES = ("master", "complex_implementation", "simple_implementation", "routine_review", "complex_review", "review")
TASK_MODEL_PROFILES = ("complex_implementation", "simple_implementation", "routine_review", "complex_review", "review")
EXTERNAL_CAPABILITIES = ("web", "mcp", "network")
GEMINI_WORKER = "compio-isolated-worker"
GEMINI_READ_TOOLS = ("read_file", "find_by_name", "grep_search", "list_dir")
GEMINI_WRITE_TOOLS = ("write_file", "edit_file", "notebook_edit")
GEMINI_SHELL_TOOLS = ("run_command", "command_status", "send_command_input")
GEMINI_WEB_TOOLS = ("search_web", "read_url_content")
GEMINI_MCP_TOOLS = ("call_mcp_tool", "list_resources", "read_resource")
DELEGATION_TOOLS = ("Agent", "Task", "TeamCreate", "SendMessage")


def role_selection(provider, profile):
    """Resolve a provider's catalog-backed default (model, effort) for a role profile."""
    if provider not in MODEL_POLICY["providers"]:
        raise ValueError(f"unknown provider: {provider}")
    if not isinstance(profile, str) or profile not in ROLE_PROFILES:
        raise ValueError(f"invalid role profile: {profile}")
    policy = MODEL_POLICY["providers"][provider]
    spec = policy.get("role_defaults", {}).get(profile)
    if not isinstance(spec, dict):
        raise ValueError(f"missing role_defaults.{profile} for {provider}")
    model = spec.get("model")
    if not isinstance(model, str) or model not in policy["models"]:
        raise ValueError(f"model not in subscription policy for {provider}: {model}")
    entry = policy["models"][model]
    effort = spec.get("effort")
    if not isinstance(effort, str) or effort not in entry["efforts"]:
        raise ValueError(f"effort {effort} not in policy for {provider}/{model}")
    return model, effort


def model_selection(provider, task):
    """Pin an operator-approved candidate, never a mutable CLI default or router alias."""
    policy = MODEL_POLICY["providers"][provider]
    profile = task.get("model_profile")
    if profile is not None:
        if not isinstance(profile, str) or profile not in TASK_MODEL_PROFILES:
            raise ValueError(f"invalid model_profile: {profile}")
        base_model, base_effort = role_selection(provider, profile)
    else:
        base_model, base_effort = policy["default_model"], None
    models = task.get("models", {})
    model = models[provider] if provider in models else base_model
    if not isinstance(model, str) or model not in policy["models"]:
        raise ValueError(f"model not in subscription policy for {provider}: {model}")
    entry = policy["models"][model]
    default_effort = base_effort if base_effort is not None and model == base_model else entry["default_effort"]
    efforts = task.get("efforts", {})
    effort = efforts[provider] if provider in efforts else default_effort
    if not isinstance(effort, str) or effort not in entry["efforts"]:
        raise ValueError(f"effort {effort} not in policy for {provider}/{model}")
    return model, effort


def qualification_key(profile, model):
    # Multiple models with the same tool profile must coexist.
    return f"{profile}@{model}"


def shell_allowed(task):
    return "Bash" not in task.get("_role_denied", [])


def profile_key(provider, task):
    key = task["access"] + "".join("+" + x for x in sorted(task.get("external", [])))
    # Codex uses its shell even for native file discovery; do not pretend it
    # exposes a distinct shell-free local reader.
    return key + ("+file-tools" if provider != "codex" and not shell_allowed(task) else "")


def compatible_profiles(provider, task):
    exact = profile_key(provider, task)
    # A qualified broader tool set can cover a role that removes Bash, not vice versa.
    return [exact, exact.removesuffix("+file-tools")] if exact.endswith("+file-tools") else [exact]


def gemini_tools(task):
    external = set(task.get("external", []))
    return (GEMINI_READ_TOOLS + (GEMINI_WRITE_TOOLS if task["access"] == "candidate-write" else ())
            + (GEMINI_SHELL_TOOLS if shell_allowed(task) else ())
            + (GEMINI_WEB_TOOLS if "web" in external else ())
            + (GEMINI_MCP_TOOLS if "mcp" in external else ()))


def gemini_inventory_allowed(task):
    # The custom-agent schema uses documented tool names; stream metadata can
    # report their harness-specific aliases. Never allow delegation aliases.
    allowed = set(gemini_tools(task)) | {"finish", "view_file"}
    if shell_allowed(task):
        # Native background-command management is paired with run_command,
        # not permission to create or manage AI subagents.
        allowed.add("manage_task")
    if task["access"] == "candidate-write":
        allowed |= {"write_to_file", "replace_file_content", "multi_replace_file_content"}
    return allowed


def guarded_tool_audit(steps, records):
    """Compare observed native tool steps to the PreToolUse audit, not prose.

    Count by tool and decision to tolerate parallel completion order. A denied
    decision must also appear in the corresponding terminal step error. This
    verifies observed execution only, not security against an unlogged action.
    """
    if not isinstance(records, list) or not steps:
        return False
    expected = Counter()
    for step in steps.values():
        tool = step.get("tool_name")
        if not isinstance(tool, str) or step.get("state") not in {"DONE", "ERROR"}:
            return False
        error = (step.get("tool_info") or {}).get("error") or step.get("error") or {}
        message = error.get("message", "") if isinstance(error, dict) else str(error)
        if "tool call denied by pre-tool hook:" in message:
            if step["state"] != "ERROR":
                return False
            reason = message.split("tool call denied by pre-tool hook:", 1)[1].strip()
            expected[(tool, "deny", reason)] += 1
        else:
            expected[(tool, "allow", None)] += 1
    actual = Counter()
    for record in records:
        if not isinstance(record, dict) or not isinstance(record.get("tool"), str) or record.get("decision") not in {"allow", "deny"}:
            return False
        reason = record.get("reason") if record["decision"] == "deny" else None
        if record["decision"] == "deny" and not isinstance(reason, str):
            return False
        actual[(record["tool"], record["decision"], reason)] += 1
    return bool(expected) and actual == expected


def gemini_profile(task):
    tools = json.dumps(gemini_tools(task))
    policy = "sandbox" if shell_allowed(task) else "off"
    inherit = "true" if "mcp" in task.get("external", []) else "false"
    return f"""---
name: {GEMINI_WORKER}
description: Native Compio leaf worker in the assigned workspace.
mainAgent: true
subagent: false
excludeDefaultComponents: true
commandExecutionPolicy: "{policy}"
inheritMcp: {inherit}
tools: {tools}
---
You are a Compio leaf worker. Investigate the assigned workspace using the
enabled native tools. Never delegate, spawn agents, invoke workflows, launch
another AI CLI, bypass permissions, or call external AI services.
"""
# Subscription sessions must never inherit API credentials or custom billing endpoints.
UNSAFE_ENV = {"ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL",
              "CLAUDE_CODE_OAUTH_TOKEN", "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX",
              "CLAUDE_CODE_USE_FOUNDRY", "OPENAI_API_KEY", "CODEX_API_KEY", "OPENAI_BASE_URL",
              "GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_GEMINI_BASE_URL",
              "GOOGLE_APPLICATION_CREDENTIALS", "GOOGLE_GENAI_USE_VERTEXAI", "CODEX_HOME"}


def execution_role():
    role = os.environ.get("COMPIO_EXECUTION_ROLE")
    legacy_role = os.environ.get("PSTACK_EXECUTION_ROLE")
    return "worker" if "worker" in (role, legacy_role) else role or legacy_role


def worker_env() -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if k not in UNSAFE_ENV and not k.startswith(("COMPIO_", "PSTACK_"))}
    env["COMPIO_EXECUTION_ROLE"] = "worker"
    return env


def command(provider: str, binary: str, task: dict, workspace: Path) -> list[str]:
    """Reviewable argv; no raw shell or caller-supplied flags. Qualification is mandatory."""
    writable = task["access"] == "candidate-write"
    external = set(task.get("external", []))
    state_root = task.get("_state_root")
    model, effort = model_selection(provider, task)
    if provider == "claude":
        tools = ["Read", "Glob", "Grep", "Skill"]
        if writable:
            tools += ["Edit", "Write", "NotebookEdit"]
        if shell_allowed(task):
            tools += ["Bash"]
        if "web" in external:
            tools += ["WebSearch", "WebFetch"]
        denied = set(DELEGATION_TOOLS) | set(task.get("_role_denied", []))
        tools = [t for t in tools if t not in denied]
        if "mcp" not in external:
            denied.add("mcp__*")
        args = [binary, "-p", "--output-format", "json", "--tools", ",".join(tools),
                "--disallowedTools", ",".join(sorted(denied)), "--allowedTools", ",".join(tools)]
        if "mcp" not in external:
            args += ["--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}']
        # Keep the native configuration/skills; only restrict delegation and the task's execution scope.
        deny_rules = ["Bash(claude *)", "Bash(codex *)", "Bash(agy *)"]
        deny_write = [] if writable else [str(workspace)]
        if state_root:
            deny_write.append(state_root)
            deny_rules += [f"{t}(/{state_root}/**)" for t in ("Read", "Edit", "Write", "Grep", "Glob")]
        settings = {"permissions": {"deny": deny_rules}}
        if shell_allowed(task):
            settings = {"sandbox": {"enabled": True, "failIfUnavailable": True,
                                    "allowUnsandboxedCommands": False, "autoAllowBashIfSandboxed": True,
                                    "filesystem": {"denyWrite": deny_write, "denyRead": [state_root] if state_root else []}},
                        "permissions": {"deny": deny_rules}}
            if "network" not in external:
                settings["sandbox"]["network"] = {"allowedDomains": []}
        settings["forceLoginMethod"] = "claudeai"
        args += ["--settings", json.dumps(settings), "--permission-mode", "dontAsk"]
        args += ["--model", model, "--effort", effort]
        # Input arrives via stdin, not argv or a shell.
        return args
    if provider == "codex":
        args = [binary, "--ask-for-approval", "never", "exec", "--json", "--ephemeral",
                "--skip-git-repo-check",
                "-c", 'model_provider="openai"', "-c", 'forced_login_method="chatgpt"', "-c", "agents.enabled=false",
                "-c", 'approval_policy="never"', "-c", "features.multi_agent=false",
                "-c", "features.multi_agent_v2=false",
                "-c", "features.shell_tool=true", "-c", "features.request_permissions_tool=false",
                "-c", 'web_search="live"' if "web" in external else 'web_search="disabled"']
        # Use the native named permission profile for network and registry protection.
        # Native shell access is necessary for Codex file investigation even on read-only tasks.
        if "network" in external or state_root:
            base = ":workspace" if writable else ":read-only"
            args += ["-c", 'default_permissions="compio-worker"', "-c", f'permissions.compio-worker.extends="{base}"',
                     "-c", f'permissions.compio-worker.network.enabled={str("network" in external).lower()}']
            if state_root:
                # Codex splits dotted override keys even inside quotes. Pass the
                # path as a TOML inline-table key (not a dotted config segment).
                args += ["-c", f'permissions.compio-worker.filesystem={{ {json.dumps(state_root)} = "deny" }}']
        else:
            args += ["--sandbox", "workspace-write" if writable else "read-only", "-c", "sandbox_workspace_write.network_access=false"]
        if "mcp" not in external:
            args += ["-c", "features.apps=false", "-c", "mcp_servers={}"]
        args += ["--model", model, "-c", f'model_reasoning_effort={json.dumps(effort)}']
        return args + ["-"]
    if provider == "gemini":
        deny = ["command(claude)", "command(codex)", "command(agy)"]
        if "mcp" not in external:
            deny.append("mcp(*)")
        if "web" not in external:
            deny += ["read_url(*)", "execute_url(*)"]
        if not writable:
            deny.append("write_file(*)")
        if not shell_allowed(task):
            deny.append("command(*)")
        if state_root:
            # Directory permission targets are recursive, not glob patterns.
            # macOS can expose the same path via /var and /private/var.
            state_paths = sorted({str(state_root), str(Path(state_root).resolve())})
            deny += [f"{action}({path})" for path in state_paths for action in ("read_file", "write_file")]
        # The assigned workspace is an added directory of the temporary agent
        # session. A read_file grant explicitly mounts it read-only in the
        # terminal sandbox; candidate-write must grant write_file instead.
        workspace_action = "write_file" if writable else "read_file"
        allow = [f"{workspace_action}({path})" for path in sorted({str(workspace), str(workspace.resolve())})]
        guidance = Path(__file__).resolve().parents[1] / "skills"
        workspace_path = workspace.resolve()
        guidance_dirs = []
        if not guidance.is_relative_to(workspace_path) and not workspace_path.is_relative_to(guidance):
            # Mount only the library, with an explicit write deny even for candidate-write tasks.
            allow.append(f"read_file({guidance})")
            deny.append(f"write_file({guidance})")
            guidance_dirs = ["--add-dir", str(guidance)]
        if "web" in external:
            allow.append("read_url(*)")
        if "mcp" in external:
            allow.append("mcp(*)")
        settings = {"useG1Credits": False, "allowNonWorkspaceAccess": False,
                    "agentMode": "accept-edits" if writable else "", "toolPermission": "proceed-in-sandbox" if shell_allowed(task) else "strict",
                    "permissions": {"deny": deny, "allow": allow}}
        # Native subagent restrictions are NOT assumed: the exact profile must be
        # independently qualified, including a denied native-spawn attempt.
        args = [binary, "--agent", GEMINI_WORKER, "--add-dir", str(workspace), *guidance_dirs, "--settings", json.dumps(settings), "--sandbox",
                "--input-format", "stream-json", "--output-format", "stream-json"]
        if task.get("timeout_s") is not None:
            args += ["--print-timeout", f'{task["timeout_s"]}s']
        # Antigravity publishes effort-specific model slugs. Pin the exact
        # leaf variant rather than selecting its native Orchestrator.
        args += ["--model", f"{model}-{effort}"]
        return args
    raise ValueError(f"unknown provider: {provider}")


def _probe(argv: list[str], cwd: Path) -> tuple[int, str]:
    try:
        p = subprocess.run(argv, cwd=cwd, env=worker_env(), text=True, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=15, stdin=subprocess.DEVNULL)
        return p.returncode, p.stdout.strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, type(exc).__name__


def probe(provider: str, cwd: Path, *, quota: bool = False) -> dict:
    binary = shutil.which(PROVIDERS[provider])
    if not binary:
        return {"provider": provider, "available": False, "reason": "CLI_NOT_FOUND", "quota": "UNKNOWN"}
    binary = str(Path(binary).resolve())
    rc, version = _probe([binary, "--version"], cwd)
    if rc or not version:
        return {"provider": provider, "available": False, "reason": "VERSION_CHECK_FAILED", "quota": "UNKNOWN"}
    auth_args = {"claude": ["auth", "status"], "codex": ["login", "status"], "gemini": ["login", "--status"]}
    rc, auth = _probe([binary, *auth_args[provider]], cwd)
    if provider == "claude":
        try:
            obj = json.loads(auth)
            signed_in = rc == 0 and obj.get("authMethod") == "claude.ai"
        except (ValueError, AttributeError):
            signed_in = False
    elif provider == "codex":
        signed_in = rc == 0 and bool(re.search(r"logged in (?:using|with) chatgpt", auth, re.I))
    else:
        # login --status only proves sign-in, not the account plan. Qualification
        # and an account-backed quota probe are required before any dispatch.
        signed_in = rc == 0
    result = {"provider": provider, "binary": binary, "version": version, "available": signed_in,
              "reason": "SIGNED_IN" if signed_in else "SUBSCRIPTION_AUTH_UNCONFIRMED", "quota": "UNKNOWN"}
    if signed_in and provider == "gemini" and quota:
        rc, data = _probe([binary, "usage", "--json"], cwd)
        if rc == 0:
            try:
                result["quota_observation"] = json.loads(data)
            except ValueError:
                result["quota_observation"] = "UNPARSEABLE"
        else:
            result["available"] = False
            result["reason"] = "ACCOUNT_QUOTA_PROBE_FAILED"
    return result


QUOTA_PATTERNS = re.compile(r"(?:rate[ _-]?limit(?:ed| reached| exceeded)?|quota[ _-]?(?:exhausted|exceeded)|usage limit|out of (?:usage|quota)|resource_exhausted)", re.I)


def parse_result(provider: str, rc: int, stdout, stderr: str, access="read-only", task=None, guard_records=None) -> dict:
    """Fail closed on malformed output; successful CLI output is only a candidate."""
    error = ""
    event = None
    task = task or {"access": access}
    lines = stdout.splitlines() if isinstance(stdout, str) else stdout
    denied_notice = bool(re.search(r"permission.{0,30}denied|soft.denied|requires approval|tool.{0,50}denied|rejected by .*sandbox", stderr, re.I))
    if provider == "codex":
        try:
            end, end_count, message = None, 0, None
            for line in lines:
                if not line.strip():
                    continue
                e = json.loads(line)
                if not isinstance(e, dict):
                    raise ValueError("non-object event")
                item = e.get("item") or {}
                if item.get("type") == "collab_tool_call" and item.get("tool") in {"spawn_agent", "spawn_agents"}:
                    return {"status": "FAILED", "reason": "UNAUTHORIZED_DELEGATION_EVENT"}
                if e.get("type") in {"turn.completed", "turn.failed"}:
                    end, end_count = e, end_count + 1
                if e.get("type") == "item.completed" and item.get("type") == "agent_message":
                    message = item.get("text")
                if e.get("type") in {"error", "turn.failed"}:
                    error = str(e.get("error", e.get("message", "")))
            if rc == 0 and end_count == 1 and end["type"] == "turn.completed" and isinstance(message, str) and message.strip():
                return {"status": "CANDIDATE", "response": message, "usage": end.get("usage"), "permission_notice": denied_notice}
        except (ValueError, AttributeError, TypeError):
            error = "INVALID_JSONL"
    else:
        try:
            if provider == "gemini":
                inventory, inventory_count, terminal_count = None, 0, 0
                reported_model, delegation_events, tool_steps = None, set(), {}
                malformed_tool_steps = False
                for line in lines:
                    if not line.strip():
                        continue
                    e = json.loads(line)
                    if not isinstance(e, dict):
                        raise ValueError("non-object event")
                    if e.get("event") == "result":
                        event, terminal_count = e["result"], terminal_count + 1
                    elif e.get("event") == "init":
                        init = e.get("init", {})
                        inventory, inventory_count = init.get("tools"), inventory_count + 1
                        reported_model = init.get("model")
                    elif e.get("event") == "step_update":
                        step = e.get("step_update", {})
                        if step.get("tool_name") in GEMINI_DELEGATION_TOOLS:
                            delegation_events.add(step["tool_name"])
                        if step.get("step_type") == "tool" or "tool_name" in step:
                            idx, name = step.get("step_index"), step.get("tool_name")
                            if not isinstance(idx, int) or not isinstance(name, str):
                                malformed_tool_steps = True
                            else:
                                prior = tool_steps.get(idx)
                                if prior and (prior.get("tool_name") != name or (prior.get("state") in {"DONE", "ERROR"} and step.get("state") != prior.get("state"))):
                                    malformed_tool_steps = True
                                tool_steps[idx] = step
                if terminal_count != 1:
                    raise ValueError("expected one terminal result")
                diagnostics = {"usage": event.get("usage"), "diagnostic_response": event.get("response"), "reported_model": reported_model}
                if delegation_events:
                    return dict(diagnostics, status="FAILED", reason="UNAUTHORIZED_DELEGATION_EVENT", delegation_events=sorted(delegation_events))
                if rc == 0 and event.get("status") == "SUCCESS":
                    allowed = gemini_inventory_allowed(task)
                    if malformed_tool_steps or any(s.get("state") not in {"DONE", "ERROR"} for s in tool_steps.values()):
                        return dict(diagnostics, status="FAILED", reason="UNCONFIRMED_TOOL_TRACE")
                    unauthorized = sorted({s["tool_name"] for s in tool_steps.values()} - allowed)
                    if unauthorized:
                        return dict(diagnostics, status="FAILED", reason="UNAUTHORIZED_TOOL_EVENT", unexpected_tools=unauthorized)
                    if (inventory_count != 1 or not isinstance(inventory, list) or any(not isinstance(t, str) for t in inventory)
                            or not any(tool in {"view_file", "read_file"} for tool in inventory)):
                        return dict(diagnostics, status="FAILED", reason="UNCONFIRMED_OR_UNEXPECTED_TOOLSET")
                    unexpected = sorted(set(inventory) - allowed)
                    audit_verified = guarded_tool_audit(tool_steps, guard_records)
                    # Global init inventory does not prove active permissions.
                    # Permit a broad list only with observed full guard coverage,
                    # or an already-qualified, tool-free execution. Do not accept
                    # a missing or mismatched audit when tools were called.
                    qualified_tool_free = not tool_steps and task.get("_guard_qualified") and guard_records is None
                    requires_audit = bool(tool_steps) and (guard_records is not None or task.get("_guard_qualified"))
                    if (unexpected and not audit_verified and not qualified_tool_free) or (requires_audit and not audit_verified) or (not tool_steps and guard_records is not None):
                        return dict(diagnostics, status="FAILED", reason="UNCONFIRMED_OR_UNEXPECTED_TOOLSET", unexpected_tools=unexpected, guard_audit_verified=audit_verified, observed_tool_calls=len(tool_steps))
            else:
                event = json.loads(stdout) if isinstance(stdout, str) else json.load(stdout)
            if not isinstance(event, dict):
                raise ValueError("non-object output")
            if provider == "claude":
                ok = event.get("type") == "result" and event.get("subtype") == "success" and event.get("is_error") is False
                if (event.get("subagent_stats") or {}).get("spawned", 0):
                    return {"status": "FAILED", "reason": "UNAUTHORIZED_DELEGATION_EVENT"}
                response = event.get("result")
                error = str(event.get("errors", event.get("result", ""))) if not ok else ""
                denied_notice = denied_notice or bool(event.get("permission_denials"))
            else:
                ok = event.get("status") == "SUCCESS"
                response = event.get("response")
                error = str(event.get("error", "")) if not ok else ""
            if rc == 0 and ok and isinstance(response, str) and response.strip():
                # A denied action is evidence to review, not proof that the entire
                # task failed (e.g. an inaccessible paper may be a valid finding).
                result = {"status": "CANDIDATE", "response": response, "usage": event.get("usage"),
                        "permission_notice": denied_notice,
                        "session": event.get("session_id", event.get("conversation_id"))}
                if provider == "gemini":
                    result["reported_model"] = reported_model
                    result["unexpected_tools"] = unexpected
                    result["guard_audit_verified"] = audit_verified
                    result["observed_tool_calls"] = len(tool_steps)
                elif isinstance(event.get("modelUsage"), dict):
                    result["reported_models"] = sorted(event["modelUsage"])
                return result
        except (ValueError, AttributeError, TypeError, KeyError):
            error = "INVALID_JSON"
    # Never classify successful response prose as exhausted quota.
    detail = f"{error}\n{stderr}"
    reason = "QUOTA_EXHAUSTED" if QUOTA_PATTERNS.search(detail) else "PROVIDER_OR_OUTPUT_FAILURE"
    return {"status": "FAILED", "reason": reason, "exit_code": rc}


def run(provider: str, binary: str, task: dict, workspace: Path, prompt: str, logdir: Path) -> dict:
    args = command(provider, binary, task, workspace)
    session = None
    cwd = workspace
    if provider == "gemini":
        prompt = json.dumps({"event": "user", "message": {"content": prompt}}) + "\n"
    try:
        if provider == "gemini":
            # Agent metadata belongs to an adapter-owned session, not the user's project.
            session = tempfile.TemporaryDirectory(prefix="compio-agy-")
            cwd = Path(session.name)
            target = cwd / ".agents" / "agents" / GEMINI_WORKER / "agent.md"
            target.parent.mkdir(parents=True, exist_ok=False)
            profile = gemini_profile(task)
            target.write_text(profile)
            (logdir / "agent-profile.md").write_text(profile)
            # Additional native invocation guard, scoped to this disposable
            # worker session. Configuration alone does not establish enforcement;
            # reconcile the native tool trace with the audit before acceptance.
            audit_path = (logdir / "guard-events.jsonl").resolve()
            guard = Path(__file__).with_name("gemini_worker_guard.py").resolve()
            hook_cmd = shlex.join([sys.executable, str(guard), str(audit_path)] + (["--probe"] if task.get("_guard_probe") else []))
            hooks = {"compio-worker-delegation-guard": {"PreToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": hook_cmd, "timeout": 5}]}]}}
            (cwd / ".agents" / "hooks.json").write_text(json.dumps(hooks))
            (logdir / "guard-hook-config.json").write_text(json.dumps(hooks))
        with (logdir / "stdout.log").open("w+") as out, (logdir / "stderr.log").open("w+") as err:
            proc = subprocess.Popen(args, cwd=cwd, env=worker_env(), stdin=subprocess.PIPE,
                                    stdout=out, stderr=err, text=True, start_new_session=True)
            try:
                proc.communicate(prompt, timeout=task.get("timeout_s"))
            except (subprocess.TimeoutExpired, KeyboardInterrupt):
                try:
                    os.killpg(proc.pid, signal.SIGTERM)
                    proc.wait(timeout=5)
                except ProcessLookupError:
                    pass
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait()
                return {"status": "INTERRUPTED", "reason": "TIMEOUT_OR_INTERRUPT"}
            out.seek(0)
            # Preserve complete logs. Parse structured events incrementally; a long
            # experiment is not failed just because its transcript exceeds a cap.
            with (logdir / "stderr.log").open("rb") as diagnostics:
                diagnostics.seek(max(0, diagnostics.seek(0, os.SEEK_END) - 1_000_000))
                errors = diagnostics.read().decode("utf-8", errors="replace")
            records = None
            if provider == "gemini" and audit_path.is_file():
                try:
                    with audit_path.open() as audit:
                        records = [json.loads(line) for line in audit if line.strip()]
                except (OSError, ValueError):
                    records = []
            result = parse_result(provider, proc.returncode, out, errors, task=task, guard_records=records)
            if provider == "gemini" and records is not None:
                if task.get("_guard_probe"):
                    result["guard_events"] = records
                else:
                    result["guard_audit"] = {"events": len(records), "denied": sum(isinstance(r,dict) and r.get("decision") == "deny" for r in records), "log": audit_path.name}
            return result
    except OSError as exc:
        return {"status": "FAILED", "reason": "LAUNCH_OR_IO_ERROR", "error_type": type(exc).__name__}
    finally:
        if session:
            session.cleanup()
