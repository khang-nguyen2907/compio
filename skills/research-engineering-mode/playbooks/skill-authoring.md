# Skill authoring

Use this playbook to add or change one framework skill.

1. Define one recognizable user goal, trigger, non-trigger, output, and stop condition.
2. Reuse an existing principle or playbook before adding instructions.
3. Keep routing in the parent and detail in the leaf. Do not duplicate workflow logic in platform adapters.
4. Add direct, indirect, incomplete, negative-trigger, and edge-case evals.
5. Run static validation, then behavioral evals. Record which behavior changed.

Gate: the skill activates for its goal, stays inactive outside it, has no broken dependency, and adds less context than the behavior requires.
