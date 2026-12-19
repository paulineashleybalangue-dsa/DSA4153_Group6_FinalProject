# Evidence map

Where each requirement of the project brief is met.

| Requirement | Evidence |
|---|---|
| Philippine problem, audience, 2-3 questions | `README.md` section 1; report section 1; notebook header |
| Two related datasets: coverage, variables, limits, keys | `docs/data_documentation.md` sections 1, 3, 5; report section 2 |
| Modular Python with documented functions | `src/` (10 modules); notebook imports them; `main.py` |
| NumPy task, explained and verified | `src/numeric.py`; notebook section 6; `tests/test_numeric.py`; report section 3 |
| Repeatable acquisition, required-field and type checks, raw preserved | `src/acquisition.py` (`check_required_fields`, hash check), `src/cleaning.py` (`to_count` type check), `data/raw/MANIFEST.json`; `docs/data_documentation.md` section 2 |
| Cleaning with before-and-after evidence | `src/cleaning.py`; `outputs/processed/cleaning_quality_report.csv`; notebook section 3 |
| Merge with key, unmatched, row-count, cardinality, totals checks | `src/integration.py`; `outputs/integrated/integration_checks.csv`, `unmatched_records.csv`; notebook section 5 |
| Analysis answering each question | `src/analysis.py`; `outputs/reports/q1_*`, `q2_*`, `q3_*`; notebook section 7 |
| 3+ reusable figures with labels and units | `src/viz.py`; `outputs/figures/fig01`-`fig07` |
| Automated tests incl. edge/invalid inputs | `tests/` (65 tests); `outputs/test_results/` |
| Schema checks, exceptions, logging | `src/validation.py` (`check_schema`), `src/exceptions.py`, `src/log_utils.py`, `outputs/logs/workflow.log` |
| Documented defect and verified correction | `docs/debugging_log.md`; notebook section 8 |
| Efficiency: size, timing method, results, limits, decision | `docs/performance_note.md`; `benchmarks/`; `outputs/performance/` |
| Git, versions, exact steps | `README.md` sections 4-5; `requirements.txt`; `.python-version`; `.gitattributes` |
| Peer reproduction from fresh setup | `docs/peer_reproduction_record.md` |
| Executed notebook + HTML | `notebooks/analysis.ipynb`, `notebooks/analysis.html` |
| Technical report PDF | `report/Technical_Report.pdf` |
| Slides PDF | `slides/GROUP06_2DSA2_PRESENTATION.pdf` |
| Collaboration records | `docs/collaboration/` |
| Assistance disclosure | `docs/assistance_disclosure.md` |
