# Open a research-engineering PR

- **Trigger:** An accepted task or shipped milestone (e.g., from [milestone shipping](milestone-shipping.md)) is ready for external or remote pull-request review.
- **Roles:** Master (verifies gates, prepares PR summary, requests explicit operator authorization); `code-worker` (orders commits, runs final pre-PR gate, pushes/opens PR only after authorization); `code-reviewer` and `scope-reviewer` (prior acceptance required).

1. Confirm an accepted task or milestone, clean focused diff, current fingerprints, passing verification and reviewer gates, and zero `.compio/` runtime state or secrets.
2. Order commits so each leaves a verifiable state; verify no unintended large or raw artifacts are staged.
3. Draft a concise title and PR body covering goal, evidence, scope, tradeoffs, blast radius, verification commands/outputs, linked logs/tables/reviewer reports, and scientific consequences.
4. State unresolved risks and which results or downstream artifacts become invalid if the PR changes.
5. **Operator authorization gate:** present the branch, remote target, commit range, and PR draft and wait for explicit operator approval before pushing any branch or opening/updating a remote PR (never force-push without explicit authorization).
6. After authorized creation, record PR URL, commit SHA, and draft/ready status; mark ready for review only when all declared pre-review gates pass.

- **Failure / abort:** Without explicit operator authorization, keep commits local and stop (`AWAITING_OPERATOR_AUTH`). If any pre-review gate fails, runtime files/secrets appear, or diffs drift past accepted fingerprints, abort push/PR creation and route back for cleanup and re-review; never push unverified changes.
- **Artifacts:** Clean local commit sequence, PR draft with evidence links, gate logs, and (if authorized) PR URL plus decision-log entry.
- **Exit:** `PR_OPENED` | `PR_DRAFT_OPENED` | `AWAITING_OPERATOR_AUTH` | `GATES_FAILED` | `ABORTED`
