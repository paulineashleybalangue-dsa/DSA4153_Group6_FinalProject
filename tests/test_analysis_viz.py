"""Analysis results that answer the questions, and the figure functions."""

import pandas as pd
import pytest

from src import viz
from src.analysis import (hospital_sector_change, hospital_sector_trend, national_trend, run_analysis)


@pytest.fixture(scope="module")
def results(cleaned, integrated, crosswalk, tmp_path_factory):
    return run_analysis(cleaned, integrated, crosswalk, tmp_path_factory.mktemp("reports"))


def test_national_totals_equal_printed_psa_totals(cleaned, crosswalk):
    trend = national_trend(cleaned["practitioners"], crosswalk)
    printed = cleaned["practitioners"].groupby(["year", "category"])["national_total"].first()
    merged = trend.set_index(["year", "category"])["national_total"]
    assert (merged == printed.reindex(merged.index)).all()


def test_2019_nurse_jump_is_flagged(cleaned, crosswalk):
    trend = national_trend(cleaned["practitioners"], crosswalk)
    row = trend.query("year == 2019 and category == 'Nurses'").iloc[0]
    assert row["large_change_flag"] and row["yoy_change_pct"] > 100


def test_hospital_change_values(cleaned):
    change = hospital_sector_change(hospital_sector_trend(cleaned["hospitals"])).set_index("sector")
    assert change.loc["Government", "absolute_change"] == 456 - 428
    assert change.loc["Private", "percent_change"] == pytest.approx(round((856 / 855 - 1) * 100, 2))


def test_hospital_change_zero_baseline_gives_nan():
    trend = pd.DataFrame({"year": [2020, 2021], "Government": [0, 5], "Private": [3, 3], "Total": [3, 8]})
    change = hospital_sector_change(trend).set_index("sector")
    assert pd.isna(change.loc["Government", "percent_change"])


def test_regional_shares_sum_to_100(results):
    assert results["q2_regional_shares"]["all_practitioners_share_pct"].sum() == pytest.approx(100, abs=0.05)


def test_create_figures_writes_seven_nonempty_pngs(results, cleaned, integrated, crosswalk, tmp_path):
    (tmp_path / "stale.png").write_bytes(b"old")
    paths = viz.create_figures(results, cleaned, integrated, crosswalk, tmp_path)
    assert len(paths) == 7
    assert sorted(p.name for p in tmp_path.glob("*.png")) == sorted(p.name for p in paths)  # stale file removed
    assert all(p.stat().st_size > 10_000 for p in paths)


def test_chart_functions_reject_empty_or_wrong_input(tmp_path):
    with pytest.raises(ValueError, match="empty"):
        viz.line_chart(pd.DataFrame(columns=["year", "v", "g"]), "year", "v", "g", "t", "y", tmp_path / "a.png")
    with pytest.raises(ValueError, match="Missing columns"):
        viz.bar_chart(pd.DataFrame({"year": [1]}), "year", "value", "t", "x", "y", tmp_path / "b.png")
    with pytest.raises(ValueError, match="At most"):
        viz.colour_map(list("abcdefgh"))
