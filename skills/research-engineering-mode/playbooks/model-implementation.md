# Model implementation

1. Start from accepted representation, interface, and mathematical contracts.
2. Implement module boundaries with explicit shape, mask, dtype, and output semantics.
3. Verify small hand-calculated operations, forward and backward paths, checkpoint round-trip, and one integrated smoke.
4. Test declared invariance, masking, or independence properties.
5. Do not use a full training run as an implementation check.
6. Review code, scope, biology, and evaluation consequences before experiment execution.

