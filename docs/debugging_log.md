# Debugging Log — Documented Defects and Verified Corrections

## Defect 1 (Main Example): Caraga 2013 Zeros Treated as Real Counts

| | |
|---|---|
| Found in | Version graded on 14 Dec 2026, `src/cleaning.py` → `src/analysis.py` |
| Regression tests | `tests/test_cleaning.py::test_all_zero_region_year_is_marked_not_reported`, `tests/test_cleaning.py::test_caraga_2013_is_the_only_unreported_block`, `tests/test_numeric.py::test_growth_rate_zero_base_is_nan_not_inf`, `tests/test_integration.py::test_unreported_region_year_stays_missing_not_zero` |

### Symptom

Computing compound annual growth from 2013 to 2023 for each region returned `inf` for Caraga, with `RuntimeWarning: divide by zero encountered in divide`.

### Cause

Table 9.14 prints `0` for Caraga in all four categories in 2013, then 82 doctors, 36 dentists, 128 nurses and 611 midwives in 2014. A whole region with no government health staff is not plausible, so these zeros most likely mean "not reported separately". The original parser converted them to real zeros. Because the national totals were computed the same way, the national-total check still passed, so validation did not catch it.

The same zeros also biased the original output `outputs/reports/practitioner_year_category_statistics.csv` (submitted version):

| 2013 | Regional mean (original) | Regional mean (corrected, 16 regions) | Median (original) | Median (corrected) |
|---|---|---|---|---|
| Doctors | 172.2 | 182.9 | 119.0 | 139.0 |
| Dentists | 107.2 | 113.9 | 74.0 | 78.0 |
| Nurses | 331.3 | 352.0 | 250.0 | 257.0 |
| Midwives | 992.6 | 1,054.7 | 960.0 | 961.5 |

### Reproduction (Before the Fix)

```python
import numpy as np
first, last = np.array([0.0, 2927.0]), np.array([1973.0, 4416.0])   # Caraga, national doctors
((last / first) ** (1 / 10) - 1) * 100
# RuntimeWarning: divide by zero encountered in divide
# array([inf, 4.198...])
```

### Correction

1. `cleaning.flag_unreported_blocks()` marks a region-year as not reported when **all** categories are 0. It adds `reported` (bool) and `count` (missing for those rows). `count_raw` keeps the printed 0, so the national-total check still compares with the source exactly. A single 0 inside a reported region-year is kept as a real 0.
2. `numeric.growth_rate()` and `numeric.year_over_year_change()` use `np.divide(..., where=valid)` so a 0 or missing starting value gives `NaN`, not `inf`.
3. `integration.practitioners_by_region_year()` sums categories with `min_count=4`, so Caraga 2013 stays missing in the merged table instead of becoming 0.
4. The not-reported region-year is listed in the validation report and drawn as "n/r" in Fig 3.

### Verification

- `python -m pytest tests/test_cleaning.py tests/test_numeric.py tests/test_integration.py` — all pass. `test_growth_rate_zero_base_is_nan_not_inf` runs inside `np.errstate(all="raise")`, so any divide-by-zero would fail the test.
- Notebook section 8 prints: `Caraga doctors growth 2013-2023 -> naive: inf | corrected: nan`.
- `pytest.ini` turns every `RuntimeWarning` into a test error, so the warning cannot return unnoticed.

---

## Defect 2: Joining on Printed Region Names Matched Only BARMM

| | |
|---|---|
| Found in | Revision, first draft of `src/integration.py` |
| Regression test | `tests/test_integration.py::test_join_on_raw_region_labels_is_caught` |

### Symptom

A merge of the two tables on `(year, region)` using the printed names returned 4 rows instead of 68. No error was raised.

### Cause

The tables name regions differently (`NCR a` vs `NCR - National Capital Region`). Only `BARMM` is spelled the same, so only BARMM's four overlap years matched.

### Correction

`data/reference/region_crosswalk.csv` maps both naming schemes to one `region_key`; both parsers map labels through it and raise `SchemaError` for any unknown label. `merge_workforce_hospitals()` raises `IntegrationError` unless every overlap year matches all 17 regions and totals are unchanged.

### Verification

The regression test rebuilds the naive join, confirms it matches only 4 BARMM rows, and confirms `merge_workforce_hospitals()` rejects it. The real merge matches 68 rows (notebook section 5).