# M1 Session Alignment (Sessions 1–6)

Project: **Smart Marketplace Search and Real Time Analytics System**

| Session | Requirement | Implementation evidence |
|---|---|---|
| 1 | Linear catalogue search, correctness oracle, RAM/external-memory/parallel cost reasoning | Exact scan, expected IDs, operation counts and simulated block reads |
| 2 | Sequential versus indirect layout and hardware bottleneck reasoning | Same-data repeated traversal, checksums and timing; hardware counters/NUMA/GPU remain supplied-trace discussion |
| 3 | Dynamic event buffer and amortised analysis | Doubling buffer, capacity/copy trace, linear total-copy bound |
| 4 | Randomised fingerprints and collision safety | Candidate fingerprints plus exact verification; configurable tiny fingerprint width forces collisions |
| 5 | Profiling-led optimisation | Baseline/prepared-text timings and exact result equivalence |
| 6 | Scan, sorted index and batched access | Measured scan/index/batch comparison and equivalence check |

All performance results must be captured on the student's machine with CPU, RAM, OS and Python version. A measurement or simulation must not be described as a hardware counter result.
