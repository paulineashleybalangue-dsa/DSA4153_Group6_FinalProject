"""Validation: real data passes; deliberately broken copies are caught."""

import pandas as pd
import pytest

from src.exceptions import DataValidationError, SchemaError
from src.validation import (PRACTITIONER_SCHEMA, check_schema, validate, validate_hospitals,
                            validate_practitioners)


def broken_copy(cleaned, **changes):
    """Copy the cleaned dict and replace any table given as a keyword."""
    out = {k: v.copy() for k, v in cleaned.items()}
    out.update(changes)
    return out


def failed_checks(checks):
    return [c["check"] for c in checks if not c["passed"]]


def test_real_data_passes(cleaned, paths, tmp_path):
    result = validate(cleaned, paths.reference, paths.crosswalk, tmp_path)
    assert result["status"] == "PASS"
    assert (tmp_path / "validation_report.txt").read_text().startswith("Validation status: PASS")


def test_schema_missing_column_raises(cleaned):
    with pytest.raises(SchemaError, match="national_total"):
        check_schema(cleaned["practitioners"].drop(columns="national_total"), PRACTITIONER_SCHEMA, "p")


def test_schema_wrong_type_raises(cleaned):
    bad = cleaned["practitioners"].copy()
    bad["year"] = bad["year"].astype(str)
    with pytest.raises(SchemaError, match="year"):
        check_schema(bad, PRACTITIONER_SCHEMA, "p")


def test_changed_regional_value_breaks_national_total(cleaned):
    bad = cleaned["practitioners"].copy()
    bad.loc[0, "count_raw"] += 10
    checks, totals = validate_practitioners(bad)
    assert "Regional sum = national total" in failed_checks(checks)
    assert (totals["difference"] != 0).sum() == 1


def test_duplicate_row_is_caught(cleaned):
    bad = pd.concat([cleaned["practitioners"], cleaned["practitioners"].head(1)], ignore_index=True)
    checks, _ = validate_practitioners(bad)
    assert "No duplicate year/category/region keys" in failed_checks(checks)


def test_missing_region_is_caught(cleaned):
    bad = cleaned["hospitals"][cleaned["hospitals"]["region_key"] != "BARMM"].reset_index(drop=True)
    checks, _, _ = validate_hospitals(bad, cleaned["hospitals_national"])
    failed = failed_checks(checks)
    assert "17 regions present" in failed
    assert "Regional sum = national row (each year-sector)" in failed


def test_government_plus_private_mismatch_is_caught(cleaned):
    bad = cleaned["hospitals"].copy()
    row = bad.index[(bad["sector"] == "Private") & (bad["region_key"] == "NCR") & (bad["year"] == 2022)]
    bad.loc[row, "count"] += 1
    checks, sectors, _ = validate_hospitals(bad, cleaned["hospitals_national"])
    assert "Total = Government + Private (each region-year)" in failed_checks(checks)
    assert (~sectors["matches"]).sum() == 1


def test_critical_failure_stops_workflow(cleaned, paths, tmp_path):
    bad = cleaned["practitioners"].copy()
    bad.loc[5, "count_raw"] = 999_999
    with pytest.raises(DataValidationError):
        validate(broken_copy(cleaned, practitioners=bad), paths.reference, paths.crosswalk, tmp_path)


def test_reference_difference_is_reported_not_fatal(cleaned, paths, tmp_path):
    # Change one value in BOTH the regional row and the national row, so the
    # internal checks still pass but the value no longer matches the reference file.
    bad_h = cleaned["hospitals"].copy()
    bad_n = cleaned["hospitals_national"].copy()
    mask = (bad_h["year"] == 2024) & (bad_h["region_key"] == "BARMM")
    bad_h.loc[mask & bad_h["sector"].isin(["Private", "Total"]), "count"] += 1
    bad_n.loc[(bad_n["year"] == 2024) & bad_n["sector"].isin(["Private", "Total"]), "national_count"] += 1
    result = validate(broken_copy(cleaned, hospitals=bad_h, hospitals_national=bad_n),
                      paths.reference, paths.crosswalk, tmp_path)
    assert result["status"] == "REVIEW"
    assert len(pd.read_csv(tmp_path / "reference_differences.csv")) == 2
