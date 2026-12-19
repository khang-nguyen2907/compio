# Baseline investigation

Read-only investigation of a baseline paper, supplementary material, original code, data, evaluation, and claims.

1. Read `RESEARCH.md`. State the question, scope, known immutable sources, writable artifacts, and workstream plan.
2. Dispatch only the needed workstreams: paper and claims; code and representation flow; data and provenance; evaluation; domain evidence. Start all ready independent assignments before waiting for any report, within available worker capacity.
3. Have the assigned workers map the relevant paper, supplement, code, configs, checkpoints, datasets, databases, and cited methods. Record mutable-source versions.
4. Have workers trace the path needed for the question: biological entity, source record, model example, representation, prediction, metric, and claim.
5. Reconcile paper, code, data, and external evidence. Preserve unresolved contradictions.
6. Challenge decision-relevant claims. Check claim alignment, split validity, statistical independence, and alternative explanations.
7. Assign a worker to update only the affected canonical artifacts. Replace canonical statements instead of appending paraphrases.
8. Return one state:
   - `READY_FOR_REPRODUCTION`: inputs, outputs, data, evaluation, representation flow, claims, contradictions, and reproduction gates are understood;
   - `MORE_INVESTIGATION_REQUIRED`: name the bounded question, source, owner, and stop condition;
   - `BLOCKED_BY_MISSING_EVIDENCE`: name the missing evidence and the decision it prevents.

Use an independent reviewer for a contested or project-shaping claim. Give the reviewer the claim, evidence pointers, and protocol, not the desired verdict.

Route mechanism questions through `research-how`, rationale questions through `research-why`, and teaching requests through `research-teach`. Do not run all three when one answers the question.

Route a later, user-supplied reference paper through `reference-paper-study`; do not rerun baseline investigation for it.

Reply with the direct answer, readiness state, strongest evidence, main consequence, unresolved contradiction, and next decision. Keep the full trace in artifacts.


