"""Offline deterministic tests for scripts/update_plugin.py."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import update_plugin  # noqa: E402


REAL_GIT = shutil.which("git")
EXPECTED_AGENTS = {
    "biology-reviewer.toml",
    "code-explorer.toml",
    "code-reviewer.toml",
    "code-worker.toml",
    "data-worker.toml",
    "evaluation-reviewer.toml",
    "experiment-worker.toml",
    "literature-worker.toml",
    "novelty-reviewer.toml",
    "paper-analyst.toml",
    "reproducibility-reviewer.toml",
    "scope-reviewer.toml",
}


def _write_executable(path: Path, body: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")
    path.chmod(0o755)
    return path


def _make_fake_cli(bin_dir: Path, name: str, log_path: Path, script_body: str = "") -> Path:
    code = textwrap.dedent(
        f"""\
        #!{sys.executable}
        import json, os, pathlib, sys
        argv = sys.argv[1:]
        log_path = pathlib.Path({str(log_path)!r})
        record = {{"tool": {name!r}, "argv": argv, "cwd": os.getcwd()}}
        if {name!r} == "agy" and len(argv) >= 3 and argv[:2] == ["plugin", "validate"]:
            staged = pathlib.Path(argv[2])
            record["staged_exists"] = staged.is_dir()
            record["staged_name"] = staged.name
            record["staged_parent_name"] = staged.parent.name
            # Walk up to fake_root/.compio/plugin-gemini to verify old snapshot wasn't wiped early.
            compio_dir = staged.parent.parent
            old_sentinel = compio_dir / "plugin-gemini" / "OLD_SENTINEL"
            record["old_sentinel_intact"] = old_sentinel.is_file()
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record) + "\\n")
        """
    ) + script_body + ("\n" if script_body and not script_body.endswith("\n") else "")
    return _write_executable(bin_dir / name, code)


def _read_calls(log_path: Path) -> list[dict[str, object]]:
    if not log_path.is_file():
        return []
    return [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _compio_snapshot(compio_dir: Path) -> dict[str, object]:
    if not compio_dir.exists():
        return {"exists": False, "entries": []}
    entries = []
    for entry in sorted(compio_dir.rglob("*")):
        rel = str(entry.relative_to(compio_dir))
        st = entry.lstat()
        entries.append((rel, st.st_mode, st.st_size, st.st_mtime_ns))
    return {"exists": True, "entries": entries}


class TestUpdatePlugin(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp_ctx = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp_ctx.name)
        self.fake_home = self.tmp / "home"
        self.fake_home.mkdir()
        self.fake_bin = self.tmp / "bin"
        self.fake_bin.mkdir()
        self.fake_root = self.tmp / "checkout"
        (self.fake_root / "scripts").mkdir(parents=True)
        self.codex_agents_dir = self.tmp / "codex-agents"
        self.log_path = self.tmp / "calls.jsonl"
        self._write_fake_validate(exit_code=0)
        self._make_fake_git()

    def tearDown(self) -> None:
        self._tmp_ctx.cleanup()

    def _write_fake_validate(self, exit_code: int = 0) -> None:
        validate_path = self.fake_root / "scripts" / "validate.py"
        validate_path.write_text(
            textwrap.dedent(
                f"""\
                import json, pathlib, sys
                log_path = pathlib.Path({str(self.log_path)!r})
                with log_path.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps({{"tool": "validate", "argv": sys.argv[1:]}}) + "\\n")
                if {exit_code} == 0:
                    print("PASS: fake validate")
                else:
                    print("FAIL: fake validate", file=sys.stderr)
                sys.exit({exit_code})
                """
            ),
            encoding="utf-8",
        )

    def _make_fake_git(self, *, pull_rc: int = 0, pull_err: str = "", head_sha: str = "abc1234") -> None:
        real_git_literal = repr(REAL_GIT)
        body = textwrap.dedent(
            f"""\
            import subprocess
            if argv[:2] == ["ls-files", "-z"] or (len(argv) >= 1 and argv[0] == "ls-files"):
                real_git = {real_git_literal}
                if not real_git:
                    sys.exit(127)
                res = subprocess.run([real_git, *argv], check=False)
                sys.exit(res.returncode)
            if "pull" in argv:
                if {pull_err!r}:
                    print({pull_err!r}, file=sys.stderr)
                sys.exit({pull_rc})
            if "rev-parse" in argv:
                print({head_sha!r})
                sys.exit(0)
            print(f"unexpected fake git args: {{argv}}", file=sys.stderr)
            sys.exit(99)
            """
        )
        _make_fake_cli(self.fake_bin, "git", self.log_path, body)

    def _env(self) -> dict[str, str]:
        return {
            **os.environ,
            "HOME": str(self.fake_home),
            "PATH": str(self.fake_bin),
        }

    def _run_main_inprocess(self, argv: list[str]) -> tuple[int, str, str]:
        import contextlib
        import io

        stdout_buf = io.StringIO()
        stderr_buf = io.StringIO()
        with (
            patch.dict(os.environ, self._env(), clear=False),
            patch.object(update_plugin, "ROOT", self.fake_root),
            contextlib.redirect_stdout(stdout_buf),
            contextlib.redirect_stderr(stderr_buf),
        ):
            try:
                rc = update_plugin.main(argv)
            except SystemExit as exc:
                rc = int(exc.code) if isinstance(exc.code, int) else 1
        return rc, stdout_buf.getvalue(), stderr_buf.getvalue()

    def _seed_old_snapshot(self, target: str) -> Path:
        snap = self.fake_root / ".compio" / f"plugin-{target}"
        snap.mkdir(parents=True, exist_ok=True)
        sentinel = snap / "OLD_SENTINEL"
        sentinel.write_text("previous", encoding="utf-8")
        return sentinel

    def test_script_is_executable(self) -> None:
        script = SCRIPTS / "update_plugin.py"
        mode = stat.S_IMODE(script.stat().st_mode)
        self.assertEqual(mode, 0o755)

    def test_parse_targets_matrix(self) -> None:
        valid_cases = [
            (None, ("auto", ["gemini", "codex", "claude"])),
            (["auto"], ("auto", ["gemini", "codex", "claude"])),
            (["AUTO"], ("auto", ["gemini", "codex", "claude"])),
            (["auto", "auto"], ("auto", ["gemini", "codex", "claude"])),
            (["all"], ("explicit", ["gemini", "codex", "claude"])),
            (["ALL", "all"], ("explicit", ["gemini", "codex", "claude"])),
            (["gemini"], ("explicit", ["gemini"])),
            (["codex", "gemini"], ("explicit", ["codex", "gemini"])),
            (["{codex,gemini}"], ("explicit", ["codex", "gemini"])),
            (["{ codex , gemini }"], ("explicit", ["codex", "gemini"])),
            (["codex,gemini"], ("explicit", ["codex", "gemini"])),
            (["codex,gemini", "gemini", "CODEX"], ("explicit", ["codex", "gemini"])),
        ]
        for raw, expected in valid_cases:
            with self.subTest(raw=raw):
                self.assertEqual(update_plugin.parse_targets(raw), expected)

        invalid_cases = [
            [],
            [""],
            ["   "],
            ["{}"],
            ["{ }"],
            [","],
            ["codex,"],
            [",gemini"],
            ["codex,,gemini"],
            ["{codex"],
            ["codex}"],
            ["{{codex}}"],
            ["{codex},{gemini}"],
            ["unknown"],
            ["auto", "gemini"],
            ["auto,codex"],
            ["all", "claude"],
            ["auto", "all"],
        ]
        for raw in invalid_cases:
            with self.subTest(invalid_raw=raw):
                with self.assertRaises(ValueError):
                    update_plugin.parse_targets(raw)

    def test_cli_target_forms_via_subprocess_dry_run(self) -> None:
        for name in ("agy", "codex", "claude"):
            _make_fake_cli(self.fake_bin, name, self.log_path, "sys.exit(0)")

        real_compio = ROOT / ".compio"
        before = _compio_snapshot(real_compio)

        ok_cases = [
            ([], "Would update: gemini, codex, claude"),
            (["--target", "auto"], "Would update: gemini, codex, claude"),
            (["--target", "all"], "Would update: gemini, codex, claude"),
            (["--target", "gemini"], "Would update: gemini"),
            (["--target", "codex", "gemini"], "Would update: codex, gemini"),
            (["--target=codex", "--target=gemini"], "Would update: codex, gemini"),
            (["--target={codex,gemini}"], "Would update: codex, gemini"),
            (["--target", "{codex,gemini}"], "Would update: codex, gemini"),
            (["--target", "codex,gemini"], "Would update: codex, gemini"),
            (["--target", "codex", "--target", "gemini"], "Would update: codex, gemini"),
        ]
        for args, expected_line in ok_cases:
            with self.subTest(args=args):
                res = subprocess.run(
                    [sys.executable, str(SCRIPTS / "update_plugin.py"), "--dry-run", *args],
                    cwd=self.tmp,
                    env=self._env(),
                    text=True,
                    capture_output=True,
                    timeout=30,
                )
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertIn(expected_line, res.stdout)

        bad_cases = [
            ["--target", "unknown"],
            ["--target", "auto", "gemini"],
            ["--target", "all", "--target", "codex"],
            ["--target", "{}"],
            ["--target", "{codex"],
            ["--target", "codex,"],
            ["--codex-agents-dir", ""],
            ["--codex-agents-dir", "   "],
        ]
        for args in bad_cases:
            with self.subTest(bad_args=args):
                res = subprocess.run(
                    [sys.executable, str(SCRIPTS / "update_plugin.py"), "--dry-run", *args],
                    cwd=self.tmp,
                    env=self._env(),
                    text=True,
                    capture_output=True,
                    timeout=30,
                )
                self.assertEqual(res.returncode, 2, f"stdout={res.stdout} stderr={res.stderr}")

        self.assertEqual(_compio_snapshot(real_compio), before)
        calls = _read_calls(self.log_path)
        self.assertEqual(len(calls), len(ok_cases))
        for call in calls:
            self.assertEqual(call["tool"], "git")
            self.assertEqual(call["argv"], ["-C", str(ROOT), "rev-parse", "--short", "HEAD"])

    def test_auto_mode_skips_missing_and_uses_local_bin_agy_fallback(self) -> None:
        local_agy = self.fake_home / ".local" / "bin" / "agy"
        _make_fake_cli(local_agy.parent, "agy", self.log_path, "sys.exit(0)")

        rc, out, err = self._run_main_inprocess(["--codex-agents-dir", str(self.codex_agents_dir)])
        self.assertEqual(rc, 0, err)
        self.assertIn("Skipping codex", out)
        self.assertIn("Skipping claude", out)
        self.assertIn("HEAD: abc1234", out)
        self.assertIn("Updated: gemini", out)
        self.assertIn("Skipped: codex, claude", out)

    def test_auto_mode_fails_when_zero_clis_detected_and_non_exec_local_agy_ignored(self) -> None:
        non_exec = self.fake_home / ".local" / "bin" / "agy"
        non_exec.parent.mkdir(parents=True, exist_ok=True)
        non_exec.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        non_exec.chmod(0o644)

        rc, _out, err = self._run_main_inprocess([])
        self.assertNotEqual(rc, 0)
        self.assertIn("no supported host CLIs detected", err)
        self.assertEqual(_read_calls(self.log_path), [])

    def test_explicit_missing_cli_fails_closed_without_partial_update(self) -> None:
        _make_fake_cli(self.fake_bin, "agy", self.log_path, "sys.exit(0)")
        rc, _out, err = self._run_main_inprocess(["--target", "codex,gemini"])
        self.assertNotEqual(rc, 0)
        self.assertIn("codex", err)
        self.assertEqual(_read_calls(self.log_path), [])

    def test_gemini_flow_validates_before_swap_then_installs_and_lists(self) -> None:
        _make_fake_cli(
            self.fake_bin,
            "agy",
            self.log_path,
            "print('agy ok'); sys.exit(0)",
        )
        old_sentinel = self._seed_old_snapshot("gemini")

        rc, out, err = self._run_main_inprocess(["--target", "gemini"])
        self.assertEqual(rc, 0, err)
        calls = _read_calls(self.log_path)
        seq = [(c["tool"], list(c["argv"])[:2]) for c in calls if c["tool"] != "validate"]
        self.assertEqual(
            seq,
            [
                ("git", ["-C", str(self.fake_root)]),
                ("git", ["ls-files", "-z"]),
                ("agy", ["plugin", "validate"]),
                ("agy", ["plugin", "install"]),
                ("agy", ["plugin", "list"]),
                ("git", ["-C", str(self.fake_root)]),
            ],
        )
        val_call = next(c for c in calls if c["tool"] == "agy" and c["argv"][:2] == ["plugin", "validate"])
        self.assertEqual(val_call["argv"][-1], "--strict")
        self.assertTrue(val_call["staged_exists"])
        self.assertTrue(str(val_call["staged_parent_name"]).startswith(".staging-gemini-"))
        self.assertTrue(val_call["old_sentinel_intact"])

        self.assertFalse(old_sentinel.exists())
        final_dir = self.fake_root / ".compio" / "plugin-gemini"
        self.assertTrue((final_dir / "skills" / "research-engineering-mode" / "SKILL.md").is_file())
        self.assertTrue((final_dir / "agents" / "code-worker.md").is_file())
        leftovers = [p.name for p in (self.fake_root / ".compio").iterdir()]
        self.assertEqual(leftovers, ["plugin-gemini"])
        self.assertIn("Updated: gemini", out)

    def test_is_unsupported_strict_flag_anchoring(self) -> None:
        true_cases = [
            'Error: unknown validate argument "--strict": usage is validate [target]. See validate --help',
            "--strict: no such file or directory",
            "error: unknown flag: --strict",
            'Error: plugin directory "--strict" does not exist',
            "Error: --strict is not supported",
            "flag provided but not defined: -strict",
            "invalid flag: --strict",
        ]
        for msg in true_cases:
            with self.subTest(expected_true=msg):
                self.assertTrue(update_plugin._is_unsupported_strict_flag(msg))

        false_cases = [
            "FAIL (--strict): link target skills/foo.md does not exist",
            "FAIL (--strict): assets/missing.png: no such file or directory",
            "validation failed (--strict): unknown field 'foo' in plugin.json",
            "validation failed (--strict): unsupported tool 'bar' in agents/x.md",
            "invalid argument 'foo' in skill bar (--strict)",
            "error: --strict check failed: cannot access skills/x/SKILL.md",
        ]
        for msg in false_cases:
            with self.subTest(expected_false=msg):
                self.assertFalse(update_plugin._is_unsupported_strict_flag(msg))

    def test_gemini_strict_unsupported_fallback_and_genuine_failure_preserves_old(self) -> None:
        reject_messages = [
            "error: unknown flag: --strict",
            'Error: plugin directory "--strict" does not exist',
        ]
        for msg in reject_messages:
            with self.subTest(reject_msg=msg):
                self.log_path.unlink(missing_ok=True)
                self._seed_old_snapshot("gemini")
                _make_fake_cli(
                    self.fake_bin,
                    "agy",
                    self.log_path,
                    textwrap.dedent(
                        f"""\
                        if argv[:2] == ["plugin", "validate"] and "--strict" in argv:
                            print({msg!r}, file=sys.stderr)
                            sys.exit(2)
                        sys.exit(0)
                        """
                    ),
                )
                rc, _out, err = self._run_main_inprocess(["--target", "gemini", "--no-pull"])
                self.assertEqual(rc, 0, err)
                agy_calls = [c["argv"] for c in _read_calls(self.log_path) if c["tool"] == "agy"]
                self.assertEqual(len(agy_calls), 4)
                self.assertIn("--strict", agy_calls[0])
                self.assertNotIn("--strict", agy_calls[1])
                self.assertEqual(agy_calls[2][:2], ["plugin", "install"])
                self.assertEqual(agy_calls[3][:2], ["plugin", "list"])

        # Genuine validation failure mentioning --strict must NOT fall back and must keep old snapshot.
        self.log_path.unlink(missing_ok=True)
        old_sentinel = self._seed_old_snapshot("gemini")
        _make_fake_cli(
            self.fake_bin,
            "agy",
            self.log_path,
            textwrap.dedent(
                """\
                if argv[:2] == ["plugin", "validate"]:
                    print("FAIL: validation failed under --strict: missing skill description", file=sys.stderr)
                    sys.exit(1)
                sys.exit(0)
                """
            ),
        )
        rc, _out, err = self._run_main_inprocess(["--target", "gemini", "--no-pull"])
        self.assertNotEqual(rc, 0)
        self.assertIn("gemini validate", err)
        agy_calls = [c["argv"] for c in _read_calls(self.log_path) if c["tool"] == "agy"]
        self.assertEqual(len(agy_calls), 1)
        self.assertTrue(old_sentinel.is_file())
        self.assertEqual([p.name for p in (self.fake_root / ".compio").iterdir()], ["plugin-gemini"])

    def test_gemini_install_failure_rolls_back_prior_snapshot(self) -> None:
        old_sentinel = self._seed_old_snapshot("gemini")
        _make_fake_cli(
            self.fake_bin,
            "agy",
            self.log_path,
            textwrap.dedent(
                """\
                if argv[:2] == ["plugin", "install"]:
                    print("install exploded", file=sys.stderr)
                    sys.exit(1)
                sys.exit(0)
                """
            ),
        )
        rc, _out, err = self._run_main_inprocess(["--target", "gemini", "--no-pull"])
        self.assertNotEqual(rc, 0)
        self.assertIn("gemini install", err)
        self.assertTrue(old_sentinel.is_file())
        self.assertEqual([p.name for p in (self.fake_root / ".compio").iterdir()], ["plugin-gemini"])

    def test_base_exception_rollback_and_double_fault_preserves_backup(self) -> None:
        old_sentinel = self._seed_old_snapshot("gemini")
        fake_agy = _make_fake_cli(self.fake_bin, "agy", self.log_path, "sys.exit(0)")

        with (
            patch.dict(os.environ, self._env(), clear=False),
            patch.object(
                update_plugin,
                "_install_target_after_swap",
                side_effect=KeyboardInterrupt("operator interrupted"),
            ),
        ):
            with self.assertRaises(KeyboardInterrupt):
                update_plugin._update_target(
                    "gemini",
                    str(fake_agy),
                    root=self.fake_root,
                    codex_agents_dir=self.codex_agents_dir,
                )

        self.assertTrue(old_sentinel.is_file())
        self.assertEqual([p.name for p in (self.fake_root / ".compio").iterdir()], ["plugin-gemini"])

        # Double fault: install fails and restoring backup_dir fails -> backup must remain on disk.
        orig_rename = Path.rename

        def failing_restore(self_path: Path, target_path: Path | str) -> Path:
            if ".backup-gemini-" in str(self_path) and Path(target_path).name == "plugin-gemini":
                raise OSError("restore failed")
            return orig_rename(self_path, target_path)

        with (
            patch.dict(os.environ, self._env(), clear=False),
            patch.object(
                update_plugin,
                "_install_target_after_swap",
                side_effect=update_plugin.UpdateError("install failed"),
            ),
            patch.object(Path, "rename", autospec=True, side_effect=failing_restore),
        ):
            with self.assertRaises(update_plugin.UpdateError) as ctx:
                update_plugin._update_target(
                    "gemini",
                    str(fake_agy),
                    root=self.fake_root,
                    codex_agents_dir=self.codex_agents_dir,
                )

        self.assertIn("backup preserved at", str(ctx.exception))
        backups = list((self.fake_root / ".compio").glob(".backup-gemini-*"))
        self.assertEqual(len(backups), 1)
        preserved = backups[0] / "plugin-gemini" / "OLD_SENTINEL"
        self.assertTrue(preserved.is_file())
        self.assertIn(str(backups[0] / "plugin-gemini"), str(ctx.exception))

    def test_copy_codex_agents_fails_when_no_toml_files(self) -> None:
        empty_codex_dir = self.tmp / "empty-codex"
        (empty_codex_dir / "codex-agents").mkdir(parents=True)
        with self.assertRaises(update_plugin.UpdateError):
            update_plugin._copy_codex_agents(empty_codex_dir, self.codex_agents_dir)

    def test_codex_flow_tolerates_idempotent_errors_and_copies_all_12_agents(self) -> None:
        _make_fake_cli(
            self.fake_bin,
            "codex",
            self.log_path,
            textwrap.dedent(
                """\
                if argv[:3] == ["plugin", "marketplace", "add"]:
                    print("Error: Marketplace 'compio-local' is already registered", file=sys.stderr)
                    sys.exit(1)
                if argv[:2] == ["plugin", "add"]:
                    print("Plugin compio@compio-local is already installed", file=sys.stderr)
                    sys.exit(1)
                if argv[:2] == ["plugin", "list"]:
                    print("compio@compio-local")
                    sys.exit(0)
                sys.exit(99)
                """
            ),
        )
        rc, out, err = self._run_main_inprocess(
            ["--target", "codex", "--no-pull", "--codex-agents-dir", str(self.codex_agents_dir)]
        )
        self.assertEqual(rc, 0, err)
        codex_calls = [c["argv"] for c in _read_calls(self.log_path) if c["tool"] == "codex"]
        final_dir = str(self.fake_root / ".compio" / "plugin-codex")
        self.assertEqual(
            codex_calls,
            [
                ["plugin", "marketplace", "add", final_dir],
                ["plugin", "add", "compio@compio-local"],
                ["plugin", "list", "--marketplace", "compio-local"],
            ],
        )
        copied = {p.name for p in self.codex_agents_dir.glob("*.toml")}
        self.assertEqual(copied, EXPECTED_AGENTS)
        for name in EXPECTED_AGENTS:
            src = self.fake_root / ".compio" / "plugin-codex" / "codex-agents" / name
            dst = self.codex_agents_dir / name
            self.assertEqual(dst.read_bytes(), src.read_bytes())
        self.assertFalse((self.fake_home / ".codex" / "agents").exists())
        self.assertIn("Copied 12 Codex agent TOML file(s)", out)

        # Non-idempotent and conflicting marketplace/plugin add errors must fail closed,
        # preserve prior snapshot, and leave no leftover .staging-*/.backup-* dirs.
        fail_cases = [
            ("marketplace", "permission denied", "codex marketplace add"),
            (
                "marketplace",
                "Error: marketplace 'compio-local' already exists with a different path",
                "codex marketplace add",
            ),
            ("marketplace", "Error: directory /tmp/foo already exists", "codex marketplace add"),
            (
                "plugin",
                "Error: plugin compio@compio-local already installed with a different source",
                "codex plugin add",
            ),
        ]
        for stage, message, expected_err in fail_cases:
            with self.subTest(stage=stage, message=message):
                self.log_path.unlink(missing_ok=True)
                old_sentinel = self._seed_old_snapshot("codex")
                if stage == "marketplace":
                    body = f"print({message!r}, file=sys.stderr); sys.exit(1)"
                else:
                    body = textwrap.dedent(
                        f"""\
                        if argv[:3] == ["plugin", "marketplace", "add"]:
                            sys.exit(0)
                        print({message!r}, file=sys.stderr)
                        sys.exit(1)
                        """
                    )
                _make_fake_cli(self.fake_bin, "codex", self.log_path, body)
                rc, _out, err = self._run_main_inprocess(
                    ["--target", "codex", "--no-pull", "--codex-agents-dir", str(self.codex_agents_dir)]
                )
                self.assertNotEqual(rc, 0)
                self.assertIn(expected_err, err)
                self.assertTrue(old_sentinel.is_file())
                self.assertEqual([p.name for p in (self.fake_root / ".compio").iterdir()], ["plugin-codex"])

    def test_claude_flow_update_and_install_fallback(self) -> None:
        # Case A: update succeeds -> no install fallback.
        _make_fake_cli(
            self.fake_bin,
            "claude",
            self.log_path,
            textwrap.dedent(
                """\
                if argv[:3] == ["plugin", "marketplace", "add"]:
                    print("marketplace already exists", file=sys.stderr)
                    sys.exit(1)
                sys.exit(0)
                """
            ),
        )
        rc, _out, err = self._run_main_inprocess(["--target", "claude", "--no-pull"])
        self.assertEqual(rc, 0, err)
        claude_calls = [c["argv"] for c in _read_calls(self.log_path) if c["tool"] == "claude"]
        self.assertEqual(
            claude_calls,
            [
                ["plugin", "marketplace", "add", str(self.fake_root / ".compio" / "plugin-claude")],
                ["plugin", "update", "compio@compio-local"],
            ],
        )

        # Case B: update reports not installed / not found -> falls back to install.
        for not_installed_msg in (
            "Error: plugin 'compio@compio-local' is not installed",
            "Error: plugin compio@compio-local not found",
        ):
            with self.subTest(not_installed_msg=not_installed_msg):
                self.log_path.unlink(missing_ok=True)
                _make_fake_cli(
                    self.fake_bin,
                    "claude",
                    self.log_path,
                    textwrap.dedent(
                        f"""\
                        if argv[:2] == ["plugin", "update"]:
                            print({not_installed_msg!r}, file=sys.stderr)
                            sys.exit(1)
                        sys.exit(0)
                        """
                    ),
                )
                rc, _out, err = self._run_main_inprocess(["--target", "claude", "--no-pull"])
                self.assertEqual(rc, 0, err)
                claude_calls = [c["argv"] for c in _read_calls(self.log_path) if c["tool"] == "claude"]
                self.assertEqual(
                    claude_calls,
                    [
                        ["plugin", "marketplace", "add", str(self.fake_root / ".compio" / "plugin-claude")],
                        ["plugin", "update", "compio@compio-local"],
                        ["plugin", "install", "compio@compio-local"],
                    ],
                )

        # Case C: update fails with unrelated error (including missing file in plugin path) ->
        # fails closed, no install fallback, keeps old snapshot, and leaves no temp/backup dirs.
        unrelated_errors = [
            "network timeout",
            "Error: manifest.json not found in /tmp/plugin",
            "Error: manifest.json not found in /Users/x/compio/.compio/plugin-claude",
            "Error: conflict: plugin compio@compio-local not found",
        ]
        for msg in unrelated_errors:
            with self.subTest(unrelated_error=msg):
                self.log_path.unlink(missing_ok=True)
                old_sentinel = self._seed_old_snapshot("claude")
                _make_fake_cli(
                    self.fake_bin,
                    "claude",
                    self.log_path,
                    textwrap.dedent(
                        f"""\
                        if argv[:2] == ["plugin", "update"]:
                            print({msg!r}, file=sys.stderr)
                            sys.exit(1)
                        sys.exit(0)
                        """
                    ),
                )
                rc, _out, err = self._run_main_inprocess(["--target", "claude", "--no-pull"])
                self.assertNotEqual(rc, 0)
                self.assertIn("claude plugin update", err)
                claude_calls = [c["argv"] for c in _read_calls(self.log_path) if c["tool"] == "claude"]
                self.assertEqual(len(claude_calls), 2)
                self.assertTrue(old_sentinel.is_file())
                self.assertEqual([p.name for p in (self.fake_root / ".compio").iterdir()], ["plugin-claude"])

    def test_dry_run_performs_zero_mutations(self) -> None:
        for name in ("agy", "codex", "claude"):
            _make_fake_cli(self.fake_bin, name, self.log_path, "sys.exit(99)")
        old_sentinel = self._seed_old_snapshot("gemini")
        before = _compio_snapshot(self.fake_root / ".compio")

        rc, out, err = self._run_main_inprocess(
            ["--target", "all", "--dry-run", "--codex-agents-dir", str(self.codex_agents_dir)]
        )
        self.assertEqual(rc, 0, err)
        self.assertIn("[dry-run]", out)
        self.assertIn("Would update: gemini, codex, claude", out)
        self.assertTrue(old_sentinel.is_file())
        self.assertEqual(_compio_snapshot(self.fake_root / ".compio"), before)
        self.assertFalse(self.codex_agents_dir.exists())
        calls = _read_calls(self.log_path)
        self.assertEqual([c["argv"] for c in calls], [["-C", str(self.fake_root), "rev-parse", "--short", "HEAD"]])

    def test_no_pull_pull_failure_validate_failure_and_skip_validate(self) -> None:
        _make_fake_cli(self.fake_bin, "agy", self.log_path, "sys.exit(0)")
        old_sentinel = self._seed_old_snapshot("gemini")

        # Pull failure aborts before validate/stage/install and suggests --no-pull.
        self._make_fake_git(pull_rc=1, pull_err="error: Your local changes would be overwritten")
        rc, _out, err = self._run_main_inprocess(["--target", "gemini"])
        self.assertNotEqual(rc, 0)
        self.assertIn("--no-pull", err)
        self.assertTrue(old_sentinel.is_file())
        self.assertEqual([c["tool"] for c in _read_calls(self.log_path)], ["git"])

        # --no-pull skips pull; validate failure aborts before stage/install.
        self.log_path.unlink(missing_ok=True)
        self._write_fake_validate(exit_code=1)
        rc, _out, err = self._run_main_inprocess(["--target", "gemini", "--no-pull"])
        self.assertNotEqual(rc, 0)
        self.assertIn("validate", err)
        self.assertTrue(old_sentinel.is_file())
        self.assertEqual([c["tool"] for c in _read_calls(self.log_path)], ["validate"])

        # --skip-validate skips validate.py and updates cleanly.
        self.log_path.unlink(missing_ok=True)
        rc, out, err = self._run_main_inprocess(["--target", "gemini", "--no-pull", "--skip-validate"])
        self.assertEqual(rc, 0, err)
        self.assertNotIn("validate", [c["tool"] for c in _read_calls(self.log_path)])
        self.assertFalse(old_sentinel.exists())
        self.assertIn("Updated: gemini", out)


if __name__ == "__main__":
    unittest.main()
