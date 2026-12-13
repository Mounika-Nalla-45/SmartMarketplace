# M3 Session Alignment — Sessions 13–18

Project: Smart Marketplace Search and Real Time Analytics System  
Course: Algorithm Engineering for Data Systems (26CS5206E)  
Milestone: M3 — Probabilistic Data Structures

Each artifact should retain the input fixture, executable code or explicitly labelled guided trace, expected/observed result, and an individual explanation. Approximate methods are compared with exact references; measured errors are workload-specific, not universal guarantees.

| Session | Required topic / project role | Project implementation | Acceptance evidence and limitations |
|---|---|---|---|
| 13 | Bloom filters for catalogue membership; scalable/counting variants; cuckoo alternative | `modules/m3/session_13/bloom_filters.py`; Algorithm Lab S13 | Inserted IDs have no false negatives under standard operations; absent IDs measure observed FPR and memory. Counting deletion is supported with tracked operations. Scalable filter grows capacity. Cuckoo insertion/relocation/deletion is a guided trace only. Bloom positives must be checked against exact SQLite IDs. |
| 14 | HyperLogLog unique visitors | `modules/m3/session_14/hyperloglog.py`; S14 | Compare estimates with exact `set` cardinality over event visitor IDs at multiple precisions; report relative error, register count and theoretical RSE. Merge requires matching precision. Small-range linear counting correction included. |
| 15 | Count-Min Sketch query frequency | `modules/m3/session_15/count_min_sketch.py`; `events.query_text`; S15 | Search actions persist query text. Compare estimates with an exact frequency map; nonnegative updates only; estimates do not undercount. Width=`ceil(e/epsilon)`, depth=`ceil(ln(1/delta))`. Sketch does not enumerate heavy hitters. |
| 16 | t-digest latency percentiles | `modules/m3/session_16/tdigest.py`; S16 | Compare p50/p95/p99 with exact linear-interpolated quantiles for multiple compression settings; report absolute value error and centroid count. The included centroid digest is a teaching implementation; no universal strict error guarantee is claimed. Dashboard latency fixture is synthetic and not measured server latency. |
| 17 | MinHash, LSH, SimHash duplicate candidates | `modules/m3/session_17/near_duplicates.py`; S17 | LSH candidate precision/recall and exact Jaccard verification on labelled edited descriptions. SimHash uses Hamming distance as a separate signal; do not equate it with Jaccard. Candidates require catalogue-manager review. |
| 18 | Misra–Gries and Space-Saving heavy hitters | `modules/m3/session_18/heavy_hitters.py`; S18 | Compare bounded candidate summaries and Space-Saving intervals with exact top-k on the same product-event stream. Misra–Gries retains items above N/k with k counters parameter interpreted as at most k−1 candidates. |

## Integration notes

- Existing M1 and M2 files and pages remain in place. M3 is added under `modules/m3/` and `tests/m3/`.
- SQLite migration adds nullable `events.query_text` if it is absent. Existing rows are not rewritten; new searches store their normalized user-entered query text.
- The S14 visitor stream uses `anonymous_user_id` from the existing events table.
- The S18 product-frequency stream uses non-null `product_id` event values.
- S16 latency values in the dashboard are deterministic synthetic values derived from event order because the existing project does not record request duration. Do not describe them as actual service latency.
- S13 Cuckoo filter is a guided trace. S16 centroid digest is an educational compact quantile summary, not a claim of equivalence to a reference production t-digest library.

## Reproduction

```powershell
python -m pytest tests -v
python -m compileall -q .
python -m streamlit run app.py
```

The test suite uses deterministic fixtures and exact oracles. Runtime measurements and observed FPR/relative errors depend on the actual local workload and should be captured from the running dashboard before final assessment.
