"""Stage 6 - Analysis: tables that answer the three project questions.

Q1  How have government medical practitioner counts changed over time (2013-2023)?
Q2  How are practitioners distributed across regions, and how does each
    region's government workforce compare with its government hospitals?
Q3  How have regulated hospital counts changed across regions and ownership
    types (2020-2024)?

Every function takes DataFrames and returns a DataFrame, so the notebook can
call them one at a time and show the result next to the explanation.
"""

from pathlib import Path

import numpy as np
import pandas as pd

from src import numeric
from src.config import ANOMALY_THRESHOLD_PCT, PRACTITIONER_CATEGORIES
from src.log_utils import get_logger

log = get_logger("analysis")


def practitioner_cube(practitioners: pd.DataFrame, crosswalk: pd.DataFrame,
                      value_column: str = "count") -> tuple[np.ndarray, list, list, list]:
    """Build the (year, category, region) array and return it with its axis labels."""
    years = sorted(practitioners["year"].unique().tolist())
    regions = crosswalk["region_key"].tolist()
    cube = numeric.build_cube(practitioners, value_column, years, PRACTITIONER_CATEGORIES, regions)
    return cube, years, PRACTITIONER_CATEGORIES, regions


# ----------------------------------------------------------------- Q1
def national_trend(practitioners: pd.DataFrame, crosswalk: pd.DataFrame) -> pd.DataFrame:
    """National total per year and category, with year-over-year percent change.

    Totals use ``count_raw`` (the printed values) so they equal the PSA
    national totals exactly.
    """
    cube, years, cats, _ = practitioner_cube(practitioners, crosswalk, "count_raw")
    national = np.nansum(cube, axis=2)                          # (year, category)
    yoy = numeric.year_over_year_change(national[:, :, None])[:, :, 0]
    yoy = np.vstack([np.full((1, len(cats)), np.nan), yoy])     # first year has no change
    frame = pd.DataFrame({
        "year": np.repeat(years, len(cats)),
        "category": np.tile(cats, len(years)),
        "national_total": national.reshape(-1).astype(int),
        "yoy_change_pct": np.round(yoy.reshape(-1), 1),
    })
    frame["large_change_flag"] = numeric.flag_large_changes(frame["yoy_change_pct"].to_numpy(), ANOMALY_THRESHOLD_PCT)
    return frame


def regional_anomalies(practitioners: pd.DataFrame, crosswalk: pd.DataFrame,
                       threshold: float = ANOMALY_THRESHOLD_PCT) -> pd.DataFrame:
    """List every region-category-year whose count changed by more than ``threshold`` percent."""
    cube, years, cats, regions = practitioner_cube(practitioners, crosswalk)
    change = numeric.year_over_year_change(cube)
    mask = numeric.flag_large_changes(change, threshold)
    y, c, r = np.nonzero(mask)
    frame = pd.DataFrame({
        "year": np.asarray(years)[1:][y], "category": np.asarray(cats)[c],
        "region_key": np.asarray(regions)[r],
        "previous": cube[y, c, r].astype(int), "current": cube[y + 1, c, r].astype(int),
        "change_pct": np.round(change[y, c, r], 1),
    })
    return frame.merge(crosswalk[["region_key", "region_name"]], on="region_key", how="left")


def anomalies_per_year(anomalies: pd.DataFrame, years: list) -> pd.DataFrame:
    """Count flagged region-category changes per year (shows reporting breaks)."""
    counts = anomalies.groupby("year").size().reindex(years[1:], fill_value=0)
    return counts.rename("flagged_changes").reset_index()


# ----------------------------------------------------------------- Q2
def regional_shares_table(practitioners: pd.DataFrame, crosswalk: pd.DataFrame, year: int) -> pd.DataFrame:
    """Each region's share (%) of national practitioners per category, for one year."""
    cube, years, cats, regions = practitioner_cube(practitioners, crosswalk)
    shares = numeric.regional_shares(cube)[years.index(year)]          # (category, region)
    total_share = numeric.regional_shares(np.nansum(cube, axis=1, keepdims=True))[years.index(year), 0]
    frame = pd.DataFrame(np.round(shares.T * 100, 2), columns=[f"{c.lower()}_share_pct" for c in cats])
    frame.insert(0, "region_key", regions)
    frame["all_practitioners_share_pct"] = np.round(total_share * 100, 2)
    frame = crosswalk[["region_key", "region_name", "island_group"]].merge(frame, on="region_key")
    return frame.sort_values("all_practitioners_share_pct", ascending=False).reset_index(drop=True)


def concentration_table(practitioners: pd.DataFrame, crosswalk: pd.DataFrame) -> pd.DataFrame:
    """Gini coefficient across regions for every year and category."""
    cube, years, cats, _ = practitioner_cube(practitioners, crosswalk)
    gini = numeric.gini_coefficient(cube, axis=2)                       # (year, category)
    frame = pd.DataFrame(np.round(gini, 3), columns=cats)
    frame.insert(0, "year", years)
    return frame


def regional_growth(practitioners: pd.DataFrame, crosswalk: pd.DataFrame,
                    start_year: int, end_year: int) -> pd.DataFrame:
    """Compound annual growth (%) of all practitioners per region between two years."""
    cube, years, _, regions = practitioner_cube(practitioners, crosswalk)
    totals = np.sum(cube, axis=1)              # NaN stays NaN for unreported region-years
    window = totals[years.index(start_year): years.index(end_year) + 1]
    rate = numeric.growth_rate(window[:, None, :])[0]
    frame = pd.DataFrame({"region_key": regions, f"total_{start_year}": window[0], f"total_{end_year}": window[-1],
                          "annual_growth_pct": np.round(rate, 2)})
    return crosswalk[["region_key", "region_name"]].merge(frame, on="region_key")


def workforce_vs_hospitals(integrated: pd.DataFrame, year: int) -> pd.DataFrame:
    """Rank regions by government practitioners per government hospital for one year."""
    cols = ["region_name", "island_group", "total_practitioners", "hospitals_government",
            "practitioners_per_gov_hospital", "doctors_per_gov_hospital", "nurses_per_gov_hospital"]
    frame = integrated.loc[integrated["year"] == year, cols]
    return frame.sort_values("practitioners_per_gov_hospital", ascending=False).reset_index(drop=True)


# ----------------------------------------------------------------- Q3
def hospital_sector_trend(hospitals: pd.DataFrame) -> pd.DataFrame:
    """National hospital totals per year and sector, plus private share."""
    wide = hospitals.pivot_table(index="year", columns="sector", values="count", aggfunc="sum")
    wide = wide[["Government", "Private", "Total"]]
    wide["private_share_pct"] = (100 * wide["Private"] / wide["Total"]).round(1)
    wide.columns.name = None
    return wide.reset_index()


def hospital_sector_change(trend: pd.DataFrame) -> pd.DataFrame:
    """Absolute and percent change per sector from the first to the last year."""
    first, last = trend.iloc[0], trend.iloc[-1]
    sectors = ["Government", "Private", "Total"]
    start = first[sectors].to_numpy(dtype=float)
    end = last[sectors].to_numpy(dtype=float)
    pct = np.divide(end - start, start, out=np.full_like(start, np.nan), where=start > 0) * 100
    return pd.DataFrame({"sector": sectors, "first_year": int(first["year"]), "first_count": start.astype(int),
                         "last_year": int(last["year"]), "last_count": end.astype(int),
                         "absolute_change": (end - start).astype(int), "percent_change": np.round(pct, 2)})


def hospital_regional_change(hospitals: pd.DataFrame, crosswalk: pd.DataFrame,
                             start_year: int, end_year: int) -> pd.DataFrame:
    """Per region: government and private hospitals in two years, and the change."""
    sub = hospitals[hospitals["year"].isin([start_year, end_year]) & hospitals["sector"].isin(["Government", "Private"])]
    wide = sub.pivot_table(index="region_key", columns=["sector", "year"], values="count", aggfunc="first")
    wide.columns = [f"{s.lower()}_{y}" for s, y in wide.columns]
    for sector in ("government", "private"):
        wide[f"{sector}_change"] = wide[f"{sector}_{end_year}"] - wide[f"{sector}_{start_year}"]
    wide[f"private_share_{end_year}_pct"] = (100 * wide[f"private_{end_year}"] /
                                             (wide[f"private_{end_year}"] + wide[f"government_{end_year}"])).round(1)
    out = crosswalk[["region_key", "region_name", "sort_order"]].merge(wide.reset_index(), on="region_key")
    return out.sort_values("sort_order").drop(columns="sort_order").reset_index(drop=True)


# ----------------------------------------------------------------- runner
def run_analysis(cleaned: dict, integrated: dict, crosswalk: pd.DataFrame, output_dir: Path) -> dict:
    """Compute every result table, save each as CSV, and return them in a dict."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    p, h = cleaned["practitioners"], cleaned["hospitals"]
    years = sorted(p["year"].unique().tolist())
    latest_p, latest_h = max(years), int(h["year"].max())
    overlap_last = int(integrated["integrated"]["year"].max())

    anomalies = regional_anomalies(p, crosswalk)
    trend = hospital_sector_trend(h)
    results = {
        "q1_national_trend": national_trend(p, crosswalk),
        "q1_regional_anomalies": anomalies,
        "q1_anomalies_per_year": anomalies_per_year(anomalies, years),
        "q2_regional_shares": regional_shares_table(p, crosswalk, latest_p),
        "q2_concentration_gini": concentration_table(p, crosswalk),
        "q2_regional_growth_2020_2023": regional_growth(p, crosswalk, 2020, 2023),
        "q2_workforce_per_gov_hospital": workforce_vs_hospitals(integrated["integrated"], overlap_last),
        "q3_hospital_sector_trend": trend,
        "q3_hospital_sector_change": hospital_sector_change(trend),
        "q3_hospital_regional_change": hospital_regional_change(h, crosswalk, int(h["year"].min()), latest_h),
    }
    for name, frame in results.items():
        frame.to_csv(output_dir / f"{name}.csv", index=False, lineterminator="\n")
    log.info("Saved %d analysis tables to %s", len(results), output_dir)
    return results
