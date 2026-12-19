"""NumPy computations on a year x category x region array of practitioner counts.

Why NumPy here: the practitioner data is a regular 3-D grid
(11 years x 4 categories x 17 regions = 748 cells). Holding it as one array
lets every measure below be computed for all years, categories and regions at
once with broadcasting, masking and axis-wise aggregation, instead of nested
loops over groups.

Functions
---------
build_cube            long table -> 3-D array (fancy-index assignment)
regional_shares       share of national count per region (broadcasting)
year_over_year_change percent change between consecutive years (masked divide)
flag_large_changes    boolean mask of changes above a threshold
gini_coefficient      concentration of counts across regions (sort + weights)
growth_rate           compound annual growth between two years (masked power)

Each function is checked against a simple pure-Python version in
``tests/test_numeric.py``.
"""

import numpy as np
import pandas as pd


def build_cube(frame: pd.DataFrame, value_column: str, years: list, categories: list,
               regions: list) -> np.ndarray:
    """Place long-format values into a ``(year, category, region)`` float array.

    The position of every row is found with vectorised lookups, then all
    values are written in one fancy-indexing assignment. Cells with no row,
    or with a missing value, stay ``NaN``.

    Parameters
    ----------
    frame : pd.DataFrame
        Must have columns ``year``, ``category``, ``region_key`` and ``value_column``.
    value_column : str
        Column to place in the array (e.g. ``"count"``).
    years, categories, regions : list
        Axis labels, in the order the array should use.

    Returns
    -------
    np.ndarray
        Shape ``(len(years), len(categories), len(regions))``.

    Raises
    ------
    ValueError
        If the frame contains a label not in the axis lists, or duplicate cells.
    """
    y = pd.Index(years).get_indexer(frame["year"])
    c = pd.Index(categories).get_indexer(frame["category"])
    r = pd.Index(regions).get_indexer(frame["region_key"])
    if (y < 0).any() or (c < 0).any() or (r < 0).any():
        raise ValueError("Frame contains a year, category or region that is not on the cube axes.")
    flat = np.ravel_multi_index((y, c, r), (len(years), len(categories), len(regions)))
    if len(np.unique(flat)) != len(flat):
        raise ValueError("Frame has more than one row for the same year/category/region cell.")

    cube = np.full((len(years), len(categories), len(regions)), np.nan)
    cube[y, c, r] = pd.to_numeric(frame[value_column], errors="coerce").to_numpy(dtype=float, na_value=np.nan)
    return cube


def regional_shares(cube: np.ndarray) -> np.ndarray:
    """Return each region's share of the national count (0-1).

    ``np.nansum(..., keepdims=True)`` gives a ``(year, category, 1)`` array
    of national totals, which broadcasts against the ``(year, category,
    region)`` cube. Missing regions stay ``NaN``; shares of the reported
    regions in each slice sum to 1.
    """
    totals = np.nansum(cube, axis=-1, keepdims=True)
    return np.divide(cube, totals, out=np.full_like(cube, np.nan), where=totals > 0)


def year_over_year_change(cube: np.ndarray) -> np.ndarray:
    """Percent change from each year to the next along axis 0.

    The result has one fewer year than the input. Where the earlier value is
    0 or missing, the change is undefined and returned as ``NaN`` (masked
    with ``where=``) instead of ``inf``.
    """
    previous, current = cube[:-1], cube[1:]
    valid = np.isfinite(previous) & np.isfinite(current) & (previous > 0)
    change = np.full_like(current, np.nan)
    np.divide(current - previous, previous, out=change, where=valid)
    return change * 100.0


def flag_large_changes(change_pct: np.ndarray, threshold: float = 50.0) -> np.ndarray:
    """Boolean mask where the absolute percent change exceeds ``threshold``. NaN is never flagged."""
    with np.errstate(invalid="ignore"):
        return np.abs(np.nan_to_num(change_pct, nan=0.0)) > threshold


def gini_coefficient(cube: np.ndarray, axis: int = -1) -> np.ndarray:
    """Gini coefficient of the values along ``axis`` (default: across regions).

    0 means every region has the same count; values near 1 mean the count is
    concentrated in a few regions. Uses the sorted-values formula

        G = 2 * sum(i * x_(i)) / (n * sum(x)) - (n + 1) / n,   i = 1..n

    computed for every year and category at once. ``NaN`` values (unreported
    regions) are excluded, so ``n`` can differ between slices.

    Returns
    -------
    np.ndarray
        The input shape with ``axis`` removed. ``NaN`` where the slice has no
        positive total.
    """
    data = np.moveaxis(np.asarray(cube, dtype=float), axis, -1)
    ordered = np.sort(data, axis=-1)                        # NaN sorts to the end
    n = np.sum(np.isfinite(ordered), axis=-1)               # valid values per slice
    ranks = np.arange(1, ordered.shape[-1] + 1)             # broadcast along last axis
    valid = ranks <= n[..., None]
    values = np.where(valid, ordered, 0.0)
    total = values.sum(axis=-1)
    weighted = (ranks * values).sum(axis=-1)
    with np.errstate(invalid="ignore", divide="ignore"):
        gini = 2.0 * weighted / (n * total) - (n + 1.0) / n
    return np.where(total > 0, gini, np.nan)


def growth_rate(cube: np.ndarray, start: int = 0, end: int = -1) -> np.ndarray:
    """Compound annual growth rate (percent) between two positions on axis 0.

    ``((end / start) ** (1 / years) - 1) * 100``. Slices whose start value is
    0 or missing return ``NaN``.
    """
    first, last = cube[start], cube[end]
    years = (end % cube.shape[0]) - (start % cube.shape[0])
    valid = np.isfinite(first) & np.isfinite(last) & (first > 0)
    ratio = np.divide(last, first, out=np.full_like(first, np.nan), where=valid)
    return (np.power(ratio, 1.0 / years) - 1.0) * 100.0


def cube_to_frame(array: np.ndarray, years: list, categories: list, regions: list,
                  value_name: str) -> pd.DataFrame:
    """Turn a ``(year, category, region)`` array back into a long DataFrame."""
    index = pd.MultiIndex.from_product([years, categories, regions], names=["year", "category", "region_key"])
    return pd.DataFrame({value_name: array.reshape(-1)}, index=index).reset_index()
