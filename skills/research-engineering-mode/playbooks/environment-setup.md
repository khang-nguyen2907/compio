# Environment setup

1. Lock platform, runtime, package sources, accelerators, and external tools.
2. Declare environment files and supported installation path.
3. Build from a clean environment when practical.

## Verify the runtime

4. Verify imports, actual versions, accelerator visibility, a tiny data path, and one model smoke. Use [staged verification](../../principle-stage-verification/SKILL.md) to select the smallest check that answers the task. If a probe fails, start with the first incorrect state in [defect diagnosis](defect-diagnosis.md).
5. Record platform-specific deviations and reproducibility limits. If another worker must rerun the setup, use the [reproducibility review checks](../../research-reproducibility-review/SKILL.md) to identify the versions, commands, and platform assumptions to capture.

Environment setup requires no model metric unless the task explicitly changes numerical behavior.

