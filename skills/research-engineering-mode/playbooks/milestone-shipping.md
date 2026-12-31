# Research milestone shipping

- **Trigger:** All planned tasks for a phase, release, or research milestone are complete and ready to freeze, audit, and promote locally before optional remote submission via [open PR](open-pr.md).
- **Roles:** Master (freezes candidate, verifies completeness, promotes contiguous accepted state); `code-worker` (runs declared phase gate and updates docs/manifests); independent `code-reviewer`, `scope-reviewer`, and `reproducibility-reviewer` (plus `evaluation-reviewer`/`biology-reviewer` for scientific claims).

1. Freeze the candidate milestone commit/tag, artifact manifest, and evidence package; pause unrelated changes.
2. Verify every required task and reviewer verdict matches current code, config, data, and output fingerprints.
3. Audit claims, metrics, uncertainty, reproducibility records, and unresolved risks against cited primary artifacts.
4. Run the declared milestone phase gate (not every speculative check) and capture verbatim outputs.
5. Confirm docs, `RESEARCH.md`/`HANDOFF.md`, and decision logs describe the shipped state and recovery point.
6. Promote or release only the contiguous accepted state and record the milestone ID, commit SHA, fingerprints, and rollback tag; do not push remotely without operator authorization.

- **Failure / abort:** If any required review is missing, fingerprints are stale, a claim is ungrounded, or the phase gate fails, hold release and route only the offending unit for revision; never ship partial/unreviewed state or silently omit failed results.
- **Artifacts:** Frozen milestone manifest and fingerprints, phase-gate output, reviewer reports, updated docs/decision log, and milestone ID + recovery tag.
- **Exit:** `MILESTONE_SHIPPED` | `READY_FOR_PR` | `GATE_FAILED` | `EVIDENCE_INCOMPLETE` | `BLOCKED_BY_APPROVAL`
