"""Stage 2 - Inspection: describe raw tables before any cleaning.

These numbers are the "before" side of the before-and-after quality evidence
in ``outputs/reports/cleaning_quality_report.csv``.
"""

import pandas as pd


def inspect_table(table: pd.DataFrame, file_name: str) -> dict:
    """Summarise the structure and quality problems of one raw text table.

    Every count is computed on the whole table at once (vectorised); there is
    no row-by-row loop.

    Parameters
    ----------
    table : pd.DataFrame
        Raw table read with ``dtype=str`` and ``keep_default_na=False``.
    file_name : str
        Name used in the returned summary.

    Returns
    -------
    dict
        rows, columns, empty cells, blank separator rows, cells that use
        thousands separators, cells with line breaks, labels with repeated
        spaces, and a short preview.
    """
    # One long Series holding every cell, so string checks run once, vectorised.
    cells = pd.Series(table.to_numpy().ravel(), dtype="string")
    empty = table.to_numpy() == ""
    blank_row_mask = empty.all(axis=1)
    first_col = table.iloc[:, 0]
    return {
        "file": file_name,
        "rows": int(table.shape[0]),
        "columns": int(table.shape[1]),
        "empty_cells": int(empty.sum()),
        "blank_rows": int(blank_row_mask.sum()),
        "nonempty_rows": int((~blank_row_mask).sum()),
        "thousands_separator_cells": int(cells.str.fullmatch(r"\d{1,3}(,\d{3})+").sum()),
        "line_break_cells": int(cells.str.contains("\n", regex=False).sum()),
        "labels_with_double_spaces": int(first_col.str.contains(r"\S\s{2,}\S", regex=True).sum()),
        "preview": table.head(6).to_dict(orient="records"),
    }


def inspect_inputs(acquired: dict) -> list[dict]:
    """Run :func:`inspect_table` on every table returned by ``acquisition.acquire``."""
    return [inspect_table(item["table"], name) for name, item in acquired.items()]
