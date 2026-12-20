#!/usr/bin/env python3
"""Code-mediated bounded review/revise loop for Compio.

Runs worker dispatch -> optional deterministic checks -> parallel specialist
reviewers -> bounded auto-revise without consuming Master LLM tokens during
mechanical revise rounds. Never calls `accept`; the Master always owns final
acceptance.
"""
from __future__ import annotations

import concurrent.futures
import json
import re
import shlex
import subprocess
import tempfile
from pathlib import Path

import compio

MAX_REVISES_LIMIT = 2
MAX_DIFF_BYTES = 24 * 1024
MAX_CHECK_TAIL_CHARS = 4000
MAX_WORKER_RESPONSE_CHARS = 6000
MAX_REVIEWER_FINDINGS_CHARS = 6000
DEFAULT_CHECK_TIMEOUT_S = 300

VALID_VERDICTS = ("PASS", "REVISE", "BLOCK", "INCONCLUSIVE")
VERDICT_LINE_RE = re.compile(
    r"^\s*(?:[-*]\s+)?(?:\*{1,2}|_|`)?VERDICT(?:\*{1,2}|_|`)?\s*:(?:(?:\*{1,2}|_|`)(?=\s))?\s*(.+?)\s*$",
    re.IGNORECASE | re.MULTILINE,
)
VERDICT_TOKEN_RE = re.compile(r"\b(PASS|REVISE|BLOCK|INCONCLUSIVE)\b", re.IGNORECASE)
EXACT_PASS_RE = re.compile(r"^(?:\*{1,2}|_|`)?PASS(?:\*{1,2}|_|`)?\.?$", re.IGNORECASE)
NON_PASS_VERDICT_RE = re.compile(
    r"^(?:\*{1,2}|_|`)?(REVISE|BLOCK|INCONCLUSIVE)(?:\*{1,2}|_|`)?(?:\s*\([^)]*\))?\.?$",
    re.IGNORECASE,
)


def _tail(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return f"... [truncated to last {limit} chars]\n" + text[-limit:]


def _head(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n... [truncated after {limit} chars]"


def _match_strict_verdict(candidate: str) -> str:
    """Match an unambiguous verdict string; PASS accepts no trailing prose or conditions."""
    text = candidate.strip()
    if EXACT_PASS_RE.fullmatch(text):
        return "PASS"
    match = NON_PASS_VERDICT_RE.fullmatch(text)
    if match:
        tokens = [m.group(1).upper() for m in VERDICT_TOKEN_RE.finditer(text)]
        if len(set(tokens)) == 1:
            return match.group(1).upper()
    return "INCONCLUSIVE"


def parse_verdict(text: str | None) -> str:
    """Fail-closed verdict parser. Returns PASS, REVISE, BLOCK, or INCONCLUSIVE."""
    if not isinstance(text, str) or not text.strip():
        return "INCONCLUSIVE"

    explicit_matches = list(VERDICT_LINE_RE.finditer(text))
    if explicit_matches:
        rhs = explicit_matches[-1].group(1).strip()
        return _match_strict_verdict(rhs)

    # Fallback: standalone final non-empty line only if completely unambiguous.
    non_empty = [line.strip() for line in text.splitlines() if line.strip()]
    if not non_empty:
        return "INCONCLUSIVE"
    last = non_empty[-1].lstrip("#-> \t").strip()
    return _match_strict_verdict(last)


def run_check_cmds(check_cmds: list[str], workspace: Path, env: dict[str, str] | None = None) -> list[dict]:
    """Run deterministic check commands in workspace with shell=False and worker_env()."""
    check_env = compio.bridge.worker_env() if env is None else env
    results: list[dict] = []
    for raw_cmd in check_cmds:
        argv = shlex.split(raw_cmd)
        try:
            proc = subprocess.run(
                argv,
                cwd=workspace,
                env=check_env,
                stdin=subprocess.DEVNULL,
                shell=False,
                capture_output=True,
                text=True,
                timeout=DEFAULT_CHECK_TIMEOUT_S,
            )
            results.append({
                "cmd": raw_cmd,
                "returncode": proc.returncode,
                "passed": proc.returncode == 0,
                "stdout_tail": _tail(proc.stdout or "", MAX_CHECK_TAIL_CHARS),
                "stderr_tail": _tail(proc.stderr or "", MAX_CHECK_TAIL_CHARS),
            })
        except subprocess.TimeoutExpired as exc:
            out = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            err = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
            results.append({
                "cmd": raw_cmd,
                "returncode": -1,
                "passed": False,
                "stdout_tail": _tail(out, MAX_CHECK_TAIL_CHARS),
                "stderr_tail": _tail(f"TIMEOUT after {DEFAULT_CHECK_TIMEOUT_S}s\n{err}", MAX_CHECK_TAIL_CHARS),
            })
        except OSError as exc:
            results.append({
                "cmd": raw_cmd,
                "returncode": -1,
                "passed": False,
                "stdout_tail": "",
                "stderr_tail": f"{type(exc).__name__}: {exc}",
            })
    return results


def capture_workspace_diff(workspace: Path, max_bytes: int = MAX_DIFF_BYTES) -> str:
    """Capture bounded git diff + status/untracked summary, or note if not a git repo."""
    try:
        probe = subprocess.run(
            ["git", "rev-parse", "--is-inside-work-tree"],
            cwd=workspace,
            shell=False,
            capture_output=True,
            text=True,
            timeout=15,
        )
    except (OSError, subprocess.TimeoutExpired):
        return "Workspace git status unavailable; inspect changed files directly via targeted reads."

    if probe.returncode != 0 or probe.stdout.strip().lower() != "true":
        return "Workspace is not a git repository; inspect changed files directly via targeted reads."

    def _git(*args: str) -> str:
        try:
            p = subprocess.run(
                ["git", *args],
                cwd=workspace,
                shell=False,
                capture_output=True,
                text=True,
                timeout=30,
            )
            return p.stdout if p.returncode == 0 else ""
        except (OSError, subprocess.TimeoutExpired):
            return ""

    status_short = _git("status", "--short").strip()
    untracked = _git("ls-files", "--others", "--exclude-standard").strip()
    unstaged = _git("diff")
    staged = _git("diff", "--cached")

    parts: list[str] = []
    if status_short:
        parts.append("### Git status (`git status --short`)\n```text\n" + status_short + "\n```")
    if untracked:
        parts.append("### Untracked files\n```text\n" + untracked + "\n```")

    combined_diff = ""
    if staged and unstaged:
        combined_diff = "# Staged diff\n" + staged + "\n# Unstaged diff\n" + unstaged
    elif staged:
        combined_diff = staged
    elif unstaged:
        combined_diff = unstaged

    if combined_diff:
        encoded = combined_diff.encode("utf-8", errors="replace")
        if len(encoded) > max_bytes:
            truncated = encoded[:max_bytes].decode("utf-8", errors="ignore")
            changed_files = [
                line[3:].strip() for line in status_short.splitlines() if len(line) > 3
            ]
            pointer = ", ".join(changed_files) if changed_files else "the changed files listed above"
            parts.append(
                "### Git diff (truncated)\n```diff\n"
                + truncated
                + f"\n```\n[Diff truncated at {max_bytes} bytes. Inspect full hunks via targeted reads of: {pointer}]"
            )
        else:
            parts.append("### Git diff\n```diff\n" + combined_diff + "\n```")
    else:
        parts.append("### Git diff\n(no tracked git diff)")

    return "\n\n".join(parts)


def _read_candidate_response(store: compio.Store, dispatch_result: dict) -> str:
    rel = dispatch_result.get("result")
    if not rel:
        return ""
    path = store.project / rel
    if not path.is_file():
        return ""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        resp = data.get("response", "")
        return resp if isinstance(resp, str) else ""
    except (OSError, ValueError):
        return ""


def build_review_packet(
    worker_spec: dict,
    worker_result: dict,
    worker_response: str,
    check_results: list[dict],
    diff_section: str,
    revise_round: int,
) -> str:
    """Build the compact Review Packet archived in .compio/runs and embedded in reviewer tasks."""
    lines = [
        f"# Review Packet (Round {revise_round})",
        "",
        "## Worker Task Contract",
        f"- Task ID: `{worker_spec['id']}`",
        f"- Role: `{worker_spec['role']}`",
        f"- Attempt: `{worker_result.get('attempt', 'unknown')}`",
        f"- Objective: {worker_spec['objective']}",
        f"- Write paths: `{json.dumps(worker_spec.get('write_paths', []))}`",
        f"- Inputs: `{json.dumps(worker_spec.get('inputs', []))}`",
        "",
        "### Original Contract (verbatim)",
        worker_spec["contract"],
        "",
        "## Workspace Diff",
        diff_section,
        "",
        "## Deterministic Check Outcomes",
    ]
    if not check_results:
        lines.append("No deterministic check commands were configured for this review loop.")
    else:
        for check in check_results:
            status_label = "PASS" if check["passed"] else f"FAIL (rc={check['returncode']})"
            lines.append(f"- `{check['cmd']}` -> {status_label}")
            if check["stdout_tail"].strip():
                lines.append("  stdout tail:\n```text\n" + _tail(check["stdout_tail"].strip(), 1000) + "\n```")
            if check["stderr_tail"].strip():
                lines.append("  stderr tail:\n```text\n" + _tail(check["stderr_tail"].strip(), 1000) + "\n```")

    lines.extend([
        "",
        "## Worker Candidate Summary",
        _head(worker_response.strip() or "(empty worker response)", MAX_WORKER_RESPONSE_CHARS),
        "",
        "## Review Instructions",
        "Diff-first + targeted blast-radius check. Trace callers, boundaries, and domain, math, or architectural logic outside the diff whenever needed (including scientific/ML/bio invariants in research code). "
        "End with a single explicit line `VERDICT: PASS`, `VERDICT: REVISE`, `VERDICT: BLOCK`, or `VERDICT: INCONCLUSIVE`.",
    ])
    return "\n".join(lines)


def _format_check_failure_resume(check_results: list[dict]) -> str:
    failed = [c for c in check_results if not c["passed"]]
    blocks = []
    for item in failed:
        part = [f"Failed check: `{item['cmd']}` (exit code {item['returncode']})"]
        if item["stdout_tail"].strip():
            part.append("stdout tail:\n" + item["stdout_tail"].strip())
        if item["stderr_tail"].strip():
            part.append("stderr tail:\n" + item["stderr_tail"].strip())
        blocks.append("\n".join(part))
    return (
        "Deterministic check failed before review.\n\n"
        + "\n\n".join(blocks)
        + "\n\nFix the failing deterministic check within the original task contract and write_paths; "
        "do not weaken gates or protocol."
    )


def _format_revise_resume(revise_entries: list[dict]) -> str:
    blocks = []
    for entry in revise_entries:
        findings = _head(entry.get("response", "").strip() or "(no reviewer text)", MAX_REVIEWER_FINDINGS_CHARS)
        blocks.append(f"Reviewer `{entry['reviewer_id']}` (role `{entry['role']}`) returned REVISE:\n{findings}")
    return (
        "Reviewer feedback requiring revision:\n\n"
        + "\n\n---\n\n".join(blocks)
        + "\n\nApply ONLY fixes within the original task contract and write_paths; "
        "do not modify gates, protocol, or architecture; escalate if a fix requires changing the spec."
    )


def run_loop(
    store: compio.Store,
    token: str | None,
    worker_task: str | Path,
    reviewer_tasks: list[str | Path],
    check_cmds: list[str] | None = None,
    max_revises: int = 2,
    reverify_all: bool = False,
    runtime=None,
) -> dict:
    """Execute a bounded code-mediated worker/reviewer loop. Never auto-accepts."""
    rt = runtime or compio
    rt.require(rt.bridge.execution_role() != "worker", "workers cannot run review-loop")
    state = store.read()
    store.master(state, token)

    rt.require(
        isinstance(max_revises, int) and not isinstance(max_revises, bool) and 0 <= max_revises <= MAX_REVISES_LIMIT,
        f"max_revises must be an integer between 0 and {MAX_REVISES_LIMIT}",
    )
    rt.require(bool(reviewer_tasks), "at least one reviewer task is required")

    check_cmds = list(check_cmds or [])
    for raw_cmd in check_cmds:
        rt.require(isinstance(raw_cmd, str) and bool(shlex.split(raw_cmd)), f"invalid check command: {raw_cmd!r}")

    worker_spec, worker_workspace, _ = rt.task_load(store.project, worker_task)
    worker_id = worker_spec["id"]

    # Load and validate reviewer templates upfront without mutating source files.
    reviewer_specs: list[dict] = []
    seen_reviewer_ids: set[str] = set()
    for path in reviewer_tasks:
        raw_obj = json.loads(Path(path).read_text(encoding="utf-8"))
        validated, reviewer_workspace, _ = rt.task_load(store.project, path)
        rt.require(validated["access"] == "read-only", "review-loop reviewer tasks must be read-only")
        rt.require(reviewer_workspace == worker_workspace, "review-loop reviewer workspace must match worker workspace")
        rt.require(
            worker_id not in validated.get("dependencies", []),
            "review-loop reviewer task cannot depend on the unaccepted worker task",
        )
        base_id = validated["id"]
        rt.require(base_id not in seen_reviewer_ids, f"duplicate reviewer task id: {base_id}")
        rt.require(
            rt.ID.fullmatch(f"{base_id}-r{max_revises}"),
            f"reviewer task id too long for round suffix: {base_id}",
        )
        seen_reviewer_ids.add(base_id)
        reviewer_specs.append({"id": base_id, "role": validated["role"], "raw": raw_obj})

    history: list[dict] = []
    final_verdicts: dict[str, str] = {}
    verdict_rounds: dict[str, int] = {}
    active_reviewers = list(reviewer_specs)
    resume_note: str | None = None

    for revise_round in range(max_revises + 1):
        worker_result = rt.dispatch(
            store,
            token,
            str(worker_task),
            retry=(revise_round > 0),
            resume_evidence=resume_note,
        )
        round_record: dict = {
            "round": revise_round,
            "worker": worker_result,
            "checks": [],
            "reviewers": [],
        }

        if worker_result.get("status") != "CANDIDATE":
            history.append(round_record)
            return {
                "status": "ESCALATE_TO_MASTER",
                "reason": "WORKER_NOT_CANDIDATE",
                "round": revise_round,
                "worker": worker_result,
                "verdict_rounds": dict(verdict_rounds),
                "rounds": history,
            }

        if check_cmds:
            check_results = run_check_cmds(check_cmds, worker_workspace, env=rt.bridge.worker_env())
            round_record["checks"] = check_results
            if not all(item["passed"] for item in check_results):
                history.append(round_record)
                if revise_round < max_revises:
                    resume_note = _format_check_failure_resume(check_results)
                    continue
                return {
                    "status": "ESCALATE_TO_MASTER",
                    "reason": "DETERMINISTIC_CHECK_FAILED",
                    "round": revise_round,
                    "worker": worker_result,
                    "verdict_rounds": dict(verdict_rounds),
                    "rounds": history,
                }

        worker_response = _read_candidate_response(store, worker_result)
        diff_section = capture_workspace_diff(worker_workspace)
        packet_text = build_review_packet(
            worker_spec=worker_spec,
            worker_result=worker_result,
            worker_response=worker_response,
            check_results=round_record["checks"],
            diff_section=diff_section,
            revise_round=revise_round,
        )

        packet_dir = store.root / "runs" / worker_id
        packet_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
        packet_path = packet_dir / f"review-packet-r{revise_round}.md"
        packet_path.write_text(packet_text, encoding="utf-8")
        packet_rel = str(packet_path.relative_to(store.project))
        round_record["review_packet"] = packet_rel

        def _dispatch_reviewer(spec: dict, temp_dir: Path) -> dict:
            round_tid = f"{spec['id']}-r{revise_round}"
            task_copy = dict(spec["raw"])
            task_copy["id"] = round_tid
            task_copy["contract"] = spec["raw"]["contract"].rstrip() + "\n\n---\n\n" + packet_text
            task_path = temp_dir / f"{round_tid}.json"
            task_path.write_text(json.dumps(task_copy, indent=2, ensure_ascii=False), encoding="utf-8")
            try:
                dispatch_res = rt.dispatch(store, token, str(task_path))
            except Exception as exc:  # fail-closed on any reviewer dispatch error
                return {
                    "reviewer_id": spec["id"],
                    "round_task_id": round_tid,
                    "role": spec["role"],
                    "dispatch": {"status": "FAILED", "reason": str(exc)},
                    "verdict": "INCONCLUSIVE",
                    "reason": "REVIEWER_EXECUTION_FAILED",
                    "response": "",
                }
            if dispatch_res.get("status") != "CANDIDATE":
                return {
                    "reviewer_id": spec["id"],
                    "round_task_id": round_tid,
                    "role": spec["role"],
                    "dispatch": dispatch_res,
                    "verdict": "INCONCLUSIVE",
                    "reason": "REVIEWER_EXECUTION_FAILED",
                    "response": "",
                }
            response = _read_candidate_response(store, dispatch_res)
            verdict = parse_verdict(response)
            return {
                "reviewer_id": spec["id"],
                "round_task_id": round_tid,
                "role": spec["role"],
                "dispatch": dispatch_res,
                "verdict": verdict,
                "response": response,
            }

        with tempfile.TemporaryDirectory(prefix="compio-review-loop-") as tmp_name:
            tmp_dir = Path(tmp_name)
            with concurrent.futures.ThreadPoolExecutor(max_workers=len(active_reviewers)) as pool:
                futures = [pool.submit(_dispatch_reviewer, spec, tmp_dir) for spec in active_reviewers]
                reviewer_outcomes = [future.result() for future in futures]

        round_record["reviewers"] = [
            {k: v for k, v in outcome.items() if k != "response"}
            for outcome in reviewer_outcomes
        ]
        history.append(round_record)

        for outcome in reviewer_outcomes:
            final_verdicts[outcome["reviewer_id"]] = outcome["verdict"]
            verdict_rounds[outcome["reviewer_id"]] = revise_round

        if any(outcome["verdict"] in {"BLOCK", "INCONCLUSIVE"} for outcome in reviewer_outcomes):
            return {
                "status": "ESCALATE_TO_MASTER",
                "reason": "REVIEW_BLOCK_OR_INCONCLUSIVE",
                "round": revise_round,
                "worker": worker_result,
                "verdicts": dict(final_verdicts),
                "verdict_rounds": dict(verdict_rounds),
                "review_packet": packet_rel,
                "rounds": history,
            }

        if len(final_verdicts) == len(reviewer_specs) and all(v == "PASS" for v in final_verdicts.values()):
            return {
                "status": "READY_FOR_MASTER_ACCEPTANCE",
                "worker_task": worker_id,
                "worker_attempt": worker_result["attempt"],
                "verdicts": dict(final_verdicts),
                "verdict_rounds": dict(verdict_rounds),
                "review_packet": packet_rel,
                "rounds": history,
            }

        # At least one REVISE and zero BLOCK/INCONCLUSIVE.
        if revise_round < max_revises:
            revise_entries = [o for o in reviewer_outcomes if o["verdict"] == "REVISE"]
            resume_note = _format_revise_resume(revise_entries)
            if reverify_all:
                active_reviewers = list(reviewer_specs)
            else:
                active_reviewers = [r for r in reviewer_specs if final_verdicts.get(r["id"]) != "PASS"]
            continue

        return {
            "status": "ESCALATE_TO_MASTER",
            "reason": "MAX_REVISES_EXCEEDED",
            "round": revise_round,
            "worker": worker_result,
            "verdicts": dict(final_verdicts),
            "verdict_rounds": dict(verdict_rounds),
            "review_packet": packet_rel,
            "rounds": history,
        }

    # Unreachable defensively
    return {
        "status": "ESCALATE_TO_MASTER",
        "reason": "MAX_REVISES_EXCEEDED",
        "verdict_rounds": dict(verdict_rounds),
        "rounds": history,
    }
