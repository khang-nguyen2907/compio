# Research checkpoints

Use a checkpoint when results can change what to build or run next. Define a round with an approved question, modules, frozen protocol, verification gates, compute budget, and a report task.

For example, round R1 builds two independent modules, runs train after both are accepted, evaluates the resulting checkpoint, then prepares report R1-REPORT. All tasks in R2 wait for checkpoint R1. The report gate checks complete and valid evidence. A negative or inconclusive scientific result can satisfy that gate.

At the checkpoint, the Master summarizes execution validity, baseline and candidate outcomes, uncertainty, relevant errors, and the decision the evidence supports. Stop for discussion. Record the operator's decision in the plan or decision log before resuming. When scope changes, revise the affected plan and task entries. If the hypothesis or locked protocol changes, revise and approve that spec or protocol first. Keep previous reports and invalidate only dependent evidence.

## Bridge enforcement

Give every task gated by a checkpoint an `after_checkpoints` list, for example `["R1"]`. Link train, eval, and report tasks with ordinary `dependencies`. Declare the concrete input files and output files, including generated reports, so the bridge fingerprints them. Keep mutable plan trackers separate from frozen inputs.

After accepting R1-REPORT and discussing it with the operator, the Master presents the exact command for the operator to run in a separate interactive terminal from the project root:

```bash
compio checkpoint R1 --after R1-REPORT --decision 'Proceed with the approved R2 scope; retain the current split and metric.'
```

The bridge checks the report and its full upstream chain before recording approval and again before dispatch and acceptance of gated work. Unstamped checkpoint records from earlier versions require operator approval. Leave a paused or stopped checkpoint closed. Use a new ID and revised task entries when an approved decision changes. For native subagents, the Master applies the gate using the operator's recorded decision.

The command trusts the local operator terminal and rejects managed sessions and Master credentials. This identifies the intended local entry point. Arbitrary processes under the same OS account remain outside that boundary.
