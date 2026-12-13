# Smart Marketplace Search and Real Time Analytics System

A local academic prototype for the AEDS course, built with **Streamlit, SQLite and Python**. The project implements the first two milestones (Sessions 1–18) using a compact structure based on the supplied ZIP.

## Run on Windows PowerShell

```powershell
cd Smart_Marketplace_Search_and_Real_Time_Analytics_System
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The SQLite database is created and seeded on first run when empty. The packaged database preserves the uploaded project data (currently 1,001 products and 1,802 synthetic visitor events); a fresh database starts with 1,000 generated products and 1,800 generated events. These are demonstration data, not live retailer inventory or real customer telemetry.

## Run tests and quality checks

```powershell
python -m pytest tests -v
python -m ruff check app.py algorithms.py database.py modules tests
python -m mypy modules
```

## Application pages

1. Home
2. Shop
3. Search
4. Inventory
5. Duplicates
6. Analytics
7. Algorithm Lab
8. History

The existing eight-page Streamlit structure is retained. Algorithm Lab contains tabs for Sessions 1–18.

## M1 — Sessions 1–6

- S1: exact linear scan, correctness oracle, operation counts and simulated block reads.
- S2: sequential versus indirect memory layout experiment on identical values.
- S3: doubling event buffer, capacity/copy trace and amortised copy bound.
- S4: fingerprint candidate generation with exact collision verification.
- S5: baseline versus prepared-text profiling and result equivalence.
- S6: linear scan, sorted price index and shared-pass batched access.

## M2 — Sessions 7–12

- S7: Fenwick point updates/range sums; lazy segment-tree range additions/range sums; measured query benchmark. The dashboard also provides a real, transactional stock range adjustment that writes previous states to product history and increments product versions.
- S8: path-copying persistent range-sum snapshots with V0/V1/V2 and immutable historical roots.
- S9: per-description suffix arrays and LCP arrays, substring queries, document-boundary safety and a DC3 guided trace.
- S10: suffix automata with transitions, suffix links and clone states; one automaton per description preserves product mapping.
- S11: heavy-light decomposition for static category paths; safe category moves and cycle rejection; Link-Cut Tree operations shown as a guided trace.
- S12: Mo's algorithm for offline range-distinct event queries, movement counts, naive oracle and sorted square-root block queries.

## Important stock update behaviour

The Session 7 **Save range stock adjustment to database** action changes actual product stock in SQLite. It checks that stock will not become negative, stores each previous product state in `product_history`, increments each affected product's version and applies the selected range in one database transaction. The separate algorithm-only demonstrations do not change inventory.

## Honest implementation notes

- The supplied syllabus allows implementation, guided code or worked traces. DC3 construction and Link-Cut Tree splay operations are identified as guided traces, not falsely labelled as fully implemented algorithms.
- The suffix-array builder uses prefix doubling; its construction complexity is O(n log² n) with comparison sorting. Pattern lookup uses binary search over suffix order; LCP uses Kasai's algorithm.
- HLD is implemented for path decomposition and uses a Fenwick index for segment aggregates, giving O(log² n) path queries.
- Performance measurements are generated on the machine running the application. Record hardware and Python version in reports; timings are not universal.
- Product and event data are synthetic and local. No payment processing, paid APIs, production deployment or real customer data are included, consistent with the project brief.

## Source layout

```text
app.py
algorithms.py
database.py
seed_data.py
marketplace.db                 # local demo database; can be regenerated
modules/m2/session_07/          # Fenwick and lazy segment tree
modules/m2/session_08/          # persistent snapshots
modules/m2/session_09/          # suffix array and LCP
modules/m2/session_10/          # suffix automaton
modules/m2/session_11/          # HLD and dynamic forest reference
modules/m2/session_12/          # Mo and square-root decomposition
tests/                          # M1, M2 and M3 regression tests
docs/                           # session alignment and algorithm notes
```


## Milestone 3 — Probabilistic Data Structures (Sessions 13–18)

M3 adds six isolated algorithm modules under `modules/m3/` and six Algorithm Lab tabs:

- **S13:** Bloom filter membership prefilter with measured false positives, no-false-negative check for valid inserts, scalable Bloom filter and counting Bloom deletion. Cuckoo filter is a labelled guided trace, not a production implementation. Bloom positives must be verified against SQLite.
- **S14:** HyperLogLog cardinality estimate, small-range correction, merge compatibility, and empirical error comparison against exact visitor sets at several precisions.
- **S15:** Count-Min Sketch for nonnegative query-frequency updates; epsilon/delta sizing, exact frequency-map comparison and one-sided overestimation.
- **S16:** A compact centroid digest for p50/p95/p99 comparisons with exact interpolated quantiles. It reports empirical value error and centroid count; it does not claim a universal formal error bound or use real server timings.
- **S17:** token shingles, MinHash signatures, LSH candidate generation, exact Jaccard verification and separate SimHash/Hamming candidates. Candidate generation is not an automatic duplicate decision.
- **S18:** Misra–Gries and Space-Saving bounded-memory heavy-hitter summaries, compared with exact top-k counts and displayed error bounds.

The events table receives a backward-compatible nullable `query_text` column. Existing M1/M2 databases are migrated at startup; new search actions save the entered query so S15 can analyze actual recorded search terms. Existing event rows remain valid with a null query text.

Run all checks with `python -m pytest tests -v`. See `docs/M3_SESSION_ALIGNMENT.md` and `docs/M3_ALGORITHM_TRACES.md` for fixtures, acceptance evidence, assumptions and limitations.
