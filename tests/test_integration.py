"""Integration: key, unmatched-record, row-count, cardinality and total checks."""

import pandas as pd
import pytest

from src.exceptions import IntegrationError
from src.integration import hospitals_by_region_year, merge_workforce_hospitals, practitioners_by_region_year


def test_merge_counts_match_expected_coverage(integrated):
    report = integrated["report"]
    assert report["left_rows"] == 11 * 17 and report["right_rows"] == 5 * 17
    assert report["matched_rows"] == 4 * 17          # 2020-2023 overlap
    assert report["left_only_rows"] == 7 * 17        # 2013-2019 practitioners only
    assert report["right_only_rows"] == 17           # 2024 hospitals only
    assert report["left_only_years"] == list(range(2013, 2020))
    assert report["right_only_years"] == [2024]
    assert report["row_count_identity_holds"]


def test_totals_preserved_through_merge(integrated, cleaned):
    matched = integrated["integrated"]
    h = cleaned["hospitals"]
    expected = h[(h["sector"] == "Government") & h["year"].between(2020, 2023)]["count"].sum()
    assert matched["hospitals_government"].sum() == expected


def test_unreported_region_year_stays_missing_not_zero(integrated):
    w = integrated["workforce"]
    caraga_2013 = w[(w["region_key"] == "CARAGA") & (w["year"] == 2013)]
    assert caraga_2013["total_practitioners"].isna().item()


def test_duplicate_key_is_rejected(cleaned):
    workforce = practitioners_by_region_year(cleaned["practitioners"])
    hospitals = hospitals_by_region_year(cleaned["hospitals"])
    duplicated = pd.concat([hospitals, hospitals.head(1)], ignore_index=True)
    with pytest.raises(IntegrationError, match="duplicate"):
        merge_workforce_hospitals(workforce, duplicated)


def test_join_on_raw_region_labels_is_caught(cleaned, crosswalk):
    """The two tables name regions differently. Joining on the printed labels
    silently matches only BARMM (the one label spelled the same in both), so
    the merge checks must stop it."""
    workforce = practitioners_by_region_year(cleaned["practitioners"])
    hospitals = hospitals_by_region_year(cleaned["hospitals"])
    workforce["region_key"] = workforce["region_key"].map(crosswalk.set_index("region_key")["practitioner_label"])
    hospitals["region_key"] = hospitals["region_key"].map(crosswalk.set_index("region_key")["hospital_label"])
    naive = workforce.merge(hospitals, on=["year", "region_key"], how="inner")
    assert len(naive) == 4 and set(naive["region_key"]) == {"BARMM"}
    with pytest.raises(IntegrationError, match="regions_matched_each_year"):
        merge_workforce_hospitals(workforce, hospitals)


def test_ratio_is_practitioners_divided_by_government_hospitals(integrated):
    row = integrated["integrated"].query("year == 2023 and region_key == 'NCR'").iloc[0]
    assert row["practitioners_per_gov_hospital"] == round(row["total_practitioners"] / row["hospitals_government"], 1)
