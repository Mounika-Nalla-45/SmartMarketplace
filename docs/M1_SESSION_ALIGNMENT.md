# M1 session-to-code alignment

| Session | Implementation | Evidence to capture |
|---|---|---|
| S1 | `linear_scan`, `correctness_oracle`, `block_reads`, `benchmark_scan` | 20-record trace, expected IDs, operation counts, three catalogue sizes |
| S2 | `memory_layout_experiment` | repeated sequential/indirect timings, checksum, hardware limitations |
| S3 | `EventBuffer`, `event_buffer_experiment` | capacity/copy trace, total-copy bound, aggregate/accounting/potential derivations |
| S4 | `fingerprint`, `fingerprint_duplicate_experiment` | tiny fingerprint collision, candidate comparisons, exact verification, naive pair count |
| S5 | `profile_optimization` | baseline/prepared-text trials, identical outputs, machine/workload details, honest conclusion |
| S6 | `compare_access_models` | scan/index/batch measurements, build cost, prefix work, query batch size, complexity |

## Important academic note

The application uses a local seeded SQLite catalogue. The Algorithm Lab is the
controlled in-memory experiment environment. A simulated block-read count is not
a physical disk-counter measurement; a Python memory-layout timing is not a
hardware cache-counter measurement. State those distinctions in the report.
