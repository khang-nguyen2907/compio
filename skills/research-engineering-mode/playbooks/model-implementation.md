# Model implementation

**Trigger:** Implementing or modifying model architecture, layers, losses, masking, or checkpoint serialization from an accepted specification and mathematical contract (never for exploratory guesses; use [prototype](prototype.md) first).
**Roles:** `code-explorer` verifies existing tensor/interface conventions (read-only); `code-worker` implements modules and deterministic checks in scope; `code-reviewer`, `scope-reviewer`, `biology-reviewer`, and `evaluation-reviewer` verify math, representation, biological assumptions, and leak-free behavior before experiment dispatch.

1. Confirm accepted representation, interface, mathematical, and dtype/device contracts before coding.
2. Implement explicit module boundaries with documented tensor shapes, axis semantics, masks, dtypes, and output contracts.
3. Verify small hand-calculated operations, forward and backward gradient flow, checkpoint save/load round-trip, and one integrated smoke (`T3`).
4. Test declared invariances, masking boundaries, padding independence, and numerical stability (no silent NaN/broadcasting errors).
5. Do not use a full training run as an implementation check or alter losses/splits to pass tests.
6. Complete required independent reviews before routing the model to [experiment run](experiment-run.md).

**Failure / Escalate:** If math/shape/mask specifications are ambiguous, gradients vanish/explode or mismatch hand values, or checkpoint round-trip fails, stop and escalate to Master (do not silently invent architecture assumptions or weaken tolerances).
**Artifacts:** Scoped model/loss modules, deterministic unit and invariance tests, smoke log, and review verdicts.

Exit: `MODEL_VERIFIED` | `REVISED` | `SPECIFICATION_INCOMPLETE` | `BLOCKED` | `INCONCLUSIVE`
