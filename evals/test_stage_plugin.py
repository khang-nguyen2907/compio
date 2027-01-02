"""Tests for multi-provider plugin staging in scripts/stage_plugin.py."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import stage_plugin  # noqa: E402
import validate  # noqa: E402


EXPECTED_AGENTS = {
    "biology-reviewer",
    "code-explorer",
    "code-reviewer",
    "code-worker",
    "data-worker",
    "evaluation-reviewer",
    "experiment-worker",
    "literature-worker",
    "novelty-reviewer",
    "paper-analyst",
    "reproducibility-reviewer",
    "scope-reviewer",
}
WRITABLE_AGENTS = {"code-worker", "experiment-worker"}
NO_SHELL_AGENTS = {"code-explorer", "paper-analyst"}
EXTERNAL_RESEARCH_AGENTS = {"literature-worker", "novelty-reviewer", "biology-reviewer"}
FLASH_AGENTS = {
    "scope-reviewer",
    "code-explorer",
    "literature-worker",
}
PRO_AGENTS = EXPECTED_AGENTS - FLASH_AGENTS
FORBIDDEN_DELEGATION_TOOLS = {
    "invoke_subagent",
    "swarm",
    "send_message",
    "run_workflow",
    "schedule",
    "Agent",
    "Task",
    "TeamCreate",
    "SendMessage",
}


def parse_frontmatter_and_body(path: Path) -> tuple[dict[str, object], str]:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    assert text.startswith("---\n"), f"missing frontmatter in {path}"
    end = text.find("\n---\n", 4)
    assert end >= 0, f"unterminated frontmatter in {path}"
    meta: dict[str, object] = {}
    active_list: str | None = None
    for raw in text[4:end].splitlines():
        if not raw.strip():
            continue
        if raw.startswith("  - ") and active_list:
            items = meta.setdefault(active_list, [])
            assert isinstance(items, list)
            items.append(raw[4:].strip().strip('"\''))
            continue
        key, sep, value = raw.partition(":")
        assert sep == ":", f"unexpected line in {path}: {raw!r}"
        key = key.strip()
        value = value.strip()
        if not value:
            meta[key] = []
            active_list = key
        else:
            meta[key] = json.loads(value) if value.startswith('"') and value.endswith('"') else value
            active_list = None
    return meta, text[end + len("\n---\n"):]


class TestStagePlugin(unittest.TestCase):
    def setUp(self) -> None:
        self.policy = json.loads((ROOT / "assets" / "model-policy.json").read_text(encoding="utf-8"))
        self.canonical = {
            path.stem: stage_plugin.parse_canonical_agent(path)
            for path in sorted((ROOT / "agents").glob("*.md"))
        }
        self.assertEqual(set(self.canonical), EXPECTED_AGENTS)

    def _run_stage(self, dest: Path, *extra_args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "stage_plugin.py"), str(dest), *extra_args],
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=30,
        )

    def test_portable_target_and_default_compatibility(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest_default = Path(tmp) / "default-pkg"
            res = self._run_stage(dest_default)
            self.assertEqual(res.returncode, 0, res.stderr)
            for rel in (
                ".claude-plugin/plugin.json",
                ".claude-plugin/marketplace.json",
                ".codex-plugin/plugin.json",
                "plugin.json",
                "skills/research-engineering-mode/SKILL.md",
                "agents/code-worker.md",
            ):
                self.assertTrue((dest_default / rel).is_file(), f"missing {rel}")
            self.assertEqual(
                (dest_default / "agents" / "code-worker.md").read_text(encoding="utf-8"),
                (ROOT / "agents" / "code-worker.md").read_text(encoding="utf-8"),
            )

            dest_explicit = Path(tmp) / "portable-pkg"
            res_explicit = self._run_stage(dest_explicit, "--target", "portable")
            self.assertEqual(res_explicit.returncode, 0, res_explicit.stderr)
            self.assertTrue((dest_explicit / ".claude-plugin" / "plugin.json").is_file())
            self.assertTrue((dest_explicit / ".codex-plugin" / "plugin.json").is_file())
            self.assertEqual(len(list((dest_explicit / "agents").glob("*.md"))), 12)

    def test_claude_target(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "claude-pkg"
            res = self._run_stage(dest, "--target", "claude")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertFalse((dest / ".codex-plugin").exists())
            self.assertTrue((dest / ".claude-plugin" / "plugin.json").is_file())
            self.assertTrue((dest / "plugin.json").is_file())

            canonical_marketplace = json.loads(
                (ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
            )
            self.assertTrue(canonical_marketplace["plugins"])
            self.assertTrue(
                all("policy" in entry for entry in canonical_marketplace["plugins"]),
                "expected canonical marketplace.json plugin entries to include policy",
            )
            staged_marketplace = json.loads(
                (dest / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
            )
            expected_claude_marketplace = {
                **canonical_marketplace,
                "plugins": [
                    {k: v for k, v in entry.items() if k != "policy"}
                    for entry in canonical_marketplace["plugins"]
                ],
            }
            self.assertEqual(staged_marketplace, expected_claude_marketplace)
            for other_target in ("codex", "portable"):
                other_dest = Path(tmp) / f"{other_target}-pkg"
                other_res = self._run_stage(other_dest, "--target", other_target)
                self.assertEqual(other_res.returncode, 0, other_res.stderr)
                other_marketplace = json.loads(
                    (other_dest / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8")
                )
                self.assertEqual(other_marketplace, canonical_marketplace, other_target)

            staged_agents = sorted((dest / "agents").glob("*.md"))
            self.assertEqual({p.stem for p in staged_agents}, EXPECTED_AGENTS)
            self.assertEqual(len(EXTERNAL_RESEARCH_AGENTS), 3)
            self.assertEqual(len(EXPECTED_AGENTS - EXTERNAL_RESEARCH_AGENTS), 9)

            for path in staged_agents:
                role = path.stem
                meta, body = parse_frontmatter_and_body(path)
                profile = self.policy["agent_profiles"][role]
                expected = self.policy["providers"]["claude"]["role_defaults"][profile]
                self.assertEqual(meta["name"], role)
                self.assertEqual(meta["model"], expected["model"])
                self.assertEqual(meta["effort"], expected["effort"])
                canonical_tools = [
                    tool.strip()
                    for tool in str(self.canonical[role]["disallowed_raw"]).split(",")
                    if tool.strip()
                ]
                staged_tools = [
                    tool.strip()
                    for tool in str(meta.get("disallowedTools", "")).split(",")
                    if tool.strip()
                ]
                if role in EXTERNAL_RESEARCH_AGENTS:
                    self.assertEqual(staged_tools, canonical_tools, role)
                    for ext_deny in ("WebSearch", "WebFetch", "mcp__*"):
                        self.assertNotIn(ext_deny, staged_tools, f"{role}: {ext_deny}")
                else:
                    expected_tools = list(dict.fromkeys([*canonical_tools, "WebSearch", "WebFetch", "mcp__*"]))
                    self.assertEqual(staged_tools, expected_tools, role)
                canonical_skills = self.canonical[role]["skills"]
                if canonical_skills:
                    self.assertEqual(meta.get("skills"), canonical_skills)
                else:
                    self.assertNotIn("skills", meta)
                self.assertEqual(body, self.canonical[role]["body"])

            # Explicit spot checks required by contract.
            scope_meta, _ = parse_frontmatter_and_body(dest / "agents" / "scope-reviewer.md")
            self.assertEqual((scope_meta["model"], scope_meta["effort"]), ("claude-haiku-5-5", "high"))
            reviewer_meta, _ = parse_frontmatter_and_body(dest / "agents" / "code-reviewer.md")
            self.assertEqual((reviewer_meta["model"], reviewer_meta["effort"]), ("claude-sonnet-5-6", "medium"))
            worker_meta, _ = parse_frontmatter_and_body(dest / "agents" / "code-worker.md")
            self.assertEqual((worker_meta["model"], worker_meta["effort"]), ("claude-sonnet-5-6", "high"))

    def test_gemini_target(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "gemini-pkg"
            res = self._run_stage(dest, "--target", "gemini")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertFalse((dest / ".claude-plugin").exists())
            self.assertFalse((dest / ".codex-plugin").exists())
            self.assertTrue((dest / "plugin.json").is_file())

            staged_agents = sorted((dest / "agents").glob("*.md"))
            self.assertEqual({p.stem for p in staged_agents}, EXPECTED_AGENTS)

            for path in staged_agents:
                role = path.stem
                meta, body = parse_frontmatter_and_body(path)
                self.assertEqual(meta["name"], role)
                self.assertEqual(meta["subagent"], "true")
                self.assertEqual(meta["mainAgent"], "false")
                expected_tier = "flash" if role in FLASH_AGENTS else "pro"
                self.assertIn(role, FLASH_AGENTS | PRO_AGENTS)
                self.assertEqual(meta["model"], expected_tier, role)

                expected_policy = "off" if role in NO_SHELL_AGENTS else "sandbox"
                self.assertEqual(meta["commandExecutionPolicy"], expected_policy, role)
                expected_inherit_mcp = "true" if role in EXTERNAL_RESEARCH_AGENTS else "false"
                self.assertEqual(meta["inheritMcp"], expected_inherit_mcp, role)

                tools = json.loads(str(meta["tools"]))
                self.assertIsInstance(tools, list)
                tool_set = set(tools)
                self.assertEqual("write_file" in tool_set, role in WRITABLE_AGENTS, role)
                self.assertEqual("run_command" in tool_set, role not in NO_SHELL_AGENTS, role)
                for ext_tool in ("search_web", "read_url_content", "call_mcp_tool", "list_resources", "read_resource"):
                    self.assertEqual(ext_tool in tool_set, role in EXTERNAL_RESEARCH_AGENTS, f"{role}: {ext_tool}")
                self.assertTrue(
                    FORBIDDEN_DELEGATION_TOOLS.isdisjoint(tool_set),
                    f"{role} leaked delegation tools: {FORBIDDEN_DELEGATION_TOOLS & tool_set}",
                )
                self.assertEqual(body, self.canonical[role]["body"])

            # Explicit spot checks required by contract.
            for pro_role in ("data-worker", "paper-analyst"):
                meta, _ = parse_frontmatter_and_body(dest / "agents" / f"{pro_role}.md")
                self.assertEqual(meta["model"], "pro", pro_role)
            for flash_role in ("code-explorer", "literature-worker"):
                meta, _ = parse_frontmatter_and_body(dest / "agents" / f"{flash_role}.md")
                self.assertEqual(meta["model"], "flash", flash_role)

            local_agy = Path.home() / ".local" / "bin" / "agy"
            agy_bin = shutil.which("agy") or (str(local_agy) if local_agy.is_file() else None)
            if agy_bin:
                val = subprocess.run(
                    [agy_bin, "plugin", "validate", str(dest), "--strict"],
                    cwd=ROOT,
                    text=True,
                    capture_output=True,
                    timeout=30,
                )
                if val.returncode != 0 and "--strict" in val.stderr:
                    val = subprocess.run(
                        [agy_bin, "plugin", "validate", str(dest)],
                        cwd=ROOT,
                        text=True,
                        capture_output=True,
                        timeout=30,
                    )
                self.assertEqual(val.returncode, 0, f"{val.stdout}\n{val.stderr}")
                self.assertIn("skills 54", val.stdout)
                self.assertIn("agents 12", val.stdout)

    def test_codex_target(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "codex-pkg"
            res = self._run_stage(dest, "--target", "codex")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue((dest / ".codex-plugin" / "plugin.json").is_file())
            self.assertTrue((dest / ".claude-plugin" / "marketplace.json").is_file())
            self.assertFalse((dest / ".claude-plugin" / "plugin.json").exists())
            self.assertFalse((dest / "agents").exists())
            self.assertTrue((dest / "skills" / "research-engineering-mode" / "SKILL.md").is_file())

            toml_files = sorted((dest / "codex-agents").glob("*.toml"))
            self.assertEqual({p.stem for p in toml_files}, EXPECTED_AGENTS)

            for path in toml_files:
                role = path.stem
                parsed = tomllib.loads(path.read_text(encoding="utf-8"))
                profile = self.policy["agent_profiles"][role]
                expected = self.policy["providers"]["codex"]["role_defaults"][profile]
                self.assertEqual(parsed["name"], role)
                self.assertEqual(parsed["description"], self.canonical[role]["description"])
                self.assertEqual(parsed["model"], expected["model"])
                self.assertEqual(parsed["model_reasoning_effort"], expected["effort"])
                expected_sandbox = "workspace-write" if role in WRITABLE_AGENTS else "read-only"
                self.assertEqual(parsed["sandbox_mode"], expected_sandbox, role)
                expected_web_search = "live" if role in EXTERNAL_RESEARCH_AGENTS else "disabled"
                self.assertEqual(parsed["web_search"], expected_web_search, role)
                instructions = parsed["developer_instructions"]
                self.assertIsInstance(instructions, str)
                self.assertTrue(instructions.strip())
                self.assertIn("No recursive delegation", instructions)
                for skill in self.canonical[role]["skills"]:
                    self.assertIn(skill, instructions)

            # Explicit spot checks required by contract.
            for role, expected_pair in (
                ("data-worker", ("gpt-6.2-sol", "high")),
                ("paper-analyst", ("gpt-6.2-sol", "high")),
                ("code-explorer", ("gpt-6.1-terra", "medium")),
                ("literature-worker", ("gpt-6.1-terra", "medium")),
                ("scope-reviewer", ("gpt-6.1-terra", "high")),
            ):
                parsed = tomllib.loads((dest / "codex-agents" / f"{role}.toml").read_text(encoding="utf-8"))
                self.assertEqual((parsed["model"], parsed["model_reasoning_effort"]), expected_pair, role)

    def test_destination_safety_rejections(self) -> None:
        # Reject path inside checkout outside .compio/
        inside_checkout = ROOT / "tmp-stage-disallowed"
        res_inside = self._run_stage(inside_checkout, "--target", "portable")
        self.assertNotEqual(res_inside.returncode, 0)
        self.assertFalse(inside_checkout.exists())

        # Reject already-existing destination
        with tempfile.TemporaryDirectory() as tmp:
            existing = Path(tmp) / "already-exists"
            existing.mkdir()
            res_exists = self._run_stage(existing, "--target", "claude")
            self.assertNotEqual(res_exists.returncode, 0)

    def test_validate_model_policy_checks_agent_profiles(self) -> None:
        policy_copy = json.loads((ROOT / "assets" / "model-policy.json").read_text(encoding="utf-8"))
        del policy_copy["agent_profiles"]["code-worker"]
        policy_copy["agent_profiles"]["unknown-agent"] = "routine_review"
        policy_copy["agent_profiles"]["scope-reviewer"] = "master"
        errors: list[str] = []
        with patch.object(validate, "ERRORS", errors), \
             patch.object(validate, "load_json", return_value=policy_copy):
            validate.validate_model_policy()
        self.assertTrue(any("missing canonical agents" in err and "code-worker" in err for err in errors), errors)
        self.assertTrue(any("unknown agents" in err and "unknown-agent" in err for err in errors), errors)
        self.assertTrue(any("scope-reviewer" in err and "invalid profile" in err for err in errors), errors)

    def test_render_gemini_agent_model_tiers(self) -> None:
        role = self.canonical["paper-analyst"]
        for model, expected_tier in (
            ("gemini-helium", "flash"),
            ("gemini-4-hydrogen", "flash"),
            ("gemini-4-neon", "pro"),
            ("gemini-4-carbon", "pro"),
        ):
            with self.subTest(model=model):
                rendered = stage_plugin.render_gemini_agent(role, model)
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / "agent.md"
                    path.write_text(rendered, encoding="utf-8")
                    meta, _ = parse_frontmatter_and_body(path)
                self.assertEqual(meta["model"], expected_tier)

    def test_special_chars_escaping_across_renderers(self) -> None:
        tricky = {
            "name": "tricky-role",
            "description": 'Handles: colons, "quotes", \\backslashes\\, #comments, and """triples"""',
            "disallowed_raw": "",
            "disallowed": set(),
            "writable": False,
            "shell": False,
            "skills": [],
            "body": 'Body with """triple quotes""" and \\path\\to\\file.\n',
        }
        claude_md = stage_plugin.render_claude_agent(tricky, "claude-haiku-5-5", "high")
        gemini_md = stage_plugin.render_gemini_agent(tricky, "gemini-4-hydrogen")
        codex_toml = stage_plugin.render_codex_agent(tricky, "gpt-6-luna", "high")
        with tempfile.TemporaryDirectory() as tmp:
            cp = Path(tmp) / "c.md"
            gp = Path(tmp) / "g.md"
            cp.write_text(claude_md, encoding="utf-8")
            gp.write_text(gemini_md, encoding="utf-8")
            c_meta, c_body = parse_frontmatter_and_body(cp)
            g_meta, g_body = parse_frontmatter_and_body(gp)
            self.assertEqual(c_meta["description"], tricky["description"])
            self.assertEqual(c_meta["disallowedTools"], "WebSearch, WebFetch, mcp__*")
            self.assertEqual(g_meta["description"], tricky["description"])
            self.assertEqual(c_body, tricky["body"])
            self.assertEqual(g_body, tricky["body"])
        parsed_toml = tomllib.loads(codex_toml)
        self.assertEqual(parsed_toml["description"], tricky["description"])
        self.assertIn('"""triple quotes"""', parsed_toml["developer_instructions"])


if __name__ == "__main__":
    unittest.main()
