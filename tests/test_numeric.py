"""NumPy functions: each vectorised result is compared with a plain-Python version."""

import numpy as np
import pandas as pd
import pytest

from src import numeric


def gini_reference(values):
    """Textbook Gini: mean absolute difference over all pairs / (2 * mean)."""
    values = [v for v in values if not np.isnan(v)]
    n, mean = len(values), sum(values) / len(values)
    total = sum(abs(a - b) for a in values for b in values)
    return total / (2 * n * n * mean)


def test_build_cube_matches_pivot(cleaned, crosswalk):
    p = cleaned["practitioners"]
    years = sorted(p["year"].unique())
    cats = ["Doctors", "Dentists", "Nurses", "Midwives"]
    regions = crosswalk["region_key"].tolist()
    cube = numeric.build_cube(p, "count_raw", years, cats, regions)
    assert cube.shape == (11, 4, 17)
    pivot = p.pivot_table(index=["year", "category"], columns="region_key", values="count_raw")
    expected = pivot.loc[(2017, "Nurses"), regions].to_numpy(dtype=float)
    np.testing.assert_array_equal(cube[years.index(2017), cats.index("Nurses")], expected)


def test_build_cube_rejects_unknown_label():
    frame = pd.DataFrame({"year": [2020], "category": ["Vets"], "region_key": ["NCR"], "v": [1]})
    with pytest.raises(ValueError, match="not on the cube axes"):
        numeric.build_cube(frame, "v", [2020], ["Doctors"], ["NCR"])


def test_build_cube_rejects_duplicate_cell():
    frame = pd.DataFrame({"year": [2020, 2020], "category": ["Doctors"] * 2, "region_key": ["NCR"] * 2, "v": [1, 2]})
    with pytest.raises(ValueError, match="more than one row"):
        numeric.build_cube(frame, "v", [2020], ["Doctors"], ["NCR"])


def test_shares_sum_to_one_and_skip_missing():
    cube = np.array([[[1.0, 3.0, np.nan], [0.0, 0.0, 0.0]]])
    shares = numeric.regional_shares(cube)
    np.testing.assert_allclose(shares[0, 0], [0.25, 0.75, np.nan])
    assert np.isnan(shares[0, 1]).all()          # zero total -> undefined, not divide error


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_gini_matches_reference_on_random_data(seed):
    rng = np.random.default_rng(seed)
    data = rng.integers(1, 500, size=(3, 4, 17)).astype(float)
    data[0, 0, 5] = np.nan
    fast = numeric.gini_coefficient(data)
    slow = np.array([[gini_reference(data[i, j]) for j in range(4)] for i in range(3)])
    np.testing.assert_allclose(fast, slow, rtol=1e-12)


def test_gini_edge_cases():
    assert numeric.gini_coefficient(np.array([5.0, 5.0, 5.0, 5.0])) == pytest.approx(0.0)
    assert numeric.gini_coefficient(np.array([0.0, 0.0, 0.0, 8.0])) == pytest.approx(0.75)  # (n-1)/n
    assert np.isnan(numeric.gini_coefficient(np.array([0.0, 0.0])))


def test_year_over_year_matches_pandas_and_masks_zero_base():
    series = np.array([100.0, 150.0, 0.0, 30.0, np.nan, 40.0])
    change = numeric.year_over_year_change(series[:, None, None])[:, 0, 0]
    expected = pd.Series(series).pct_change(fill_method=None).to_numpy()[1:] * 100
    np.testing.assert_allclose(change[:2], expected[:2])
    assert np.isnan(change[2:]).all()            # 0 or NaN base -> NaN, never inf


def test_flag_large_changes_ignores_nan():
    flags = numeric.flag_large_changes(np.array([60.0, -55.0, 10.0, np.nan]), 50)
    assert flags.tolist() == [True, True, False, False]


def test_growth_rate_zero_base_is_nan_not_inf():
    """Regression test for the documented defect (Caraga 2013 printed as 0)."""
    cube = np.array([[0.0, 100.0], [50.0, 121.0], [80.0, 144.0]])[:, None, :]
    with np.errstate(all="raise"):               # any divide-by-zero would raise here
        rate = numeric.growth_rate(cube)[0]
    assert np.isnan(rate[0])
    assert rate[1] == pytest.approx(20.0)        # 100 -> 144 over 2 years = 20% a year


def test_cube_to_frame_round_trip():
    cube = np.arange(12, dtype=float).reshape(2, 2, 3)
    frame = numeric.cube_to_frame(cube, [2020, 2021], ["A", "B"], ["x", "y", "z"], "v")
    back = numeric.build_cube(frame, "v", [2020, 2021], ["A", "B"], ["x", "y", "z"])
    np.testing.assert_array_equal(back, cube)
