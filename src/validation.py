"""Stage 4 - Validation: schema and consistency checks on the cleaned tables.

Each check returns one row with ``passed`` True/False, so the full list can be
saved as evidence (``outputs/reports/validation_checks.csv``). Critical
failures stop the workflow with :class:`DataValidationError`.

All comparisons use vectorised groupby/merge operations; there are no
row-by-row loops.
"""

from pathlib import Path

import pandas as pd

from src.cleaning import load_crosswalk, normalise_labels
from src.config import (EXPECTED_REGION_COUNT, HOSPITAL_YEARS, PRACTITIONER_CATEGORIES,
                        PRACTITIONER_YEARS)
from src.exceptions import DataValidationError, SchemaError
from src.log_utils import get_logger

log = get_logger("validation")

PRACTITIONER_SCHEMA = {"year": "integer", "category": "string", "region_key": "string",
                       "count_raw": "integer", "national_total": "integer",
                       "reported": "bool", "count": "integer"}
HOSPITAL_SCHEMA = {"year": "integer", "sector": "string", "region_key": "string", "count": "integer"}

_TYPE_TESTS = {
    "integer": pd.api.types.is_integer_dtype,
    "string": lambda s: pd.api.types.is_string_dtype(s) or pd.api.types.is_object_dtype(s),
    "bool": pd.api.types.is_bool_dtype,
    "float": pd.api.types.is_float_dtype,
}


def check_schema(frame: pd.DataFrame, schema: dict, name: str) -> None:
    """Check that ``frame`` has every column in ``schema`` with the right type.

    Parameters
    ----------
    frame : pd.DataFrame
        Table to check.
    schema : dict
        ``{column: kind}`` where kind is ``"integer"``, ``"string"``, ``"bool"`` or ``"float"``.
    name : str
        Table name for error messages.

    Raises
    ------
    SchemaError
        If a column is missing or has the wrong type.
    """
    missing = [col for col in schema if col not in frame.columns]
    if missing:
        raise SchemaError(f"{name}: missing required columns {missing}")
    wrong = [f"{col} (expected {kind}, got {frame[col].dtype})"
             for col, kind in schema.items() if not _TYPE_TESTS[kind](frame[col])]
    if wrong:
        raise SchemaError(f"{name}: wrong column types: {wrong}")


def _check(dataset: str, check: str, passed: bool, detail: str, critical: bool = True) -> dict:
    """Package one check result as a dictionary row."""
    return {"dataset": dataset, "check": check, "passed": bool(passed),
            "critical": critical, "detail": detail}


def practitioner_total_checks(practitioners: pd.DataFrame) -> pd.DataFrame:
    """Compare the sum of the 17 regional counts with the printed national total."""
    table = (practitioners.groupby(["year", "category"], sort=False)
             .agg(regional_sum=("count_raw", "sum"), national_total=("national_total", "first"))
             .reset_index())
    table["difference"] = table["regional_sum"] - table["national_total"]
    table["matches"] = table["difference"].eq(0)
    return table


def hospital_sector_checks(hospitals: pd.DataFrame) -> pd.DataFrame:
    """Check Total = Government + Private for every region and year."""
    wide = hospitals.pivot_table(index=["year", "region_key"], columns="sector",
                                 values="count", aggfunc="first").reset_index()
    wide.columns.name = None
    wide["difference"] = wide["Total"] - (wide["Government"] + wide["Private"])
    wide["matches"] = wide["difference"].eq(0)
    return wide


def hospital_national_checks(hospitals: pd.DataFrame, national: pd.DataFrame) -> pd.DataFrame:
    """Compare regional hospital sums with the "Total Number of Hospitals" row."""
    sums = hospitals.groupby(["year", "sector"], as_index=False)["count"].sum()
    table = sums.merge(national, on=["year", "sector"], how="outer", validate="one_to_one", indicator=True)
    table["difference"] = table["count"] - table["national_count"]
    table["matches"] = table["_merge"].eq("both") & table["difference"].eq(0)
    return table.drop(columns="_merge").rename(columns={"count": "regional_sum"})


def validate_practitioners(practitioners: pd.DataFrame) -> tuple[list[dict], pd.DataFrame]:
    """Run every check on the cleaned Table 9.14 data.

    Returns
    -------
    (checks, totals) : (list of dict, pd.DataFrame)
        Check rows, and the national-total comparison table.
    """
    check_schema(practitioners, PRACTITIONER_SCHEMA, "practitioners")
    name = "T9_14 practitioners"
    p = practitioners
    totals = practitioner_total_checks(p)
    dup = p.duplicated(["year", "category", "region_key"]).sum()
    unreported = p.loc[~p["reported"], ["region_key", "year"]].drop_duplicates()
    checks = [
        _check(name, "No duplicate year/category/region keys", dup == 0, f"{dup} duplicates"),
        _check(name, "No missing raw counts", p["count_raw"].notna().all(), f"{p['count_raw'].isna().sum()} missing"),
        _check(name, "No negative counts", (p["count_raw"].dropna() >= 0).all(), "min = " + str(p["count_raw"].min())),
        _check(name, f"{EXPECTED_REGION_COUNT} regions present", p["region_key"].nunique() == EXPECTED_REGION_COUNT,
               f"{p['region_key'].nunique()} regions"),
        _check(name, "Years 2013-2023 present", sorted(p["year"].unique()) == PRACTITIONER_YEARS,
               f"{p['year'].min()}-{p['year'].max()}, {p['year'].nunique()} years"),
        _check(name, "All four categories in every year",
               p.groupby("year")["category"].nunique().eq(len(PRACTITIONER_CATEGORIES)).all(), "Doctors/Dentists/Nurses/Midwives"),
        _check(name, "Regional sum = national total", totals["matches"].all(),
               f"{int(totals['matches'].sum())}/{len(totals)} year-category pairs match"),
        _check(name, "Region-years treated as not reported", True,
               ", ".join(unreported["region_key"] + " " + unreported["year"].astype(str)) or "none", critical=False),
    ]
    return checks, totals


def validate_hospitals(hospitals: pd.DataFrame, national: pd.DataFrame) -> tuple[list[dict], pd.DataFrame, pd.DataFrame]:
    """Run every check on the cleaned Table 9.18 data.

    Returns
    -------
    (checks, sector_table, national_table)
    """
    check_schema(hospitals, HOSPITAL_SCHEMA, "hospitals")
    name = "T9_18 hospitals"
    h = hospitals
    sectors = hospital_sector_checks(h)
    nat = hospital_national_checks(h, national)
    dup = h.duplicated(["year", "sector", "region_key"]).sum()
    checks = [
        _check(name, "No duplicate year/sector/region keys", dup == 0, f"{dup} duplicates"),
        _check(name, "No missing counts", h["count"].notna().all(), f"{h['count'].isna().sum()} missing"),
        _check(name, "No negative counts", (h["count"].dropna() >= 0).all(), "min = " + str(h["count"].min())),
        _check(name, f"{EXPECTED_REGION_COUNT} regions present", h["region_key"].nunique() == EXPECTED_REGION_COUNT,
               f"{h['region_key'].nunique()} regions"),
        _check(name, "Years 2020-2024 present", sorted(h["year"].unique()) == HOSPITAL_YEARS,
               f"{h['year'].min()}-{h['year'].max()}"),
        _check(name, "Total = Government + Private (each region-year)", sectors["matches"].all(),
               f"{int(sectors['matches'].sum())}/{len(sectors)} region-years match"),
        _check(name, "Regional sum = national row (each year-sector)", nat["matches"].all(),
               f"{int(nat['matches'].sum())}/{len(nat)} year-sectors match"),
    ]
    return checks, sectors, nat


def compare_with_reference(practitioners: pd.DataFrame, hospitals: pd.DataFrame,
                           reference_dir: Path, crosswalk: pd.DataFrame) -> tuple[list[dict], pd.DataFrame]:
    """Compare parsed values with the hand-cleaned reference CSVs in ``data/reference``.

    The reference files are wide (one column per region). They are reshaped
    to long form, mapped to ``region_key`` with the crosswalk, and joined on
    the full key. Any key present on only one side, or any differing value,
    is reported. The raw-derived values are kept either way.

    Returns
    -------
    (checks, differences) : (list of dict, pd.DataFrame)
        ``differences`` lists every cell that does not agree (empty if all agree).
    """
    reference_dir = Path(reference_dir)
    ref_p = pd.read_csv(reference_dir / "T9_14_cleaned.csv").drop(columns="Total")
    ref_p = ref_p.melt(id_vars=["Year", "Medical Practitioners"], var_name="label", value_name="reference")
    ref_p["region_key"] = ref_p["label"].map(crosswalk.set_index("practitioner_label")["region_key"])
    ref_p = ref_p.rename(columns={"Year": "year", "Medical Practitioners": "category"})

    ref_h = pd.read_csv(reference_dir / "T9_18_cleaned.csv").drop(columns="Total Number of Hospitals")
    ref_h = ref_h.melt(id_vars=["Year", "Type"], var_name="label", value_name="reference")
    ref_h["region_key"] = normalise_labels(ref_h["label"]).map(crosswalk.set_index("hospital_label")["region_key"])
    ref_h = ref_h.rename(columns={"Year": "year", "Type": "sector"})

    p_cmp = practitioners.merge(ref_p[["year", "category", "region_key", "reference"]],
                                on=["year", "category", "region_key"], how="outer",
                                validate="one_to_one", indicator=True)
    p_cmp = p_cmp.rename(columns={"count_raw": "parsed"})
    h_cmp = hospitals.merge(ref_h[["year", "sector", "region_key", "reference"]],
                            on=["year", "sector", "region_key"], how="outer",
                            validate="one_to_one", indicator=True)
    h_cmp = h_cmp.rename(columns={"count": "parsed"})

    frames = []
    for name, cmp in (("T9_14", p_cmp), ("T9_18", h_cmp)):
        bad = cmp["_merge"].ne("both") | cmp["parsed"].ne(cmp["reference"]).fillna(True)
        frames.append(cmp.loc[bad].assign(dataset=name))
    differences = pd.concat(frames, ignore_index=True)
    checks = [
        _check("T9_14 practitioners", "Parsed values equal reference file", p_cmp["_merge"].eq("both").all()
               and differences["dataset"].ne("T9_14").all(), f"{len(p_cmp)} cells compared", critical=False),
        _check("T9_18 hospitals", "Parsed values equal reference file", h_cmp["_merge"].eq("both").all()
               and differences["dataset"].ne("T9_18").all(), f"{len(h_cmp)} cells compared", critical=False),
    ]
    return checks, differences


def validate(cleaned: dict, reference_dir: Path, crosswalk_path: Path, report_dir: Path,
             raise_on_fail: bool = True) -> dict:
    """Run all validation checks, save the evidence, and stop on critical failures.

    Parameters
    ----------
    cleaned : dict
        Output of ``cleaning.clean_raw_datasets``.
    reference_dir : Path
        Folder with ``T9_14_cleaned.csv`` and ``T9_18_cleaned.csv``.
    crosswalk_path : Path
        Path to ``region_crosswalk.csv``.
    report_dir : Path
        Where ``validation_report.txt`` and the check tables are written.
    raise_on_fail : bool
        If True (default), raise :class:`DataValidationError` when a critical check fails.

    Returns
    -------
    dict
        ``status`` ("PASS" / "REVIEW" / "FAIL") and ``checks`` (DataFrame).
    """
    report_dir = Path(report_dir)
    report_dir.mkdir(parents=True, exist_ok=True)
    crosswalk = load_crosswalk(crosswalk_path)

    p_checks, totals = validate_practitioners(cleaned["practitioners"])
    h_checks, sectors, national = validate_hospitals(cleaned["hospitals"], cleaned["hospitals_national"])
    r_checks, differences = compare_with_reference(cleaned["practitioners"], cleaned["hospitals"],
                                                   reference_dir, crosswalk)
    checks = pd.DataFrame(p_checks + h_checks + r_checks)

    critical_fail = (~checks["passed"] & checks["critical"]).any()
    any_fail = (~checks["passed"]).any()
    status = "FAIL" if critical_fail else ("REVIEW" if any_fail else "PASS")

    checks.to_csv(report_dir / "validation_checks.csv", index=False, lineterminator="\n")
    totals.to_csv(report_dir / "practitioner_total_checks.csv", index=False, lineterminator="\n")
    sectors.to_csv(report_dir / "hospital_sector_checks.csv", index=False, lineterminator="\n")
    national.to_csv(report_dir / "hospital_national_checks.csv", index=False, lineterminator="\n")
    differences.to_csv(report_dir / "reference_differences.csv", index=False, lineterminator="\n")

    labels = checks["passed"].map({True: "[PASS] ", False: "[FAIL] "})
    lines = [f"Validation status: {status}", ""]
    lines += (labels + checks["dataset"] + ": " + checks["check"] + " -- " + checks["detail"]).tolist()
    (report_dir / "validation_report.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    log.info("Validation %s: %d/%d checks passed", status, int(checks["passed"].sum()), len(checks))

    if critical_fail and raise_on_fail:
        failed = checks.loc[~checks["passed"] & checks["critical"], "check"].tolist()
        raise DataValidationError(f"Critical validation checks failed: {failed}")
    return {"status": status, "checks": checks}
