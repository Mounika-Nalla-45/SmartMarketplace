# Smart Marketplace Search & Real-Time Analytics

A local academic prototype built with **Streamlit + SQLite + Python algorithms**.
The original architecture and the eight workspace pages are retained. The UI has
been refreshed into a modern marketplace/admin experience, and `algorithms.py`
now includes explicit experiment helpers for AEDS Sessions 1–6.

## Architecture (retained)

- `app.py` — Streamlit application and the eight pages.
- `algorithms.py` — search/ranking, duplicate candidates, approximate summaries,
  benchmarking and AEDS M1 algorithm experiments.
- `database.py` — SQLite schema, persistence, product history and events.
- `seed_data.py` — deterministic 1,000-product and event seed data.
- `tests/` — algorithm and M1 regression tests.
- `docs/` — milestone plan and guided algorithm traces.

## Same eight pages

1. Home
2. Shop
3. Search
4. Inventory
5. Duplicates
6. Analytics
7. Algorithm Lab
8. History

## Run locally (Windows PowerShell)

```powershell
cd SmartMarketplace
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The SQLite database is created automatically on first run. The catalogue and
event data are deterministic seeded demo data. Product images are representative
category images; they are not live retailer listings. Prices are generated sample
INR values, not live Indian marketplace prices.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

If `pytest` is installed:

```powershell
python -m pytest tests -v
```

## AEDS M1 experiments

The Algorithm Lab now contains six tabs:

- **S1:** exact scan, correctness oracle, operation counters and simulated block reads.
- **S2:** repeated sequential versus shuffled-reference traversal with matching checksums.
- **S3:** doubling event buffer, per-append capacity/copy trace and linear copy bound.
- **S4:** configurable-width fingerprints, collision candidates and exact verification.
- **S5:** baseline versus pre-normalised text filtering, repeated timings and result equality.
- **S6:** linear scan, sorted price index and shared-pass batched thresholds.

Measurements are generated on the machine running the application. Do not copy
example numbers into a report as if they were measured on your own computer.

## Interpretation and limitations

- S2 timings are Python-level traversal measurements. They are not hardware cache
  miss, branch-misprediction, NUMA or GPU-counter measurements.
- S4 fingerprint matches are candidates only. Exact text comparison is required
  before duplicate confirmation.
- S5 may show no improvement on some machines/workloads. Report the result honestly.
- S6 sorted-index query cost is `O(log n + m)`, where `m` is the qualifying
  price-prefix examined. Building the sorted index costs `O(n log n)`.
- The batched implementation uses one catalogue pass but checks each product
  against each threshold: `O(nq)` for `n` products and `q` thresholds.
- The seeded event stream is a local simulation, not live customer telemetry.

## M1 evidence checklist

Before submission, capture the Algorithm Lab outputs and add your own machine
details (CPU, RAM, OS, Python version) to the session reports. Explain theoretical
models separately from measurements and simulations.
