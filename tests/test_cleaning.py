"""Cleaning: number conversion, parsing on small synthetic tables, edge cases."""

import pandas as pd
import pytest

from src.cleaning import (flag_unreported_blocks, load_crosswalk, normalise_labels, parse_hospitals,
                          parse_practitioners, to_count)
from src.exceptions import SchemaError
from tests.conftest import practitioner_text, raw_frame, region_values


# ---------------------------------------------------------------- to_count
def test_to_count_handles_separators_spaces_and_missing_markers():
    result = to_count(pd.Series(["1,166", " 87 ", "", "-", "..", "2 927"]))
    assert result.tolist()[:2] == [1166, 87]
    assert result.isna().tolist() == [False, False, True, True, True, False]
    assert result.iloc[5] == 2927
    assert str(result.dtype) == "Int64"


@pytest.mark.parametrize("bad", ["12a", "abc", "1.5", "-4"])
def test_to_count_rejects_invalid_values(bad):
    with pytest.raises(ValueError):
        to_count(pd.Series(["10", bad]))


def test_normalise_labels_fixes_line_breaks_and_double_spaces():
    out = normalise_labels(pd.Series(["Govern-\nment", "Region IV-A  CALABARZON", "  BARMM "]))
    assert out.tolist() == ["Government", "Region IV-A CALABARZON", "BARMM"]


# ---------------------------------------------------------------- crosswalk
def test_crosswalk_has_17_unique_regions(crosswalk):
    assert len(crosswalk) == 17
    assert crosswalk["region_key"].is_unique


def test_crosswalk_with_duplicate_key_is_rejected(paths, tmp_path):
    frame = pd.read_csv(paths.crosswalk)
    frame.loc[1, "region_key"] = frame.loc[0, "region_key"]
    bad = tmp_path / "crosswalk.csv"
    frame.to_csv(bad, index=False)
    with pytest.raises(SchemaError, match="duplicate"):
        load_crosswalk(bad)


# ---------------------------------------------------------------- Table 9.14
def test_parse_practitioners_small_table(crosswalk):
    text = practitioner_text(["2020" + "," * 19,
                              "Doctors," + region_values(1),
                              "Nurses," + region_values(100),
                              "," * 19])
    long = parse_practitioners(raw_frame(text), crosswalk)
    assert len(long) == 2 * 17
    ncr_doctors = long[(long["category"] == "Doctors") & (long["region_key"] == "NCR")]
    assert ncr_doctors["count_raw"].item() == 1
    assert (long["year"] == 2020).all()
    assert long.groupby("category")["count_raw"].sum().to_dict() == {"Doctors": 153, "Nurses": 1836}


def test_parse_practitioners_unknown_region_label_raises(crosswalk):
    header = practitioner_text([]).splitlines()[2].replace("BARMM", "ARMM")
    text = practitioner_text(["2020" + "," * 19, "Doctors," + region_values()], header=header)
    with pytest.raises(SchemaError):
        parse_practitioners(raw_frame(text), crosswalk)


def test_parse_practitioners_duplicate_block_raises(crosswalk):
    rows = ["2020" + "," * 19, "Doctors," + region_values(), "Doctors," + region_values()]
    with pytest.raises(SchemaError, match="more than once"):
        parse_practitioners(raw_frame(practitioner_text(rows)), crosswalk)


def test_parse_practitioners_text_value_raises(crosswalk):
    values = region_values().replace(",5,", ",five,")
    rows = ["2020" + "," * 19, "Doctors," + values]
    with pytest.raises(ValueError, match="Non-numeric"):
        parse_practitioners(raw_frame(practitioner_text(rows)), crosswalk)


def test_real_practitioner_table_shape(cleaned):
    p = cleaned["practitioners"]
    assert len(p) == 11 * 4 * 17
    assert p["count_raw"].notna().all()


# ---------------------------------------------------------------- unreported blocks (documented defect)
def test_all_zero_region_year_is_marked_not_reported():
    frame = pd.DataFrame({"year": [2013] * 4 + [2014] * 4, "region_key": ["CARAGA"] * 8,
                          "category": ["Doctors", "Dentists", "Nurses", "Midwives"] * 2,
                          "count_raw": pd.array([0, 0, 0, 0, 5, 0, 7, 9], dtype="Int64")})
    out = flag_unreported_blocks(frame)
    assert out.loc[out["year"] == 2013, "count"].isna().all()
    # A single zero inside a reported block stays a real zero.
    assert out.loc[(out["year"] == 2014) & (out["category"] == "Dentists"), "count"].item() == 0
    assert out["count_raw"].tolist() == frame["count_raw"].tolist()      # raw kept


def test_caraga_2013_is_the_only_unreported_block(cleaned):
    p = cleaned["practitioners"]
    flagged = p.loc[~p["reported"], ["region_key", "year"]].drop_duplicates()
    assert flagged.to_dict("records") == [{"region_key": "CARAGA", "year": 2013}]


# ---------------------------------------------------------------- Table 9.18
def test_parse_hospitals_real_table(cleaned):
    h = cleaned["hospitals"]
    assert len(h) == 5 * 3 * 17
    assert set(h["sector"]) == {"Total", "Government", "Private"}
    assert cleaned["hospitals_national"]["national_count"].iloc[0] == 1283


def test_parse_hospitals_unknown_region_raises(acquired, crosswalk):
    table = acquired["T9_18_raw.csv"]["table"].copy()
    table.iat[10, 0] = "Region XX - Atlantis"
    with pytest.raises(SchemaError, match="Atlantis"):
        parse_hospitals(table, crosswalk)


def test_parse_hospitals_missing_header_raises(acquired, crosswalk):
    table = acquired["T9_18_raw.csv"]["table"].copy()
    table.iat[2, 0] = "Area"
    with pytest.raises(SchemaError, match="Regions"):
        parse_hospitals(table, crosswalk)


def test_quality_report_shows_before_and_after(cleaned):
    q = cleaned["quality"]
    row = q[q["quality_measure"].str.startswith("Numbers stored as text") & (q["dataset"] == "T9_14")]
    assert row["before_raw"].item() == 195 and row["after_cleaning"].item() == 0
