"""Offline unit tests for code-mediated `compio review-loop` using fake CLIs."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import review_loop


FAKE_CLI = """#!{python}
import json, os, sys
from pathlib import Path

name = Path(sys.argv[0]).name
argv = sys.argv[1:]
if "--version" in argv:
    print(name + " 99.review-loop-test")
    sys.exit(0)
if argv[:2] == ["auth", "status"]:
    print(json.dumps({{"authMethod": "claude.ai"}}))
    sys.exit(0)
if argv[:2] == ["login", "status"]:
    print("Logged in using ChatGPT")
    sys.exit(0)

prompt = sys.stdin.read()
workspace = Path.cwd()
log_file = Path(os.environ["REVIEW_LOOP_TRACE"])
is_resume = "Master-reviewed resume instructions" in prompt

# Extract Task ID and Objective from the task header (not embedded Review Packet)
task_id = "UNKNOWN"
objective = ""
for line in prompt.splitlines():
    if line.startswith("Task ID: ") and task_id == "UNKNOWN":
        task_id = line.split("Task ID: ", 1)[1].strip()
    elif line.startswith("Objective: ") and not objective:
        objective = line.split("Objective: ", 1)[1].strip()

with log_file.open("a", encoding="utf-8") as fh:
    fh.write(json.dumps({{"task_id": task_id, "provider": name, "is_resume": is_resume}}) + "\\n")

# Worker scenarios
if objective == "WORKER_CHECK_FIX":
    target = workspace / "value.txt"
    if not is_resume:
        target.write_text("bad\\n", encoding="utf-8")
        response = "wrote initial value.txt (bad)"
    else:
        assert "Deterministic check failed before review" in prompt
        target.write_text("good\\n", encoding="utf-8")
        response = "fixed value.txt to good"
elif objective == "WORKER_REVISE_FIX":
    target = workspace / "code.py"
    if not is_resume:
        target.write_text("X = 1\\n", encoding="utf-8")
        response = "implemented X = 1"
    else:
        assert "Please change X to 2" in prompt
        target.write_text("X = 2\\n", encoding="utf-8")
        response = "updated X = 2 per reviewer feedback"
elif objective == "WORKER_ALWAYS_OK":
    (workspace / "code.py").write_text("X = 1\\n", encoding="utf-8")
    response = "candidate ready"

# Reviewer scenarios
elif objective == "REVIEWER_PASS_IF_GOOD":
    assert "# Review Packet" in prompt
    assert (workspace / "value.txt").read_text(encoding="utf-8").strip() == "good"
    response = "Verified value.txt is good.\\nVERDICT: PASS"
elif objective == "REVIEWER_REVISE_THEN_PASS":
    assert "# Review Packet" in prompt
    content = (workspace / "code.py").read_text(encoding="utf-8").strip()
    if content == "X = 1":
        response = "Finding: Please change X to 2.\\nVERDICT: REVISE"
    else:
        response = "Verified X = 2.\\nVERDICT: PASS"
elif objective == "REVIEWER_ALWAYS_REVISE":
    assert "# Review Packet" in prompt
    response = "Finding: Still needs work.\\nVERDICT: REVISE"
elif objective == "REVIEWER_ALWAYS_BLOCK":
    assert "# Review Packet" in prompt
    response = "Critical biological validity flaw.\\nVERDICT: BLOCK"
elif objective == "REVIEWER_BUDGET_EXCEEDED":
    assert "# Review Packet" in prompt
    response = "Could not complete full blast-radius check.\\nVERDICT: INCONCLUSIVE (REVIEW_BUDGET_EXCEEDED)"
elif objective == "REVIEWER_UNPARSEABLE":
    assert "# Review Packet" in prompt
    response = "Everything looks fine to me, probably good enough."
else:
    response = "VERDICT: PASS"

if name == "claude":
    print(json.dumps({{
        "type": "result",
        "subtype": "success",
        "is_error": False,
        "result": response,
        "session_id": "fixture",
    }}))
else:
    print(json.dumps({{"type": "item.completed", "item": {{"type": "agent_message", "text": response}}}}))
    print(json.dumps({{"type": "turn.completed", "usage": {{}}}}))
"""


class VerdictParserTests(unittest.TestCase):
    def test_parse_verdict_fail_closed(self):
        self.assertEqual(review_loop.parse_verdict("All good.\nVERDICT: PASS"), "PASS")
        self.assertEqual(review_loop.parse_verdict("All good.\nVERDICT: **PASS**."), "PASS")
        self.assertEqual(review_loop.parse_verdict("Fix line 3.\n**VERDICT:** **REVISE**"), "REVISE")
        self.assertEqual(review_loop.parse_verdict("Fatal flaw.\nVERDICT: BLOCK"), "BLOCK")
        self.assertEqual(
            review_loop.parse_verdict("Stopped.\nVERDICT: INCONCLUSIVE (REVIEW_BUDGET_EXCEEDED)"),
            "INCONCLUSIVE",
        )
        self.assertEqual(review_loop.parse_verdict("PASS"), "PASS")
        self.assertEqual(review_loop.parse_verdict("**REVISE**"), "REVISE")
        # Qualified, negated, ambiguous, or missing PASS/verdicts MUST fail closed to INCONCLUSIVE
        self.assertEqual(review_loop.parse_verdict("VERDICT: PASS is NOT warranted here."), "INCONCLUSIVE")
        self.assertEqual(review_loop.parse_verdict("VERDICT: PASS conditionally if you fix line 10."), "INCONCLUSIVE")
        self.assertEqual(review_loop.parse_verdict("VERDICT: PASS (pending critical bug fix)"), "INCONCLUSIVE")
        self.assertEqual(review_loop.parse_verdict("Looks good to me!"), "INCONCLUSIVE")
        self.assertEqual(review_loop.parse_verdict("VERDICT: PASS or REVISE"), "INCONCLUSIVE")
        self.assertEqual(review_loop.parse_verdict(""), "INCONCLUSIVE")
        self.assertEqual(review_loop.parse_verdict(None), "INCONCLUSIVE")

    def test_run_check_cmds_sanitizes_env_and_sets_worker_role(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            dirty_env = dict(
                os.environ,
                COMPIO_MASTER_TOKEN="secret-token",
                COMPIO_MASTER_SESSION="a" * 32,
                COMPIO_MASTER_AUTHORITY="secret-auth",
                ANTHROPIC_API_KEY="sk-ant-secret",
            )
            script = (
                "import json, os; "
                "keys = ['COMPIO_MASTER_TOKEN', 'COMPIO_MASTER_SESSION', 'COMPIO_MASTER_AUTHORITY', 'ANTHROPIC_API_KEY', 'COMPIO_EXECUTION_ROLE']; "
                "print(json.dumps({k: os.environ.get(k) for k in keys}))"
            )
            with patch.dict(os.environ, dirty_env, clear=True):
                results = review_loop.run_check_cmds([f'{sys.executable} -c "{script}"'], ws)
            self.assertEqual(len(results), 1)
            self.assertTrue(results[0]["passed"], results[0])
            observed = json.loads(results[0]["stdout_tail"])
            self.assertIsNone(observed["COMPIO_MASTER_TOKEN"])
            self.assertIsNone(observed["COMPIO_MASTER_SESSION"])
            self.assertIsNone(observed["COMPIO_MASTER_AUTHORITY"])
            self.assertIsNone(observed["ANTHROPIC_API_KEY"])
            self.assertEqual(observed["COMPIO_EXECUTION_ROLE"], "worker")


class ReviewLoopTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.project = self.root / "project"
        self.project.mkdir()
        self.bin = self.root / "bin"
        self.bin.mkdir()
        for name in ("claude", "codex"):
            p = self.bin / name
            p.write_text(FAKE_CLI.format(python=sys.executable), encoding="utf-8")
            p.chmod(0o700)
        self.trace_file = self.root / "trace.jsonl"
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("COMPIO_", "PSTACK_"))}
        self.env.update(
            PATH=str(self.bin) + os.pathsep + os.environ.get("PATH", ""),
            REVIEW_LOOP_TRACE=str(self.trace_file),
            COMPIO_ENABLE_BRIDGE="1",
        )
        self.evidence = self.project / "qualification.txt"
        self.evidence.write_text("SYNTHETIC TEST ONLY", encoding="utf-8")

        rc, claimed = self.call("claim", "--provider", "claude")
        self.assertEqual(rc, 0, claimed)
        self.token = claimed["master_token"]
        self.env["COMPIO_MASTER_TOKEN"] = self.token

        # Qualify claude for candidate-write (default sonnet) and read-only (sonnet + haiku)
        for args in (
            ("qualify", "claude", "--access", "candidate-write", "--evidence", str(self.evidence), "--confirm"),
            ("qualify", "claude", "--access", "read-only", "--evidence", str(self.evidence), "--confirm"),
            ("qualify", "claude", "--access", "read-only", "--model", "claude-haiku-5-5", "--evidence", str(self.evidence), "--confirm"),
        ):
            rc, res = self.call(*args)
            self.assertEqual(rc, 0, res)

    def call(self, *args, env=None):
        cmd = [sys.executable, str(ROOT / "scripts/compio.py"), "--project", str(self.project), *args]
        p = subprocess.run(cmd, env=env or self.env, text=True, capture_output=True, timeout=30)
        return p.returncode, json.loads(p.stdout)

    def trace(self):
        if not self.trace_file.exists():
            return []
        return [json.loads(line) for line in self.trace_file.read_text(encoding="utf-8").splitlines() if line.strip()]

    def write_task(self, tid: str, role: str, objective: str, access: str, **extra) -> str:
        data = {
            "id": tid,
            "role": role,
            "objective": objective,
            "contract": f"Synthetic contract for {objective}",
            "providers": ["claude"],
            "access": access,
            "timeout_s": 15,
        }
        data.update(extra)
        path = self.project / f"{tid}.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return str(path)

    def test_deterministic_check_fail_retries_worker_before_calling_reviewer(self):
        worker = self.write_task(
            "W-CHECK",
            "code-worker",
            "WORKER_CHECK_FIX",
            "candidate-write",
            write_paths=["value.txt"],
        )
        reviewer = self.write_task(
            "R-CHECK",
            "code-reviewer",
            "REVIEWER_PASS_IF_GOOD",
            "read-only",
            model_profile="routine_review",
        )
        check_cmd = f"{sys.executable} -c \"from pathlib import Path; import sys; sys.exit(0 if Path('value.txt').read_text().strip() == 'good' else 1)\""
        rc, res = self.call(
            "review-loop",
            "--worker-task", worker,
            "--reviewer-task", reviewer,
            "--check-cmd", check_cmd,
        )
        self.assertEqual(rc, 0, res)
        self.assertEqual(res["status"], "READY_FOR_MASTER_ACCEPTANCE")
        self.assertEqual(res["worker_task"], "W-CHECK")
        self.assertEqual(res["worker_attempt"], "a002")
        self.assertEqual(res["verdicts"], {"R-CHECK": "PASS"})
        self.assertEqual(len(res["rounds"]), 2)
        # Round 0 failed deterministic check -> 0 reviewer runs!
        self.assertEqual(res["rounds"][0]["reviewers"], [])
        self.assertFalse(res["rounds"][0]["checks"][0]["passed"])
        # Trace confirms reviewer ran ONLY once (round 1), never on round 0
        events = self.trace()
        self.assertEqual([e["task_id"] for e in events], ["W-CHECK", "W-CHECK", "R-CHECK-r1"])
        # Task remains UNREVIEWED (never auto-accepted)
        status = self.call("status")[1]
        self.assertEqual(status["tasks"]["W-CHECK"]["acceptance"], "UNREVIEWED")

    def test_revise_round_retries_with_findings_then_passes_without_auto_accept(self):
        worker = self.write_task(
            "W-REV",
            "code-worker",
            "WORKER_REVISE_FIX",
            "candidate-write",
            write_paths=["code.py"],
        )
        reviewer = self.write_task(
            "R-CODE",
            "code-reviewer",
            "REVIEWER_REVISE_THEN_PASS",
            "read-only",
            model_profile="routine_review",
        )
        rc, res = self.call(
            "review-loop",
            "--worker-task", worker,
            "--reviewer-task", reviewer,
        )
        self.assertEqual(rc, 0, res)
        self.assertEqual(res["status"], "READY_FOR_MASTER_ACCEPTANCE")
        self.assertEqual(res["worker_attempt"], "a002")
        self.assertEqual(res["verdicts"], {"R-CODE": "PASS"})
        self.assertEqual(len(res["rounds"]), 2)
        self.assertEqual(res["rounds"][0]["reviewers"][0]["verdict"], "REVISE")
        self.assertEqual(res["rounds"][1]["reviewers"][0]["verdict"], "PASS")
        # Review packets archived in .compio/runs/W-REV/
        self.assertTrue((self.project / res["review_packet"]).is_file())
        # Never auto-accepted
        status = self.call("status")[1]
        self.assertEqual(status["tasks"]["W-REV"]["acceptance"], "UNREVIEWED")

    def test_parallel_reviewers_block_escalates_immediately_without_retry(self):
        worker = self.write_task(
            "W-PAR",
            "code-worker",
            "WORKER_ALWAYS_OK",
            "candidate-write",
            write_paths=["code.py"],
        )
        code_rev = self.write_task(
            "R-CODE",
            "code-reviewer",
            "REVIEWER_ALWAYS_REVISE",
            "read-only",
            model_profile="routine_review",
        )
        bio_rev = self.write_task(
            "R-BIO",
            "biology-reviewer",
            "REVIEWER_ALWAYS_BLOCK",
            "read-only",
            model_profile="complex_review",
        )
        rc, res = self.call(
            "review-loop",
            "--worker-task", worker,
            "--reviewer-task", code_rev,
            "--reviewer-task", bio_rev,
        )
        self.assertEqual(rc, 2, res)
        self.assertEqual(res["status"], "ESCALATE_TO_MASTER")
        self.assertEqual(res["reason"], "REVIEW_BLOCK_OR_INCONCLUSIVE")
        self.assertEqual(res["round"], 0)
        self.assertEqual(res["verdicts"], {"R-CODE": "REVISE", "R-BIO": "BLOCK"})
        # Worker must NOT be retried when any reviewer returns BLOCK
        worker_runs = [e for e in self.trace() if e["task_id"] == "W-PAR"]
        self.assertEqual(len(worker_runs), 1)

    def test_inconclusive_and_unparseable_verdicts_fail_closed(self):
        for suffix, objective in (
            ("BUDGET", "REVIEWER_BUDGET_EXCEEDED"),
            ("UNPARSE", "REVIEWER_UNPARSEABLE"),
        ):
            with self.subTest(case=suffix):
                worker = self.write_task(
                    f"W-{suffix}",
                    "code-worker",
                    "WORKER_ALWAYS_OK",
                    "candidate-write",
                    write_paths=["code.py"],
                )
                reviewer = self.write_task(
                    f"R-{suffix}",
                    "code-reviewer",
                    objective,
                    "read-only",
                    model_profile="routine_review",
                )
                rc, res = self.call(
                    "review-loop",
                    "--worker-task", worker,
                    "--reviewer-task", reviewer,
                )
                self.assertEqual(rc, 2, res)
                self.assertEqual(res["status"], "ESCALATE_TO_MASTER")
                self.assertEqual(res["reason"], "REVIEW_BLOCK_OR_INCONCLUSIVE")
                self.assertEqual(res["verdicts"], {f"R-{suffix}": "INCONCLUSIVE"})

    def test_max_revises_exceeded_and_bounds_enforced(self):
        worker = self.write_task(
            "W-MAX",
            "code-worker",
            "WORKER_ALWAYS_OK",
            "candidate-write",
            write_paths=["code.py"],
        )
        reviewer = self.write_task(
            "R-MAX",
            "code-reviewer",
            "REVIEWER_ALWAYS_REVISE",
            "read-only",
            model_profile="routine_review",
        )
        # Reject max_revises > 2 and < 0 fail-closed
        for bad in ("3", "-1"):
            rc, res = self.call(
                "review-loop",
                "--worker-task", worker,
                "--reviewer-task", reviewer,
                "--max-revises", bad,
            )
            self.assertEqual(rc, 2, res)
            self.assertEqual(res["status"], "BLOCKED")
            self.assertIn("max_revises", res["reason"])

        # With max_revises=1: round 0 (REVISE) + round 1 (REVISE) -> ESCALATE_TO_MASTER
        rc, res = self.call(
            "review-loop",
            "--worker-task", worker,
            "--reviewer-task", reviewer,
            "--max-revises", "1",
        )
        self.assertEqual(rc, 2, res)
        self.assertEqual(res["status"], "ESCALATE_TO_MASTER")
        self.assertEqual(res["reason"], "MAX_REVISES_EXCEEDED")
        self.assertEqual(len(res["rounds"]), 2)
        self.assertEqual(res["verdicts"], {"R-MAX": "REVISE"})
        self.assertEqual(res["verdict_rounds"], {"R-MAX": 1})

    def test_upfront_reviewer_task_validation_rejects_invalid_configs(self):
        worker = self.write_task(
            "W-VAL",
            "code-worker",
            "WORKER_ALWAYS_OK",
            "candidate-write",
            write_paths=["code.py"],
        )
        # 1. candidate-write reviewer task rejected
        writable_rev = self.write_task(
            "R-WRITE",
            "code-worker",
            "REVIEWER_PASS_IF_GOOD",
            "candidate-write",
            write_paths=["other.txt"],
        )
        rc, res = self.call("review-loop", "--worker-task", worker, "--reviewer-task", writable_rev)
        self.assertEqual(rc, 2, res)
        self.assertEqual(res["status"], "BLOCKED")
        self.assertIn("read-only", res["reason"])

        # 2. mismatched-workspace reviewer task rejected
        other_ws = self.root / "other-workspace"
        other_ws.mkdir()
        mismatch_rev = self.write_task(
            "R-WS",
            "code-reviewer",
            "REVIEWER_PASS_IF_GOOD",
            "read-only",
            workspace=str(other_ws),
        )
        rc, res = self.call("review-loop", "--worker-task", worker, "--reviewer-task", mismatch_rev)
        self.assertEqual(rc, 2, res)
        self.assertEqual(res["status"], "BLOCKED")
        self.assertIn("workspace must match", res["reason"])

        # 3. reviewer depending on worker_id rejected
        dep_rev = self.write_task(
            "R-DEP",
            "code-reviewer",
            "REVIEWER_PASS_IF_GOOD",
            "read-only",
            dependencies=["W-VAL"],
        )
        rc, res = self.call("review-loop", "--worker-task", worker, "--reviewer-task", dep_rev)
        self.assertEqual(rc, 2, res)
        self.assertEqual(res["status"], "BLOCKED")
        self.assertIn("cannot depend on the unaccepted worker task", res["reason"])

        # No worker dispatches occurred for any of the upfront rejections
        self.assertEqual(self.trace(), [])

    def test_verdict_rounds_tracks_partial_reverification_accurately(self):
        worker = self.write_task(
            "W-VR",
            "code-worker",
            "WORKER_REVISE_FIX",
            "candidate-write",
            write_paths=["code.py"],
        )
        # R-SCOPE passes on round 0; R-CODE revises on round 0 and passes on round 1.
        scope_rev = self.write_task(
            "R-SCOPE",
            "scope-reviewer",
            "REVIEWER_ALWAYS_PASS",
            "read-only",
            model_profile="routine_review",
        )
        code_rev = self.write_task(
            "R-CODE",
            "code-reviewer",
            "REVIEWER_REVISE_THEN_PASS",
            "read-only",
            model_profile="routine_review",
        )
        rc, res = self.call(
            "review-loop",
            "--worker-task", worker,
            "--reviewer-task", scope_rev,
            "--reviewer-task", code_rev,
        )
        self.assertEqual(rc, 0, res)
        self.assertEqual(res["status"], "READY_FOR_MASTER_ACCEPTANCE")
        self.assertEqual(res["verdicts"], {"R-SCOPE": "PASS", "R-CODE": "PASS"})
        self.assertEqual(res["verdict_rounds"], {"R-SCOPE": 0, "R-CODE": 1})
        # R-SCOPE ran only on round 0 (reverify_all=False), while R-CODE ran on rounds 0 and 1
        task_ids = [e["task_id"] for e in self.trace()]
        self.assertIn("R-SCOPE-r0", task_ids)
        self.assertNotIn("R-SCOPE-r1", task_ids)
        self.assertIn("R-CODE-r0", task_ids)
        self.assertIn("R-CODE-r1", task_ids)


if __name__ == "__main__":
    unittest.main()
