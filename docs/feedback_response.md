# Response to instructor feedback (14 Dec 2026, 51/100)

| Criterion | Feedback | What changed | Evidence |
|---|---|---|---|
| Python (18/30) | Only 4 of 12 functions had docstrings | Every module and public function now has a docstring with parameters, returns and raised errors | `src/*.py` |
| | NumPy used only for plot ticks / `np.nanmax`; no NumPy task | New `src/numeric.py`: (year, category, region) array built with fancy indexing; regional shares by broadcasting; masked year-over-year change; boolean anomaly mask; vectorised Gini; growth rate. Each is verified against an independent calculation | `src/numeric.py`, `tests/test_numeric.py`, notebook section 6 |
| | 7 row-by-row loops (`iterrows` / `apply` with `lambda`) | All `iterrows` and row-wise `apply` removed from data processing; parsing uses masks, forward-fill and `melt`; validation and reference comparison use `groupby`/`merge` | `src/cleaning.py`, `src/validation.py`, `src/inspections.py` |
| | No efficiency measurement | Benchmark of original vs revised code at 3 input sizes, outputs checked equal, median of 5 runs, decision explained | `benchmarks/`, `docs/performance_note.md`, `outputs/performance/` |
| Data (15/25) | Datasets analysed separately; no merge with key, unmatched-record and row-count checks | Outer merge on `(year, region_key)` with `validate="one_to_one"` and `indicator=True`; checks for duplicate keys, row-count identity, unmatched rows and years, all 17 regions per year, totals preserved; region crosswalk; derived measure used in Q2 | `src/integration.py`, `outputs/integrated/`, `tests/test_integration.py`, Fig 5 |
| | No data dictionary, source links or access dates | Data documentation and data dictionary added; raw-file hashes recorded | `docs/data_documentation.md`, `docs/data_dictionary.md`, `data/raw/MANIFEST.json` |
| Testing (6/20) | 2 tests only | 65 tests across 7 files, including invalid inputs (missing/empty/malformed/changed raw file, wrong title, mistyped value, unknown region, duplicate key, wrong schema, broken totals) | `tests/`, `outputs/test_results/` |
| | No logging | `src/log_utils.py`; every stage logs to console and `outputs/logs/workflow.log` | |
| | requirements.txt unpinned, no Python version | Pinned versions; Python 3.13 stated in README and `.python-version` | `requirements.txt` |
| | No saved test results | `outputs/test_results/pytest_summary.txt`, `junit.xml` | |
| | No documented defect | Two defects with cause, fix, regression tests and verification | `docs/debugging_log.md` |
| | No peer reproduction record | Record template and exact steps; **a member must carry it out** | `docs/peer_reproduction_record.md` |
| Analysis (9/15) | No notebook / HTML linking answers to code | Executed notebook and HTML export: each question has code, output, figure and written answer | `notebooks/analysis.ipynb`, `notebooks/analysis.html` |
| | 8 figures | 7 purposeful figures (one duplicate line chart removed), drawn by 6 reusable functions | `src/viz.py`, `outputs/figures/` |
| Documentation (3/10) | No report PDF, slides PDF, repo URL/commit, data docs, collaboration records, AI disclosure | All added (report and slides PDFs, README with repository and tag, collaboration folder, disclosure) | `report/`, `slides/`, `README.md`, `docs/` |
