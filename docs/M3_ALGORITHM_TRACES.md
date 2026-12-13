# M3 Algorithm Traces and Acceptance Fixtures

All examples are local, deterministic and use synthetic or anonymised project event data. Exact data structures are used as reference oracles.

## S13 — Bloom membership

Fixture: insert product IDs `P-001` through `P-500`; test those IDs and 1,000 absent IDs `NEW-0000` through `NEW-0999`.  
Expected: all inserted IDs return “possibly present”; absent IDs may produce false positives.  
Observed: `evaluate_bloom` reports false-negative count, false-positive count, observed FPR, estimated FPR, bit count, hash count and bit-array bytes. Valid standard Bloom operations have no false negatives.  
Reasoning: the filter is a prefilter only. A positive triggers exact SQLite lookup. Ordinary Bloom deletion is unsafe because a bit may belong to multiple items. Counting filters use counters; scalable filters add a new layer when capacity is reached. Cuckoo mechanics are provided as a guided trace.

## S14 — HyperLogLog

Fixture: replay anonymous visitor IDs from events, including repeats.  
Expected: exact distinct count is `len(set(visitor_ids))`; HLL estimate should approach it statistically, with larger register counts generally reducing relative standard error.  
Observed: the Algorithm Lab table reports precision, register count, exact count, mean estimate, relative error and theoretical RSE.  
Reasoning: each hashed ID selects a register and contributes a leading-zero rank; register-wise maxima summarize cardinality. Merge requires equal precision.

## S15 — Count-Min Sketch

Fixture: the persisted search-query stream (`events.query_text`), including repeated terms.  
Expected: each sketch estimate is greater than or equal to the exact count for nonnegative updates.  
Observed: compare the ten most frequent exact queries with CMS estimates and overestimation.  
Reasoning: collisions only add to counters; the minimum across rows reduces collision impact. The standard probabilistic additive-error statement assumes nonnegative updates and declared epsilon/delta. CMS answers point queries; it does not itself enumerate top queries.

## S16 — Centroid digest

Fixture: deterministic synthetic latency values derived from event order; exact quantile convention is linear interpolation at position `(n-1)q`.  
Expected: digest p50/p95/p99 approximate exact quantiles; increasing compression allows more centroids and often improves empirical resolution at higher memory cost.  
Observed: table reports compression, quantile, exact value, digest estimate, absolute value error, centroid count and input count.  
Reasoning: centroid means and weights compress the distribution. Accuracy is empirical and workload-dependent. This project does not record request-duration values, so the dashboard fixture is explicitly synthetic, not actual application latency.

## S17 — Near-duplicate candidates

Fixture: product title/description documents plus a labelled edited variant. Token shingles are compared by exact Jaccard; MinHash signatures feed banded LSH; SimHash generates a separate Hamming-distance candidate list.  
Expected: similar descriptions can become LSH candidates; exact Jaccard verification removes candidates below the review threshold. Precision and recall are calculated against labelled pairs.  
Observed: S17 reports LSH candidate and verified-pair metrics, plus SimHash candidate count.  
Reasoning: LSH is probabilistic candidate generation, not proof of duplication. SimHash Hamming distance is not interchangeable with Jaccard similarity. A manager makes the final decision; no automatic merge occurs.

## S18 — Heavy hitters

Fixture: product IDs from view/purchase event records; a deterministic skewed fallback fixture is used only if the database has no product events.  
Expected: compare Misra–Gries and Space-Saving bounded summaries with exact `Counter(...).most_common(k)`.  
Observed: exact top-k, Misra–Gries candidates with exact verified counts, Space-Saving estimates and lower/upper intervals, and the Misra–Gries decrement bound are displayed.  
Reasoning: Misra–Gries retains at most k−1 candidates and guarantees retention for frequency greater than N/k. Space-Saving maintains k counters and error intervals. Neither should be represented as an exact full ranking without verification.

## Per-session individual explanation checklist

- Explain the structure's input and output.
- State the exact reference result and observed approximation.
- State memory parameters and measured error for the chosen fixture.
- Distinguish deterministic, probabilistic and empirical claims.
- Explain false positives, under/over-estimation, candidate recall, or rank uncertainty as applicable.
- Explain why exact verification remains necessary for catalogue membership and duplicate decisions.
