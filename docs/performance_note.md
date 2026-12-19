# Performance note

**Command:** `python -m benchmarks.benchmark` (results: `outputs/performance/benchmark_results.csv`)

## What was measured and why

The instructor's feedback noted seven row-by-row loops (`iterrows`, `apply` with `lambda`). We measured the
three operations where the revision replaced a loop with a vectorised version:

| Operation | Original (submitted) code | Revised code |
|---|---|---|
| Parse Table 9.14 | `df.iterrows()`, one dict per cell | regex masks, forward-fill, `melt` (`cleaning.parse_practitioners`) |
| Compare with reference file | `iterrows()` over parsed rows, filtering the whole reference table for each row | reshape reference with `melt`, then one `merge` on the key (`validation.compare_with_reference`) |
| Gini per year x category | Python loop over each (year, category) slice | one NumPy call over the 3-D array (`numeric.gini_coefficient`) |

The original functions are kept unchanged in `benchmarks/legacy.py` for this comparison only.

## Method

- **Input sizes:** the real data (748 practitioner rows), plus larger inputs made by repeating the real data
  with new year labels: 44 and 99 year-blocks for parsing (2,992 and 6,732 rows), 5x and 20x for the
  reference comparison (3,740 and 14,960 rows), and 1,000 and 10,000 years of random counts for Gini.
- **Timing:** `time.perf_counter()`, median of 5 runs per operation and size.
- **Correctness:** for every pair the original and revised outputs were compared first (`outputs_equal`
  column): same row count and total for parsing, same number of reference differences (0), and
  `np.allclose` for Gini.
- **Environment:** see `outputs/performance/benchmark_environment.txt` (Python 3.13, numpy 2.5.3,
  pandas 3.0.5, x86_64 Linux).

## Results

| Operation | Rows | Original (ms) | Revised (ms) | Speed-up | Same output |
|---|---|---|---|---|---|
| Parse Table 9.14 | 748 | 6.1 | 14.2 | 0.4x | yes |
| Parse Table 9.14 | 2,992 | 20.2 | 17.4 | 1.2x | yes |
| Parse Table 9.14 | 6,732 | 45.1 | 23.1 | 2.0x | yes |
| Compare with reference | 748 | 272.7 | 18.9 | 14x | yes |
| Compare with reference | 3,740 | 1,320.5 | 16.7 | 79x | yes |
| Compare with reference | 14,960 | 5,485.6 | 22.9 | 240x | yes |
| Gini | 748 | 0.42 | 0.03 | 14x | yes |
| Gini | 68,000 | 37.4 | 0.55 | 68x | yes |
| Gini | 680,000 | 379.9 | 6.4 | 59x | yes |

(Exact numbers change slightly between runs and machines; the CSV holds the latest run.)

## Is optimisation warranted?

- **Reference comparison - yes.** The original loop rescans the whole reference table for every row, and the
  reference table grows with the data too, so the work grows with *rows x reference rows*. In the measured
  range its time rose in step with size (5x the rows took 4.8x longer, 20x took 20x longer) while the merge
  stayed near 20 ms. It was also the slowest data step of the original workflow (about 0.27 s).
- **Parsing - not for speed.** At the real size the original `iterrows` parser is faster, because the
  vectorised version has a fixed set-up cost. It only becomes faster at about 4x the real data. We kept the
  rewrite because it reads the region header from the file instead of hard-coding column positions, raises
  clear errors on bad values, and is easier to test - not because it is faster.
- **Gini - not needed at this size.** Both versions take under 1 ms on the real data. The NumPy version is
  used because it computes all 44 slices in one call and handles missing regions consistently.

## Limitations

- One machine, one Python version, 5 repeats; no control for background load.
- Larger inputs are synthetic copies of the real data, so they have the same structure; real future data
  could differ.
- Whole-workflow runtime is dominated by drawing figures (about 1 s), so none of these changes noticeably
  shortens a full run.
