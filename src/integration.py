"""Stage 5 - Integration: join the two PSA tables on region and year.

Join design
-----------
* Key: ``(year, region_key)``. ``region_key`` comes from
  ``data/reference/region_crosswalk.csv`` because the two tables name regions
  differently ("NCR a" vs "NCR - National Capital Region").
* Left table: government practitioners per region-year (Table 9.14,
  2013-2023, 187 rows after summing the four categories).
* Right table: regulated hospitals per region-year (Table 9.18, 2020-2024,
  85 rows after pivoting the three sectors to columns).
* Cardinality: one-to-one, enforced with ``validate="one_to_one"``.
* An outer join with ``indicator=True`` keeps unmatched rows so they can be
  counted: 2013-2019 practitioner rows and 2024 hospital rows have no
  partner. The analysis uses the 68 matched rows (2020-2023 x 17 regions).

Derived measure
---------------
``practitioners_per_gov_hospital`` = government practitioners / government
hospitals. Both are public-sector counts, so the ratio compares the size of
the government health workforce with the size of the government hospital
network in each region. It is not a staffing ratio: Table 9.14 also counts
staff in rural health units and offices, not only in hospitals.
"""

from pathlib import Path

import pandas as pd

from src.config import PRACTITIONER_CATEGORIES
from src.exceptions import IntegrationError
from src.log_utils import get_logger

log = get_logger("integration")

KEY = ["year", "region_key"]


def practitioners_by_region_year(practitioners: pd.DataFrame) -> pd.DataFrame:
    """One row per year x region with a column per category and their total.

    ``min_count=4`` makes the total missing (not 0) when a region-year was not
    reported, so Caraga 2013 does not appear as zero staff.
    """
    wide = practitioners.pivot_table(index=KEY, columns="category", values="count",
                                     aggfunc="first", dropna=False)
    wide = wide.reindex(columns=PRACTITIONER_CATEGORIES)
    wide.columns = [f"{c.lower()}" for c in wide.columns]
    wide["total_practitioners"] = wide.sum(axis=1, min_count=len(PRACTITIONER_CATEGORIES))
    return wide.reset_index()


def hospitals_by_region_year(hospitals: pd.DataFrame) -> pd.DataFrame:
    """One row per year x region with total, government and private hospital columns."""
    wide = hospitals.pivot_table(index=KEY, columns="sector", values="count", aggfunc="first")
    wide = wide.rename(columns={"Total": "hospitals_total", "Government": "hospitals_government",
                                "Private": "hospitals_private"})
    wide.columns.name = None
    return wide.reset_index()


def merge_workforce_hospitals(workforce: pd.DataFrame, hospitals: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Outer-join workforce and hospital tables on ``(year, region_key)`` and check the result.

    Parameters
    ----------
    workforce : pd.DataFrame
        Output of :func:`practitioners_by_region_year`.
    hospitals : pd.DataFrame
        Output of :func:`hospitals_by_region_year`.

    Returns
    -------
    (merged, report) : (pd.DataFrame, dict)
        ``merged`` keeps all rows with a ``_merge`` column
        (``both`` / ``left_only`` / ``right_only``). ``report`` holds the
        row-count, key, cardinality and total checks.

    Raises
    ------
    IntegrationError
        Duplicate keys, a row count that does not add up, matched rows with
        unequal region sets, or totals that change during the merge.
    """
    for name, frame in (("workforce", workforce), ("hospitals", hospitals)):
        dupes = frame.duplicated(KEY).sum()
        if dupes:
            raise IntegrationError(f"{name} table has {dupes} duplicate (year, region_key) keys.")

    try:
        merged = workforce.merge(hospitals, on=KEY, how="outer", validate="one_to_one", indicator=True)
    except pd.errors.MergeError as error:   # cardinality violated
        raise IntegrationError(f"Merge is not one-to-one: {error}") from error

    counts = merged["_merge"].value_counts()
    n_both, n_left, n_right = (int(counts.get(k, 0)) for k in ("both", "left_only", "right_only"))
    matched = merged[merged["_merge"] == "both"]
    overlap_years = sorted(matched["year"].unique())

    # Totals must be unchanged by the join, for the overlapping years.
    hosp_in = hospitals.loc[hospitals["year"].isin(overlap_years), "hospitals_government"].sum()
    hosp_out = matched["hospitals_government"].sum()
    work_in = workforce.loc[workforce["year"].isin(overlap_years), "total_practitioners"].sum()
    work_out = matched["total_practitioners"].sum()
    regions_per_year = matched.groupby("year")["region_key"].nunique()

    report = {
        "left_rows": len(workforce), "right_rows": len(hospitals), "merged_rows": len(merged),
        "matched_rows": n_both, "left_only_rows": n_left, "right_only_rows": n_right,
        "row_count_identity_holds": len(merged) == n_both + n_left + n_right
                                    and len(workforce) == n_both + n_left
                                    and len(hospitals) == n_both + n_right,
        "cardinality": "one_to_one (checked by pandas validate=)",
        "overlap_years": f"{overlap_years[0]}-{overlap_years[-1]}" if overlap_years else "none",
        "left_only_years": sorted(merged.loc[merged["_merge"] == "left_only", "year"].unique().tolist()),
        "right_only_years": sorted(merged.loc[merged["_merge"] == "right_only", "year"].unique().tolist()),
        "regions_matched_each_year": bool(regions_per_year.eq(17).all()),
        "gov_hospital_total_preserved": bool(hosp_in == hosp_out),
        "practitioner_total_preserved": bool(work_in == work_out),
    }
    problems = [k for k in ("row_count_identity_holds", "regions_matched_each_year",
                            "gov_hospital_total_preserved", "practitioner_total_preserved") if not report[k]]
    if n_both == 0:
        problems.append("no matched rows (check the join key)")
    if problems:
        raise IntegrationError(f"Merge checks failed: {problems}")
    log.info("Merged %d workforce rows with %d hospital rows: %d matched, %d left-only, %d right-only",
             len(workforce), len(hospitals), n_both, n_left, n_right)
    return merged, report


def add_ratios(matched: pd.DataFrame) -> pd.DataFrame:
    """Add workforce-to-government-hospital ratios to matched rows (vectorised)."""
    result = matched.copy()
    gov = result["hospitals_government"].astype("Float64")
    result["practitioners_per_gov_hospital"] = (result["total_practitioners"] / gov).round(1)
    result["doctors_per_gov_hospital"] = (result["doctors"] / gov).round(2)
    result["nurses_per_gov_hospital"] = (result["nurses"] / gov).round(2)
    result["private_share_of_hospitals_pct"] = (100 * result["hospitals_private"] / result["hospitals_total"]).round(1)
    return result


def integrate(cleaned: dict, crosswalk: pd.DataFrame, output_dir: Path) -> dict:
    """Build, merge, check and save the integrated region-year table.

    Writes ``integrated_region_year.csv`` (matched rows with ratios),
    ``merge_all_rows.csv`` (every row with its ``_merge`` status),
    ``unmatched_records.csv`` and ``integration_checks.csv``.

    Returns
    -------
    dict
        ``workforce``, ``hospitals``, ``merged``, ``integrated``, ``report``.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    workforce = practitioners_by_region_year(cleaned["practitioners"])
    hospitals = hospitals_by_region_year(cleaned["hospitals"])
    merged, report = merge_workforce_hospitals(workforce, hospitals)

    names = crosswalk[["region_key", "region_name", "island_group", "sort_order"]]
    merged = merged.merge(names, on="region_key", how="left", validate="many_to_one")
    merged = merged.sort_values(["year", "sort_order"]).reset_index(drop=True)
    merged["_merge"] = merged["_merge"].astype(str)
    integrated = add_ratios(merged[merged["_merge"] == "both"].drop(columns="_merge"))

    integrated.to_csv(output_dir / "integrated_region_year.csv", index=False, lineterminator="\n")
    merged.to_csv(output_dir / "merge_all_rows.csv", index=False, lineterminator="\n")
    merged[merged["_merge"] != "both"][KEY + ["region_name", "_merge"]].to_csv(
        output_dir / "unmatched_records.csv", index=False, lineterminator="\n")
    pd.DataFrame({"check": list(report), "value": [str(v) for v in report.values()]}).to_csv(
        output_dir / "integration_checks.csv", index=False, lineterminator="\n")
    return {"workforce": workforce, "hospitals": hospitals, "merged": merged,
            "integrated": integrated, "report": report}
