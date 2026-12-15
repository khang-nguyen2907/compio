# Runtime forensics

1. Capture the live symptom, environment, workload, code, data, config, and checkpoint fingerprints.
2. Instrument before changing the system.
3. Trace resource use, data stalls, numerical failures, divergence, deadlocks, and retry behavior.
4. Identify the first measured limiter or invalid state. Do not infer it from code alone.
5. Reproduce the finding with a bounded harness.
6. Propose the smallest fix or next discriminating measurement.

