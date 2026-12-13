# M3 Integration Guide (Sessions 13–18)

This archive is the complete M1–M2–M3 project based on the uploaded `SmartMarketplace.zip`.

## Safe integration into an existing Git working copy

1. Back up your existing `SmartMarketplace` folder.
2. Do **not** copy or replace the `.git` directory from any archive. This archive intentionally excludes `.git`.
3. Copy the project files from this archive into your existing repository, allowing the updated `app.py`, `database.py`, `README.md`, `docs/`, `modules/`, and `tests/` files to merge/overwrite their matching counterparts. Preserve your existing `.git`, `.venv`, and any local secrets.
4. The `marketplace.db` in this archive is the uploaded project database after the backward-compatible M3 schema migration. If your local database contains newer personal test data, keep your local database; `database.init_db()` adds the nullable `query_text` column automatically when the app starts.
5. Run:

```powershell
python -m pip install -r requirements.txt
python -m compileall -q .
python -m pytest tests -v
python -m streamlit run app.py
```

6. Inspect Algorithm Lab tabs S13–S18 and confirm existing S1–S12 tabs still appear.
7. Review `git status`, then commit the M3 changes in your existing repository. Do not commit `.venv`, cache folders, or secrets.

## M3 files

- `modules/m3/session_13/bloom_filters.py`
- `modules/m3/session_14/hyperloglog.py`
- `modules/m3/session_15/count_min_sketch.py`
- `modules/m3/session_16/tdigest.py`
- `modules/m3/session_17/near_duplicates.py`
- `modules/m3/session_18/heavy_hitters.py`
- `tests/m3/test_sessions_13_18.py`
- `docs/M3_SESSION_ALIGNMENT.md`
- `docs/M3_ALGORITHM_TRACES.md`

## Honest implementation boundaries

The Cuckoo filter is a guided trace, not a full implementation. The centroid digest is a compact educational t-digest-style implementation and its accuracy is empirical, not a universal strict guarantee. The S16 dashboard values are synthetic because the original project does not store request-duration measurements. MinHash/LSH and SimHash produce candidates; exact Jaccard verification and human catalogue review remain necessary.
