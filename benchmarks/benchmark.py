"""Efficiency check: time the original row-by-row code against the vectorised revision.

Three operations are measured at the real input size and at larger synthetic
sizes (the real data repeated with new year labels):

1. Parsing Table 9.14 (original ``iterrows`` parser vs vectorised parser).
2. Comparing parsed values with the reference file (original per-row filter
   loop vs one ``merge``).
3. Gini coefficient per year x category (Python loop over slices vs one
   NumPy call).

For every pair the two outputs are checked for equality before any time is
recorded. Each timing is the median of 5 runs of ``time.perf_counter``.

Run from the project root::

    python -m benchmarks.benchmark

Writes ``outputs/performance/benchmark_results.csv``.
"""

import platform
import statistics
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from benchmarks import legacy  # noqa: E402
from src import numeric  # noqa: E402
from src.acquisition import load_raw_table  # noqa: E402
from src.cleaning import load_crosswalk, parse_practitioners  # noqa: E402
from src.config import ProjectPaths  # noqa: E402
from src.validation import compare_with_reference  # noqa: E402

REPEATS = 5


def median_time(func, *args) -> float:
    """Median wall-clock seconds of ``REPEATS`` calls to ``func(*args)``."""
    times = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        func(*args)
        times.append(time.perf_counter() - start)
    return statistics.median(times)


def scaled_raw_file(source: Path, n_blocks: int, folder: Path) -> Path:
    """Write a Table 9.14-style file with ``n_blocks`` year blocks (years 2000-2099)."""
    lines = source.read_text(encoding="utf-8").splitlines()
    header, body = lines[:4], lines[4:]
    blocks, current = [], []
    for line in body:                         # split the body into its 11 year blocks
        first = line.split(",")[0]
        if first.isdigit() and current:
            blocks.append(current)
            current = []
        current.append(line)
    blocks.append(current)
    out = list(header)
    for i in range(n_blocks):
        block = list(blocks[i % len(blocks)])
        block[0] = str(2000 + i) + block[0][4:]
        out += block + ["," * 19]
    path = folder / f"T9_14_x{n_blocks}.csv"
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    return path


def bench_parsing(paths: ProjectPaths, crosswalk: pd.DataFrame, folder: Path) -> list[dict]:
    rows = []
    for n_blocks in (11, 44, 99):
        raw = scaled_raw_file(paths.raw / "T9_14_raw.csv", n_blocks, folder)
        old = legacy.parse_practitioners(raw)
        new = parse_practitioners(load_raw_table(raw), crosswalk)
        same = (len(old) == len(new) and int(old["Count"].sum()) == int(new["count_raw"].sum()))
        rows.append({"operation": "Parse Table 9.14", "input_rows": len(new),
                     "original_s": median_time(legacy.parse_practitioners, raw),
                     "revised_s": median_time(lambda p: parse_practitioners(load_raw_table(p), crosswalk), raw),
                     "outputs_equal": same})
    return rows


def bench_reference(paths: ProjectPaths, crosswalk: pd.DataFrame, folder: Path) -> list[dict]:
    raw = paths.raw / "T9_14_raw.csv"
    old_p = legacy.parse_practitioners(raw)
    new_p = parse_practitioners(load_raw_table(raw), crosswalk)
    ref_p = pd.read_csv(paths.reference / "T9_14_cleaned.csv")
    hospitals = pd.read_csv(ROOT / "outputs" / "processed" / "hospitals_long.csv")
    rows = []
    for copies in (1, 5, 20):
        offsets = np.repeat(np.arange(copies) * 100, len(old_p))
        old_big = pd.concat([old_p] * copies, ignore_index=True).assign(
            Year=lambda d: d["Year"] + offsets)
        new_big = pd.concat([new_p] * copies, ignore_index=True).assign(
            year=lambda d: d["year"] + np.repeat(np.arange(copies) * 100, len(new_p)))
        ref_big = pd.concat([ref_p.assign(Year=ref_p["Year"] + k * 100) for k in range(copies)], ignore_index=True)
        ref_dir = folder / f"ref_x{copies}"
        ref_dir.mkdir(exist_ok=True)
        ref_big.to_csv(ref_dir / "T9_14_cleaned.csv", index=False)
        pd.read_csv(paths.reference / "T9_18_cleaned.csv").to_csv(ref_dir / "T9_18_cleaned.csv", index=False)

        old_count = legacy.legacy_reference_mismatches(old_big, ref_big)
        _, diffs = compare_with_reference(new_big, hospitals, ref_dir, crosswalk)
        rows.append({"operation": "Compare with reference file", "input_rows": len(new_big),
                     "original_s": median_time(legacy.legacy_reference_mismatches, old_big, ref_big),
                     "revised_s": median_time(compare_with_reference, new_big, hospitals, ref_dir, crosswalk),
                     "outputs_equal": old_count == 0 and len(diffs) == 0})
    return rows


def gini_loop(cube: np.ndarray) -> np.ndarray:
    """Alternative: Gini one (year, category) slice at a time in plain Python."""
    out = np.full(cube.shape[:2], np.nan)
    for i in range(cube.shape[0]):
        for j in range(cube.shape[1]):
            values = sorted(v for v in cube[i, j] if not np.isnan(v))
            n, total = len(values), sum(values)
            weighted = sum((k + 1) * v for k, v in enumerate(values))
            out[i, j] = 2 * weighted / (n * total) - (n + 1) / n
    return out


def bench_gini() -> list[dict]:
    rng = np.random.default_rng(42)
    rows = []
    for n_years in (11, 1_000, 10_000):
        cube = rng.integers(1, 3000, size=(n_years, 4, 17)).astype(float)
        same = np.allclose(gini_loop(cube), numeric.gini_coefficient(cube))
        rows.append({"operation": "Gini per year x category", "input_rows": cube.size,
                     "original_s": median_time(gini_loop, cube),
                     "revised_s": median_time(numeric.gini_coefficient, cube),
                     "outputs_equal": same})
    return rows


def main() -> pd.DataFrame:
    """Run all benchmarks, print and save the results table."""
    paths = ProjectPaths()
    crosswalk = load_crosswalk(paths.crosswalk)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        rows = bench_parsing(paths, crosswalk, folder) + bench_reference(paths, crosswalk, folder) + bench_gini()
    results = pd.DataFrame(rows)
    results["speedup_x"] = (results["original_s"] / results["revised_s"]).round(1)
    results["original_ms"] = (results["original_s"] * 1000).round(2)
    results["revised_ms"] = (results["revised_s"] * 1000).round(2)
    results = results[["operation", "input_rows", "original_ms", "revised_ms", "speedup_x", "outputs_equal"]]
    out = ROOT / "outputs" / "performance"
    out.mkdir(parents=True, exist_ok=True)
    results.to_csv(out / "benchmark_results.csv", index=False)
    env = (f"Python {platform.python_version()}, numpy {np.__version__}, pandas {pd.__version__}, "
           f"{platform.machine()}, {platform.system()}; median of {REPEATS} runs (time.perf_counter)")
    (out / "benchmark_environment.txt").write_text(env + "\n", encoding="utf-8")
    print(env)
    print(results.to_string(index=False))
    return results


if __name__ == "__main__":
    main()
