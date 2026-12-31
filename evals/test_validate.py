"""Negative and regression tests for invariants in scripts/validate.py."""

from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import validate  # noqa: E402


SCANNED_TREE_DIRS = ("skills", "agents", "assets/project-template")
IGNORE_PATTERNS = shutil.ignore_patterns(".git", ".compio", ".pstack", "__pycache__", "*.pyc")


def _copy_scanned_trees(dest: Path) -> None:
    for rel in SCANNED_TREE_DIRS:
        shutil.copytree(ROOT / rel, dest / rel, ignore=IGNORE_PATTERNS)


class TestValidateInvariants(unittest.TestCase):
    def _run_validator(self, tmp_root: Path, fn) -> list[str]:
        errors: list[str] = []
        with patch.object(validate, "ROOT", tmp_root), patch.object(validate, "ERRORS", errors):
            fn()
        return errors

    def test_baseline_validators_pass_on_repo(self) -> None:
        errors: list[str] = []
        with patch.object(validate, "ERRORS", errors):
            validate.validate_skills()
            validate.validate_playbooks()
            validate.validate_no_cheap_wording()
            validate.validate_required_text()
            validate.validate_project_template()
        self.assertEqual(errors, [])

    def test_rejects_cheap_variants_across_active_prompt_trees(self) -> None:
        cases = (
            ("skills/research-engineering-mode/worker.md", "\nUse the cheaper check.\n", "cheaper"),
            ("agents/code-explorer.md", "\nTake the CHEAPEST path.\n", "CHEAPEST"),
            ("assets/project-template/CODEBASE.md", "\nKeep checks cheap.\n", "cheap"),
            ("skills/research-tdd/extra-note.txt", "Avoid cheapness shortcuts.\n", "cheapness"),
        )
        for rel, snippet, token in cases:
            with self.subTest(path=rel, token=token):
                with tempfile.TemporaryDirectory() as tmp:
                    tmp_root = Path(tmp)
                    _copy_scanned_trees(tmp_root)
                    target = tmp_root / rel
                    if target.exists():
                        target.write_text(target.read_text(encoding="utf-8") + snippet, encoding="utf-8")
                    else:
                        target.write_text(snippet, encoding="utf-8")
                    errors = self._run_validator(tmp_root, validate.validate_no_cheap_wording)
                    self.assertTrue(
                        any(rel in err and token in err for err in errors),
                        f"expected failure for {rel} ({token!r}), got: {errors}",
                    )

    def test_cheap_word_boundary_avoids_non_matching_substrings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            _copy_scanned_trees(tmp_root)
            note = tmp_root / "skills/research-tdd/boundary-note.txt"
            note.write_text("recheck precheap-style token and archetype note.\n", encoding="utf-8")
            errors = self._run_validator(tmp_root, validate.validate_no_cheap_wording)
            self.assertEqual(errors, [])

    def test_no_cheap_wording_fails_when_scanned_dir_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            _copy_scanned_trees(tmp_root)
            shutil.rmtree(tmp_root / "agents")
            errors = self._run_validator(tmp_root, validate.validate_no_cheap_wording)
            self.assertTrue(any("agents" in err and "missing directory" in err for err in errors), errors)

    def test_no_cheap_wording_scans_repo_under_ignored_ancestor_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp) / ".compio" / "repo"
            _copy_scanned_trees(tmp_root)
            worker = tmp_root / "skills/research-engineering-mode/worker.md"
            worker.write_text(
                worker.read_text(encoding="utf-8") + "\nRun the cheapest check.\n",
                encoding="utf-8",
            )
            errors = self._run_validator(tmp_root, validate.validate_no_cheap_wording)
            self.assertTrue(
                any(
                    "skills/research-engineering-mode/worker.md" in err and "cheapest" in err
                    for err in errors
                ),
                errors,
            )

    def test_empty_skill_md_triggers_required_text_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            _copy_scanned_trees(tmp_root)
            rel = "skills/research-engineering-mode/SKILL.md"
            (tmp_root / rel).write_text("", encoding="utf-8")
            errors = self._run_validator(tmp_root, validate.validate_required_text)
            for expected in (
                "missing invariant:",
                "missing startup section: ## Enter a project",
                "missing delegation section: ## Delegate",
            ):
                self.assertTrue(
                    any(rel in err and expected in err for err in errors),
                    f"expected {expected!r} for empty {rel}, got: {errors}",
                )

    def test_validate_cli_exits_nonzero_on_injected_cheapest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp) / "compio-copy"
            shutil.copytree(ROOT, tmp_root, ignore=IGNORE_PATTERNS)
            worker = tmp_root / "skills/research-engineering-mode/worker.md"
            worker.write_text(
                worker.read_text(encoding="utf-8") + "\nRun the cheapest check.\n",
                encoding="utf-8",
            )
            res = subprocess.run(
                [sys.executable, str(tmp_root / "scripts/validate.py")],
                cwd=tmp_root,
                text=True,
                capture_output=True,
                timeout=30,
            )
            self.assertEqual(res.returncode, 1, f"stdout={res.stdout}\nstderr={res.stderr}")
            self.assertIn(
                "skills/research-engineering-mode/worker.md: forbidden cost-shortcut wording 'cheapest'",
                res.stdout,
            )

    def test_codebase_template_requires_file_and_sha_refresh_markers(self) -> None:
        mutations = (
            ("deleted", None, "required project-template artifact is missing"),
            ("missing_indexed", lambda t: t.replace("Indexed @", "Updated on"), "Indexed @"),
            ("missing_diff", lambda t: t.replace("git diff --name-only", "git status"), "git diff --name-only"),
        )
        for label, transform, expected in mutations:
            with self.subTest(case=label):
                with tempfile.TemporaryDirectory() as tmp:
                    tmp_root = Path(tmp)
                    _copy_scanned_trees(tmp_root)
                    codebase = tmp_root / "assets/project-template/CODEBASE.md"
                    if transform is None:
                        codebase.unlink()
                    else:
                        updated = transform(codebase.read_text(encoding="utf-8"))
                        self.assertNotEqual(updated, codebase.read_text(encoding="utf-8"))
                        codebase.write_text(updated, encoding="utf-8")
                    errors = self._run_validator(tmp_root, validate.validate_project_template)
                    self.assertTrue(
                        any("CODEBASE.md" in err and expected in err for err in errors),
                        f"expected {expected!r} failure for {label}, got: {errors}",
                    )

    def test_handoff_first_startup_markers_required(self) -> None:
        cases = (
            (
                "skills/research-engineering-mode/SKILL.md",
                "Check `HANDOFF.md` first",
                "Check `RESEARCH.md` first",
                "HANDOFF.md-first",
            ),
            (
                "skills/research-engineering-mode/SKILL.md",
                "never `handoffs/` archives by default",
                "read archives whenever helpful",
                "no default handoffs archive reads",
            ),
            (
                "skills/research-engineering-mode/SKILL.md",
                "## Enter a project",
                "## Start here",
                "## Enter a project",
            ),
            (
                "assets/project-template/AGENTS.md",
                "check `HANDOFF.md` first",
                "check `RESEARCH.md` first",
                "HANDOFF.md-first",
            ),
            (
                "assets/project-template/AGENTS.md",
                "do not read `handoffs/` archives by default",
                "read old notes if unsure",
                "no default handoffs archive reads",
            ),
            (
                "assets/project-template/AGENTS.md",
                "Check `CODEBASE.md` if present",
                "Check the directory if present",
                "CODEBASE.md",
            ),
            (
                "assets/project-template/CLAUDE.md",
                "check `HANDOFF.md` first",
                "check `RESEARCH.md` first",
                "HANDOFF.md-first",
            ),
            (
                "skills/research-recall/SKILL.md",
                "Check `HANDOFF.md` first",
                "Check `RESEARCH.md` first",
                "HANDOFF.md-first",
            ),
            (
                "skills/research-engineering-mode/playbooks/session-pickup.md",
                "read `HANDOFF.md` first",
                "read `RESEARCH.md` first",
                "HANDOFF.md-first",
            ),
            (
                "skills/research-engineering-mode/playbooks/session-pickup.md",
                "Never read `handoffs/` archive files by default",
                "Read prior logs as needed",
                "no default handoffs archive reads",
            ),
            (
                "skills/research-engineering-mode/playbooks/session-pickup.md",
                "Check optional `CODEBASE.md` when present",
                "Check the repo tree when present",
                "CODEBASE.md",
            ),
        )
        for rel, old, new, expected in cases:
            with self.subTest(path=rel, missing=expected):
                with tempfile.TemporaryDirectory() as tmp:
                    tmp_root = Path(tmp)
                    _copy_scanned_trees(tmp_root)
                    target = tmp_root / rel
                    original = target.read_text(encoding="utf-8")
                    self.assertIn(old, original, f"fixture mismatch in {rel}")
                    target.write_text(original.replace(old, new, 1), encoding="utf-8")
                    errors = self._run_validator(tmp_root, validate.validate_required_text)
                    self.assertTrue(
                        any(rel in err and expected in err for err in errors),
                        f"expected {expected!r} failure for {rel}, got: {errors}",
                    )

        with self.subTest(path="session-pickup.md", missing="deleted"):
            with tempfile.TemporaryDirectory() as tmp:
                tmp_root = Path(tmp)
                _copy_scanned_trees(tmp_root)
                rel = "skills/research-engineering-mode/playbooks/session-pickup.md"
                (tmp_root / rel).unlink()
                errors = self._run_validator(tmp_root, validate.validate_required_text)
                self.assertTrue(
                    any(rel in err and "required file is missing" in err for err in errors),
                    errors,
                )

    def test_master_fast_path_and_anticheat_markers_required(self) -> None:
        cases = (
            (
                "skills/research-engineering-mode/SKILL.md",
                "anti-cheat spot-checks",
                "quick checks",
                "anti-cheat spot-check",
            ),
            (
                "skills/research-engineering-mode/SKILL.md",
                "master-readonly-fast-path",
                "fast-path",
                "master-readonly-fast-path",
            ),
            (
                "skills/research-engineering-mode/SKILL.md",
                "Delegate bulk multi-file repo discovery",
                "Handle multi-file repo discovery",
                "delegate bulk",
            ),
            (
                "skills/research-engineering-mode/principles/guard-the-budget.md",
                "anti-cheat spot-checks",
                "quick checks",
                "anti-cheat spot-check",
            ),
            (
                "skills/research-engineering-mode/principles/guard-the-budget.md",
                "Never cut substantive depth to save tokens",
                "Keep context small",
                "non-corner-cutting depth boundary",
            ),
            (
                "skills/research-engineering-mode/principles/guard-the-budget.md",
                "Route bulk work",
                "Handle large work",
                "delegate bulk work",
            ),
        )
        for rel, old, new, expected in cases:
            with self.subTest(path=rel, missing=expected):
                with tempfile.TemporaryDirectory() as tmp:
                    tmp_root = Path(tmp)
                    _copy_scanned_trees(tmp_root)
                    target = tmp_root / rel
                    original = target.read_text(encoding="utf-8")
                    self.assertIn(old, original, f"fixture mismatch in {rel}")
                    target.write_text(original.replace(old, new), encoding="utf-8")
                    errors = self._run_validator(tmp_root, validate.validate_required_text)
                    self.assertTrue(
                        any(rel in err and expected in err for err in errors),
                        f"expected {expected!r} failure for {rel}, got: {errors}",
                    )

    def test_worker_explorer_and_task_contract_high_signal_markers_required(self) -> None:
        cases = (
            (
                "skills/research-engineering-mode/worker.md",
                "work coarse-to-fine",
                "read files sequentially",
                "coarse-to-fine",
            ),
            (
                "skills/research-engineering-mode/worker.md",
                "Never skip files, callers, invariants, or edge cases",
                "Read selectively",
                "no skipped invariants or edge cases",
            ),
            (
                "skills/research-engineering-mode/worker.md",
                "most direct decisive check",
                "quick check",
                "direct decisive verification",
            ),
            (
                "agents/code-explorer.md",
                "batch independent targeted",
                "read targeted",
                "parallel batching",
            ),
            (
                "agents/code-explorer.md",
                "Never skip files, callers, or edge cases",
                "Summarize briefly",
                "no skipped invariants or edge cases",
            ),
            (
                "agents/code-explorer.md",
                "escalate early to the active Master",
                "continue silently",
                "early scope escalation",
            ),
            (
                "skills/research-engineering-mode/references/task-contract.md",
                "evidence-sufficiency",
                "file count limit",
                "evidence-sufficiency",
            ),
            (
                "skills/research-engineering-mode/references/task-contract.md",
                "never use blind file caps",
                "cap at 5 files",
                "no blind file caps",
            ),
            (
                "skills/research-engineering-mode/references/task-contract.md",
                "git diff --name-only <sha>..HEAD",
                "git status",
                "git diff refresh",
            ),
        )
        for rel, old, new, expected in cases:
            with self.subTest(path=rel, missing=expected):
                with tempfile.TemporaryDirectory() as tmp:
                    tmp_root = Path(tmp)
                    _copy_scanned_trees(tmp_root)
                    target = tmp_root / rel
                    original = target.read_text(encoding="utf-8")
                    self.assertIn(old, original, f"fixture mismatch in {rel}")
                    target.write_text(original.replace(old, new), encoding="utf-8")
                    errors = self._run_validator(tmp_root, validate.validate_required_text)
                    self.assertTrue(
                        any(rel in err and expected in err for err in errors),
                        f"expected {expected!r} failure for {rel}, got: {errors}",
                    )

    def test_skill_body_byte_limit_measures_utf8_body_not_frontmatter_or_lines(self) -> None:
        rel = "skills/research-tdd/SKILL.md"
        with self.subTest(case="body_exceeds_24000_utf8_bytes_with_short_lines_and_chars"):
            with tempfile.TemporaryDirectory() as tmp:
                tmp_root = Path(tmp)
                _copy_scanned_trees(tmp_root)
                target = tmp_root / rel
                header = "---\nname: research-tdd\ndescription: Test skill exceeding body byte limit with UTF-8.\n---\n"
                # 8,001 em-dashes (3 UTF-8 bytes each) + newline = 8,002 chars, 1 line, 24,004 UTF-8 bytes
                body = "—" * 8001 + "\n"
                self.assertLess(len(body), 24000)
                self.assertGreater(len(body.encode("utf-8")), 24000)
                target.write_text(header + body, encoding="utf-8")
                errors = self._run_validator(tmp_root, validate.validate_skills)
                self.assertTrue(
                    any(rel in err and "24004 UTF-8 bytes" in err and "24000-byte limit" in err for err in errors),
                    errors,
                )

        with self.subTest(case="body_at_limit_passes_even_when_total_file_exceeds_24000"):
            with tempfile.TemporaryDirectory() as tmp:
                tmp_root = Path(tmp)
                _copy_scanned_trees(tmp_root)
                target = tmp_root / rel
                header = (
                    "---\nname: research-tdd\n"
                    f"description: {'A' * 600}\n---\n"
                )
                body = "x" * 24000
                self.assertEqual(len(body.encode("utf-8")), 24000)
                self.assertGreater(len((header + body).encode("utf-8")), 24000)
                target.write_text(header + body, encoding="utf-8")
                errors = self._run_validator(tmp_root, validate.validate_skills)
                self.assertEqual(errors, [])

        with self.subTest(case="crlf_body_counts_raw_bytes_including_cr"):
            with tempfile.TemporaryDirectory() as tmp:
                tmp_root = Path(tmp)
                _copy_scanned_trees(tmp_root)
                target = tmp_root / rel
                body = ("line1\r\nline2\r\n" + ("y" * 23987)).encode("utf-8")
                self.assertEqual(len(body), 24001)
                self.assertEqual(len(body.replace(b"\r\n", b"\n")), 23999)
                content = (
                    b"---\r\nname: research-tdd\r\n"
                    b"description: Test skill using CRLF frontmatter and body delimiters.\r\n---\r\n"
                    + body
                )
                target.write_bytes(content)
                errors = self._run_validator(tmp_root, validate.validate_skills)
                self.assertTrue(
                    any(rel in err and "24001 UTF-8 bytes" in err and "24000-byte limit" in err for err in errors),
                    errors,
                )

        with self.subTest(case="crlf_raw_body_at_24000_bytes_passes_limit"):
            with tempfile.TemporaryDirectory() as tmp:
                tmp_root = Path(tmp)
                _copy_scanned_trees(tmp_root)
                target = tmp_root / rel
                body = ("line1\r\nline2\r\n" + ("z" * 23986)).encode("utf-8")
                self.assertEqual(len(body), 24000)
                content = (
                    b"---\nname: research-tdd\n"
                    b"description: " + (b"A" * 600) + b"\n---\n"
                    + body
                )
                self.assertGreater(len(content), 24000)
                target.write_bytes(content)
                errors = self._run_validator(tmp_root, validate.validate_skills)
                self.assertEqual(errors, [])

    def test_wave2_skill_routing_invariants_required(self) -> None:
        rel = "skills/research-engineering-mode/SKILL.md"
        with self.subTest(missing="transferability_rule"):
            with tempfile.TemporaryDirectory() as tmp:
                tmp_root = Path(tmp)
                _copy_scanned_trees(tmp_root)
                target = tmp_root / rel
                original = target.read_text(encoding="utf-8")
                needle = "Groupings organize by typical use, not rigid stages; invoke any principle, playbook, or routed skill whenever its signal or problem fits."
                self.assertIn(needle, original)
                target.write_text(
                    original.replace(needle, "Follow each grouping below in listed order.", 1),
                    encoding="utf-8",
                )
                errors = self._run_validator(tmp_root, validate.validate_required_text)
                self.assertTrue(
                    any(rel in err and "transferability routing rule" in err for err in errors),
                    errors,
                )

        with self.subTest(missing="playbook_link"):
            with tempfile.TemporaryDirectory() as tmp:
                tmp_root = Path(tmp)
                _copy_scanned_trees(tmp_root)
                target = tmp_root / rel
                original = target.read_text(encoding="utf-8")
                needle = "[defect diagnosis](playbooks/defect-diagnosis.md)"
                self.assertIn(needle, original)
                target.write_text(original.replace(needle, "defect diagnosis", 1), encoding="utf-8")
                errors = self._run_validator(tmp_root, validate.validate_playbooks)
                self.assertTrue(
                    any("defect-diagnosis.md" in err and "not linked" in err for err in errors),
                    errors,
                )

        with self.subTest(missing="routed_skill_link_in_section"):
            with tempfile.TemporaryDirectory() as tmp:
                tmp_root = Path(tmp)
                _copy_scanned_trees(tmp_root)
                target = tmp_root / rel
                original = target.read_text(encoding="utf-8")
                needle = "[TDD](../research-tdd/SKILL.md)"
                self.assertIn(needle, original)
                target.write_text(original.replace(needle, "TDD", 1), encoding="utf-8")
                errors = self._run_validator(tmp_root, validate.validate_required_text)
                self.assertTrue(
                    any(rel in err and "routed skill link count dropped" in err for err in errors),
                    errors,
                )
                self.assertTrue(
                    any(rel in err and "## Routed skills link count dropped" in err for err in errors),
                    errors,
                )

        with self.subTest(missing="routed_skill_link_in_reply_body"):
            with tempfile.TemporaryDirectory() as tmp:
                tmp_root = Path(tmp)
                _copy_scanned_trees(tmp_root)
                target = tmp_root / rel
                original = target.read_text(encoding="utf-8")
                needle = "[unslop](../research-unslop/SKILL.md)"
                self.assertIn(needle, original)
                target.write_text(original.replace(needle, "unslop", 1), encoding="utf-8")
                errors = self._run_validator(tmp_root, validate.validate_required_text)
                self.assertTrue(
                    any(rel in err and "routed skill link count dropped" in err for err in errors),
                    errors,
                )

    def test_wave2_upgraded_playbook_contract_invariants_required(self) -> None:
        with self.subTest(case="missing_exit_line"):
            with tempfile.TemporaryDirectory() as tmp:
                tmp_root = Path(tmp)
                _copy_scanned_trees(tmp_root)
                rel = "skills/research-engineering-mode/playbooks/defect-diagnosis.md"
                target = tmp_root / rel
                lines = [l for l in target.read_text(encoding="utf-8").splitlines() if "Exit:" not in l]
                target.write_text("\n".join(lines) + "\n", encoding="utf-8")
                errors = self._run_validator(tmp_root, validate.validate_playbooks)
                self.assertTrue(
                    any(rel in err and "Exit:" in err for err in errors),
                    errors,
                )

        with self.subTest(case="missing_roles_line"):
            with tempfile.TemporaryDirectory() as tmp:
                tmp_root = Path(tmp)
                _copy_scanned_trees(tmp_root)
                rel = "skills/research-engineering-mode/playbooks/open-pr.md"
                target = tmp_root / rel
                lines = [l for l in target.read_text(encoding="utf-8").splitlines() if "**Roles:**" not in l]
                target.write_text("\n".join(lines) + "\n", encoding="utf-8")
                errors = self._run_validator(tmp_root, validate.validate_playbooks)
                self.assertTrue(
                    any(rel in err and "Roles:" in err for err in errors),
                    errors,
                )

        with self.subTest(case="missing_group_b_companion_link"):
            with tempfile.TemporaryDirectory() as tmp:
                tmp_root = Path(tmp)
                _copy_scanned_trees(tmp_root)
                rel = "skills/research-engineering-mode/playbooks/error-analysis.md"
                target = tmp_root / rel
                original = target.read_text(encoding="utf-8")
                companion = "../../research-error-analysis/SKILL.md"
                self.assertIn(f"({companion})", original)
                target.write_text(
                    original.replace(f"({companion})", "(../../research-how/SKILL.md)", 1),
                    encoding="utf-8",
                )
                errors = self._run_validator(tmp_root, validate.validate_playbooks)
                self.assertTrue(
                    any(rel in err and "companion link" in err and companion in err for err in errors),
                    errors,
                )

        with self.subTest(case="exceeds_22_lines"):
            with tempfile.TemporaryDirectory() as tmp:
                tmp_root = Path(tmp)
                _copy_scanned_trees(tmp_root)
                rel = "skills/research-engineering-mode/playbooks/session-pickup.md"
                target = tmp_root / rel
                original = target.read_text(encoding="utf-8")
                target.write_text(original + ("\n" * 10), encoding="utf-8")
                errors = self._run_validator(tmp_root, validate.validate_playbooks)
                self.assertTrue(
                    any(rel in err and "expected 12-22 lines" in err for err in errors),
                    errors,
                )

        with self.subTest(case="below_12_lines"):
            with tempfile.TemporaryDirectory() as tmp:
                tmp_root = Path(tmp)
                _copy_scanned_trees(tmp_root)
                rel = "skills/research-engineering-mode/playbooks/prototype.md"
                target = tmp_root / rel
                lines = [l for l in target.read_text(encoding="utf-8").splitlines() if l.strip()]
                target.write_text("\n".join(lines[:11]) + "\n", encoding="utf-8")
                errors = self._run_validator(tmp_root, validate.validate_playbooks)
                self.assertTrue(
                    any(rel in err and "expected 12-22 lines" in err for err in errors),
                    errors,
                )

        with self.subTest(case="missing_playbook_file_changes_count"):
            with tempfile.TemporaryDirectory() as tmp:
                tmp_root = Path(tmp)
                _copy_scanned_trees(tmp_root)
                rel = "skills/research-engineering-mode/playbooks/data-audit.md"
                (tmp_root / rel).unlink()
                errors = self._run_validator(tmp_root, validate.validate_playbooks)
                self.assertTrue(
                    any("expected 39 internal playbook docs, found 38" in err for err in errors),
                    errors,
                )


if __name__ == "__main__":
    unittest.main()
