# Data audit

1. Lock the dataset source, release, checksum, and access conditions.
2. Trace source records into normalized records, model examples, and splits. Use [boundary discipline](../../principle-boundary-discipline/SKILL.md) where a record changes representation or validity.
3. Define biological, observational, and statistical units.
4. Measure duplicates, near-duplicates, missingness, label distribution, source imbalance, and group overlap.
5. Challenge identifier resolution, filtering, negative construction, and split leakage. For leakage that affects reported performance, use the matching [evaluation review checks](../../research-evaluation-review/SKILL.md).
6. Update `DATA.md` with evidence, consequences, and unresolved risks.

Exit with `VALID_FOR_PROTOCOL`, `REQUIRES_CORRECTION`, or `BLOCKED_BY_PROVENANCE`.

