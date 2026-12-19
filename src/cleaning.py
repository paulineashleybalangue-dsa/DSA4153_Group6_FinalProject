"""Stage 3 - Cleaning: turn the PSA print-layout tables into tidy long tables.

Quality problems found in the raw files (counted in ``inspections.py``) and
how each one is handled here:

==============================  ===============================================
Problem in raw file             Decision
==============================  ===============================================
Numbers stored as text with     ``to_count`` removes separators and converts to
thousands separators ("1,166")  a nullable integer; any non-numeric value raises.
Year written as a row of its    Year rows are detected with a regex and
own above each block            forward-filled onto the category rows below.
Footnote letters in labels      Mapped through ``region_crosswalk.csv``, which
("NCR a", "2020 a")             also gives both tables one shared region key.
Line breaks / double spaces     Whitespace is collapsed before matching
("Govern-\\nment",              labels.
"Region IV-A  CALABARZON")
Blank separator rows            Dropped (they hold no values).
Caraga 2013 reported as 0 in    Treated as *not reported*: ``count`` is set to
all four categories             missing while ``count_raw`` keeps the 0. See
                                docs/debugging_log.md.
==============================  ===============================================

Raw values are never overwritten: ``count_raw`` always holds the value as
printed in the source.
"""

from pathlib import Path

import pandas as pd

from src.config import HOSPITAL_SECTORS, PRACTITIONER_CATEGORIES
from src.exceptions import SchemaError
from src.log_utils import get_logger

log = get_logger("cleaning")

MISSING_MARKERS = {"", "-", "\u2014", "..", "na", "n/a", "nan"}
CROSSWALK_COLUMNS = ["region_key", "region_name", "sort_order", "island_group",
                     "practitioner_label", "hospital_label"]


# --------------------------------------------------------------------------
# Small reusable helpers
# --------------------------------------------------------------------------
def normalise_labels(values: pd.Series) -> pd.Series:
    """Collapse runs of whitespace (including line breaks) and strip the ends.

    ``"Govern-\\nment"`` becomes ``"Government"`` and
    ``"Region IV-A  CALABARZON"`` becomes ``"Region IV-A CALABARZON"``.
    """
    text = values.astype("string")
    text = text.str.replace(r"-\s*\n\s*", "", regex=True)   # re-join hyphenated breaks
    return text.str.replace(r"\s+", " ", regex=True).str.strip()


def to_count(values: pd.Series, context: str = "values") -> pd.Series:
    """Convert printed counts such as ``"1,166"`` to a nullable integer Series.

    Parameters
    ----------
    values : pd.Series
        Text values from a raw table.
    context : str
        Short description used in the error message.

    Returns
    -------
    pd.Series
        dtype ``Int64``. Missing markers (blank, ``-``, ``..``, ``n/a``) become ``<NA>``.

    Raises
    ------
    ValueError
        If any value is neither a missing marker nor a whole number, or is negative.
    """
    text = values.astype("string").str.replace(",", "", regex=False).str.replace(r"\s+", "", regex=True)
    missing = text.str.lower().isin(MISSING_MARKERS) | text.isna()
    numeric = pd.to_numeric(text.mask(missing), errors="coerce")
    bad = numeric.isna() & ~missing
    if bad.any():
        examples = values[bad].head(5).tolist()
        raise ValueError(f"Non-numeric {context}: {examples}")
    if (numeric.dropna() % 1 != 0).any():
        raise ValueError(f"Non-integer {context} found.")
    if (numeric.dropna() < 0).any():
        raise ValueError(f"Negative {context} found.")
    return numeric.astype("Int64")


def load_crosswalk(path: Path) -> pd.DataFrame:
    """Load ``region_crosswalk.csv`` and check it is a valid one-row-per-region key table.

    Raises
    ------
    SchemaError
        Missing columns, duplicate keys or labels, or a region count other than 17.
    """
    crosswalk = pd.read_csv(path, dtype={"sort_order": int})
    missing = set(CROSSWALK_COLUMNS) - set(crosswalk.columns)
    if missing:
        raise SchemaError(f"Region crosswalk is missing columns: {sorted(missing)}")
    for column in ["region_key", "practitioner_label", "hospital_label"]:
        if crosswalk[column].duplicated().any():
            raise SchemaError(f"Region crosswalk has duplicate values in {column!r}.")
    if len(crosswalk) != 17:
        raise SchemaError(f"Region crosswalk should list 17 regions, found {len(crosswalk)}.")
    crosswalk["hospital_label"] = normalise_labels(crosswalk["hospital_label"])
    return crosswalk.sort_values("sort_order").reset_index(drop=True)


def _map_labels(labels: pd.Series, crosswalk: pd.DataFrame, label_column: str) -> pd.Series:
    """Map source region labels to ``region_key``; raise if any label is unknown."""
    lookup = crosswalk.set_index(label_column)["region_key"]
    keys = labels.map(lookup)
    unknown = sorted(labels[keys.isna()].unique())
    if unknown:
        raise SchemaError(f"Region labels not found in crosswalk ({label_column}): {unknown}")
    return keys


# --------------------------------------------------------------------------
# Table 9.14 - government medical practitioners
# --------------------------------------------------------------------------
def parse_practitioners(table: pd.DataFrame, crosswalk: pd.DataFrame) -> pd.DataFrame:
    """Parse raw Table 9.14 into one row per year x category x region.

    The raw layout repeats a block for every year::

        2013
        Doctors, 2,927, , 632, 87, ...
        Dentists, ...

    Parameters
    ----------
    table : pd.DataFrame
        Raw text table from ``acquisition.load_raw_table``.
    crosswalk : pd.DataFrame
        Output of :func:`load_crosswalk`.

    Returns
    -------
    pd.DataFrame
        Columns ``year, category, region_key, count_raw, national_total``.

    Raises
    ------
    SchemaError
        Region header row not found, unknown region labels, or duplicate blocks.
    """
    labels = set(crosswalk["practitioner_label"])
    stripped = pd.DataFrame(table.to_numpy(), columns=range(table.shape[1])).replace(r"^\s+|\s+$", "", regex=True)

    # Header row = the row that contains all 17 region labels.
    header_hits = stripped.isin(labels).sum(axis=1)
    header_rows = header_hits.index[header_hits == len(labels)]
    if len(header_rows) != 1:
        raise SchemaError("Table 9.14: could not find exactly one row with all 17 region labels.")
    header = stripped.loc[header_rows[0]]
    region_columns = header.index[header.isin(labels)].tolist()

    # National total column = the column whose header block says "Philippines".
    national_hits = stripped.loc[: header_rows[0]].eq("Philippines").any(axis=0)
    if not national_hits.any():
        raise SchemaError("Table 9.14: 'Philippines' (national total) column not found.")
    national_column = national_hits.idxmax()

    first = stripped[0]
    is_year_row = first.str.fullmatch(r"(19|20)\d{2}")
    year = pd.to_numeric(first.where(is_year_row), errors="coerce").ffill()
    category = first.str.title()
    is_data_row = category.isin(PRACTITIONER_CATEGORIES) & year.notna()

    block = stripped.loc[is_data_row, region_columns].copy()
    block.columns = header[region_columns].to_numpy()
    block.insert(0, "national_total", to_count(stripped.loc[is_data_row, national_column], "national totals"))
    block.insert(0, "category", category[is_data_row])
    block.insert(0, "year", year[is_data_row].astype(int))

    if block.duplicated(["year", "category"]).any():
        raise SchemaError("Table 9.14: a year/category block appears more than once.")

    long = block.melt(id_vars=["year", "category", "national_total"],
                      var_name="practitioner_label", value_name="count_text")
    long["count_raw"] = to_count(long["count_text"], "practitioner counts")
    long["region_key"] = _map_labels(long["practitioner_label"], crosswalk, "practitioner_label")
    long = long[["year", "category", "region_key", "count_raw", "national_total"]]
    log.info("Parsed Table 9.14: %d rows (%d year-category blocks x %d regions)",
             len(long), len(block), len(region_columns))
    return _sort(long, crosswalk, ["year", "category"])


def flag_unreported_blocks(practitioners: pd.DataFrame) -> pd.DataFrame:
    """Mark region-years where *every* category is 0 as not reported.

    A whole region with zero government doctors, dentists, nurses and midwives
    is not plausible, so these zeros are read as "no data" (this happens for
    Caraga in 2013). ``count`` is set to missing for those rows; ``count_raw``
    keeps the printed 0 so national-total checks still use the source values.

    Returns
    -------
    pd.DataFrame
        Copy with two new columns: ``reported`` (bool) and ``count`` (Int64).
    """
    result = practitioners.copy()
    block_total = result.groupby(["year", "region_key"])["count_raw"].transform("sum")
    result["reported"] = block_total.gt(0).to_numpy()
    result["count"] = result["count_raw"].mask(~result["reported"])
    flagged = result.loc[~result["reported"], ["region_key", "year"]].drop_duplicates()
    if len(flagged):
        log.warning("Treating as not reported (all categories printed as 0): %s",
                    ", ".join(flagged["region_key"] + " " + flagged["year"].astype(str)))
    return result


# --------------------------------------------------------------------------
# Table 9.18 - regulated hospitals
# --------------------------------------------------------------------------
def parse_hospitals(table: pd.DataFrame, crosswalk: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Parse raw Table 9.18 into regional and national long tables.

    The raw layout has two header rows: years (``2020 a``, ``2021 b`` ...) that
    each span three columns, then ``Total / Govern-ment / Private``.

    Returns
    -------
    (regional, national) : tuple of pd.DataFrame
        ``regional`` has ``year, sector, region_key, count``.
        ``national`` has ``year, sector, national_count`` from the
        "Total Number of Hospitals" row, used later to check regional sums.

    Raises
    ------
    SchemaError
        Header rows not found, unexpected sector labels, or unknown regions.
    """
    labels = normalise_labels(table.iloc[:, 0])
    header_rows = labels.index[labels == "Regions"]
    if len(header_rows) != 1:
        raise SchemaError("Table 9.18: could not find the 'Regions' header row.")
    year_row = header_rows[0]

    years = table.iloc[year_row, 1:].str.extract(r"^\s*(\d{4})")[0]
    years = pd.to_numeric(years, errors="coerce").ffill()
    sectors = normalise_labels(table.iloc[year_row + 1, 1:])
    if not set(sectors).issubset(HOSPITAL_SECTORS) or years.isna().any():
        raise SchemaError(f"Table 9.18: unexpected year/sector header: {sorted(set(sectors))}")
    columns = pd.MultiIndex.from_arrays([years.astype(int), sectors], names=["year", "sector"])

    body = table.iloc[year_row + 2:, 1:].copy()
    body.columns = columns
    body.index = labels.iloc[year_row + 2:].to_numpy()
    # Drop blank separator rows and note rows (no numbers at all).
    body = body[body.replace(r"^\s*$", "", regex=True).ne("").any(axis=1)]

    long = body.stack(["year", "sector"], future_stack=True).rename("count_text").reset_index()
    long = long.rename(columns={"level_0": "label"})
    long["count"] = to_count(long["count_text"], "hospital counts")

    is_national = long["label"].eq("Total Number of Hospitals")
    national = (long[is_national].rename(columns={"count": "national_count"})
                [["year", "sector", "national_count"]].reset_index(drop=True))
    regional = long[~is_national].copy()
    regional["region_key"] = _map_labels(regional["label"], crosswalk, "hospital_label")
    regional = regional[["year", "sector", "region_key", "count"]]
    if regional.duplicated(["year", "sector", "region_key"]).any():
        raise SchemaError("Table 9.18: duplicate year/sector/region rows.")
    log.info("Parsed Table 9.18: %d regional rows, %d national rows", len(regional), len(national))
    return _sort(regional, crosswalk, ["year", "sector"]), national


def _sort(frame: pd.DataFrame, crosswalk: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    """Sort by year, then category/sector in table order, then PSA region order."""
    rank = {name: i for i, name in enumerate(PRACTITIONER_CATEGORIES + HOSPITAL_SECTORS)}
    order = crosswalk.set_index("region_key")["sort_order"]
    second = keys[1]
    return (frame.assign(_second=frame[second].map(rank), _order=frame["region_key"].map(order))
                 .sort_values([keys[0], "_second", "_order"])
                 .drop(columns=["_second", "_order"]).reset_index(drop=True))


# --------------------------------------------------------------------------
# Before/after evidence and stage runner
# --------------------------------------------------------------------------
def cleaning_quality_report(inspections: list[dict], practitioners: pd.DataFrame,
                            hospitals: pd.DataFrame) -> pd.DataFrame:
    """Build a before-and-after table of data-quality measures.

    "Before" figures come from :mod:`src.inspections`; "after" figures are
    measured on the cleaned long tables.
    """
    before = {item["file"]: item for item in inspections}
    p_raw, h_raw = before["T9_14_raw.csv"], before["T9_18_raw.csv"]
    rows = [
        ("T9_14", "Empty cells (incl. layout padding)", p_raw["empty_cells"], int(practitioners["count_raw"].isna().sum())),
        ("T9_14", "Blank separator rows", p_raw["blank_rows"], 0),
        ("T9_14", "Numbers stored as text with ',' separators", p_raw["thousands_separator_cells"], 0),
        ("T9_14", "Duplicate year/category/region keys", "n/a", int(practitioners.duplicated(["year", "category", "region_key"]).sum())),
        ("T9_14", "Region-years printed as all-zero (treated as not reported)", "n/a", int((~practitioners["reported"]).sum() // len(PRACTITIONER_CATEGORIES))),
        ("T9_14", "Missing values in analysis column 'count'", "n/a", int(practitioners["count"].isna().sum())),
        ("T9_18", "Empty cells (incl. layout padding)", h_raw["empty_cells"], int(hospitals["count"].isna().sum())),
        ("T9_18", "Numbers stored as text with ',' separators", h_raw["thousands_separator_cells"], 0),
        ("T9_18", "Header cells with line breaks ('Govern-\\nment')", h_raw["line_break_cells"], 0),
        ("T9_18", "First-column labels with repeated spaces (incl. title)", h_raw["labels_with_double_spaces"], 0),
        ("T9_18", "Duplicate year/sector/region keys", "n/a", int(hospitals.duplicated(["year", "sector", "region_key"]).sum())),
        ("Both", "Distinct region naming schemes", 2, 1),
    ]
    return pd.DataFrame(rows, columns=["dataset", "quality_measure", "before_raw", "after_cleaning"])


def clean_raw_datasets(acquired: dict, inspections: list[dict], crosswalk: pd.DataFrame,
                       output_dir: Path) -> dict:
    """Run every cleaning step and write the tidy tables.

    Parameters
    ----------
    acquired : dict
        Output of ``acquisition.acquire``.
    inspections : list of dict
        Output of ``inspections.inspect_inputs`` (the "before" evidence).
    crosswalk : pd.DataFrame
        Output of :func:`load_crosswalk`.
    output_dir : Path
        Folder for ``practitioners_long.csv``, ``hospitals_long.csv``,
        ``hospitals_national.csv`` and ``cleaning_quality_report.csv``.

    Returns
    -------
    dict
        ``practitioners``, ``hospitals``, ``hospitals_national``, ``quality``.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    practitioners = parse_practitioners(acquired["T9_14_raw.csv"]["table"], crosswalk)
    practitioners = flag_unreported_blocks(practitioners)
    hospitals, national = parse_hospitals(acquired["T9_18_raw.csv"]["table"], crosswalk)
    quality = cleaning_quality_report(inspections, practitioners, hospitals)

    practitioners.to_csv(output_dir / "practitioners_long.csv", index=False, lineterminator="\n")
    hospitals.to_csv(output_dir / "hospitals_long.csv", index=False, lineterminator="\n")
    national.to_csv(output_dir / "hospitals_national.csv", index=False, lineterminator="\n")
    quality.to_csv(output_dir / "cleaning_quality_report.csv", index=False, lineterminator="\n")
    return {"practitioners": practitioners, "hospitals": hospitals,
            "hospitals_national": national, "quality": quality}

