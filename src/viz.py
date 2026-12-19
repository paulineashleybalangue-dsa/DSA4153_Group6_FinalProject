"""Stage 7 - Visualization: reusable Matplotlib/Seaborn chart functions.

Six general functions draw every figure:

* :func:`line_chart`      - values over time, one line per group
* :func:`bar_chart`       - one series of vertical bars
* :func:`grouped_bar`     - grouped vertical bars (e.g. sector by year)
* :func:`heatmap`         - region x year grid with annotated cells
* :func:`ranked_barh`     - horizontal bars, sorted, optional colour group
* :func:`paired_barh`     - two bars per row (e.g. government vs private)

:func:`create_figures` calls them with the analysis tables. Each function
takes its data, labels and output path as parameters and returns the saved
path, so the same code produces every chart and the tests can call it with
small inputs.

Colours follow one fixed categorical order (never cycled) so the same group
always has the same colour across figures.
"""

from pathlib import Path

import matplotlib
import matplotlib.patches
import matplotlib.ticker

matplotlib.use("Agg")   # draw to files; no display needed

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

from src.log_utils import get_logger  # noqa: E402

log = get_logger("viz")

PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
TEXT = "#191919"
MUTED = "#666666"
GRID = "#e6e6e6"

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 200, "font.size": 10, "axes.titlesize": 13,
    "axes.titleweight": "bold", "axes.labelcolor": TEXT, "text.color": TEXT,
    "axes.edgecolor": "#bbbbbb", "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False,
})


def colour_map(groups: list) -> dict:
    """Assign palette colours to groups in the order given (fixed, not cycled)."""
    if len(groups) > len(PALETTE):
        raise ValueError(f"At most {len(PALETTE)} groups can be coloured; got {len(groups)}.")
    return dict(zip(groups, PALETTE))


def _save(fig: plt.Figure, path: Path, note: str | None = None) -> Path:
    """Add an optional source note, save the figure as PNG, close it, and return the path."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if note:
        fig.text(0.01, 0.005, note, fontsize=7.5, color=MUTED, ha="left", va="bottom")
    fig.tight_layout(rect=(0, 0.03 if note else 0, 1, 1))
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    log.info("Saved figure %s", path.name)
    return path


def _require(data: pd.DataFrame, columns: list) -> None:
    """Raise ValueError if ``data`` is empty or lacks a needed column."""
    if data.empty:
        raise ValueError("Cannot plot an empty table.")
    missing = [c for c in columns if c not in data.columns]
    if missing:
        raise ValueError(f"Missing columns for plot: {missing}")


def line_chart(data: pd.DataFrame, x: str, y: str, group: str, title: str, ylabel: str,
               path: Path, group_order: list | None = None, highlight: str | None = None,
               shade: tuple | None = None, shade_label: str = "", note: str | None = None,
               ylim_zero: bool = True, y_format: str = "{:,.0f}", legend_loc: str = "upper left") -> Path:
    """Draw one line per group and label each line at its right end.

    Parameters
    ----------
    data : pd.DataFrame
        Long table with columns ``x``, ``y`` and ``group``.
    highlight : str, optional
        Boolean column; True rows get a hollow ring marker (e.g. flagged changes).
    shade : (start, end), optional
        x-range to shade, e.g. a period with a known reporting break.
    """
    _require(data, [x, y, group] + ([highlight] if highlight else []))
    order = group_order or list(dict.fromkeys(data[group]))
    colours = colour_map(order)
    fig, ax = plt.subplots(figsize=(10, 5.8))
    if shade:
        ax.axvspan(*shade, color="#f2f2f2", zorder=0)
        ax.text(np.mean(shade), 0.02, shade_label, transform=ax.get_xaxis_transform(),
                ha="center", va="bottom", fontsize=8.5, color=MUTED)
    for name in order:
        part = data[data[group] == name].sort_values(x)
        ax.plot(part[x], part[y], color=colours[name], linewidth=2, marker="o", markersize=5, label=name)
        if highlight:
            flagged = part[part[highlight]]
            ax.scatter(flagged[x], flagged[y], s=130, facecolors="none", edgecolors=TEXT, linewidths=1.2, zorder=5)
        last = part.iloc[-1]
        ax.annotate(f"{name}", (last[x], last[y]), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=9, color=TEXT)
    if highlight:
        ax.scatter([], [], s=130, facecolors="none", edgecolors=TEXT, label="Change > 50% vs prior year")
    ax.set_title(title, loc="left")
    ax.set_xlabel(x.replace("_", " ").capitalize())
    ax.set_ylabel(ylabel)
    ax.set_xticks(sorted(data[x].unique()))
    if ylim_zero:
        ax.set_ylim(bottom=0)
    ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter(y_format.replace("{:", "{x:")))
    ax.grid(axis="y", color=GRID)
    ax.legend(frameon=False, loc=legend_loc, fontsize=8.5)
    ax.margins(x=0.08)
    return _save(fig, path, note)


def bar_chart(data: pd.DataFrame, x: str, y: str, title: str, xlabel: str, ylabel: str,
              path: Path, note: str | None = None) -> Path:
    """Draw one series of vertical bars with a value label on each bar."""
    _require(data, [x, y])
    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(data[x], data[y], color=PALETTE[0], width=0.65)
    ax.bar_label(bars, fmt="{:,.0f}", padding=2, fontsize=8.5, color=TEXT)
    ax.set_title(title, loc="left")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", color=GRID)
    ax.set_axisbelow(True)
    ax.set_ylim(0, data[y].max() * 1.15 + 1)
    return _save(fig, path, note)


def grouped_bar(data: pd.DataFrame, x: str, y: str, group: str, title: str, ylabel: str,
                path: Path, group_order: list | None = None, note: str | None = None) -> Path:
    """Draw grouped vertical bars with value labels on top of each bar."""
    _require(data, [x, y, group])
    order = group_order or list(dict.fromkeys(data[group]))
    colours = colour_map(order)
    table = data.pivot_table(index=x, columns=group, values=y, aggfunc="sum").reindex(columns=order)
    positions = np.arange(len(table.index))
    width = 0.8 / len(order)
    fig, ax = plt.subplots(figsize=(10, 5.8))
    for i, name in enumerate(order):
        offset = (i - (len(order) - 1) / 2) * width
        bars = ax.bar(positions + offset, table[name], width * 0.92, color=colours[name], label=name)
        ax.bar_label(bars, fmt="{:,.0f}", padding=2, fontsize=8, color=TEXT)
    ax.set_xticks(positions, [str(v) for v in table.index])
    ax.set_title(title, loc="left")
    ax.set_xlabel(x.replace("_", " ").capitalize())
    ax.set_ylabel(ylabel)
    ax.set_ylim(0, np.nanmax(table.to_numpy()) * 1.15)
    ax.grid(axis="y", color=GRID)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, ncols=len(order), loc="upper left")
    return _save(fig, path, note)


def heatmap(matrix: pd.DataFrame, title: str, colorbar_label: str, path: Path,
            fmt: str = ",.0f", cmap: str = "Blues", note: str | None = None,
            missing_label: str = "n/r") -> Path:
    """Draw an annotated heatmap. ``NaN`` cells are drawn grey and labelled ``missing_label``."""
    if matrix.empty:
        raise ValueError("Cannot plot an empty matrix.")
    height = max(5.5, 0.38 * len(matrix.index) + 1.5)
    fig, ax = plt.subplots(figsize=(11, height))
    ax.set_facecolor("#d9d9d9")
    sns.heatmap(matrix.astype(float), annot=True, fmt=fmt, cmap=cmap, linewidths=0.6, linecolor="white",
                cbar_kws={"label": colorbar_label}, annot_kws={"fontsize": 7.5}, ax=ax)
    # seaborn leaves NaN cells blank, so label them explicitly.
    rows, cols = np.nonzero(matrix.isna().to_numpy())
    for r, c in zip(rows, cols):
        ax.text(c + 0.5, r + 0.5, missing_label, ha="center", va="center", fontsize=7.5, color=TEXT)
    ax.set_title(title, loc="left")
    ax.set_xlabel(matrix.columns.name or "")
    ax.set_ylabel(matrix.index.name or "")
    ax.tick_params(axis="both", length=0)
    return _save(fig, path, note)


def ranked_barh(data: pd.DataFrame, label: str, value: str, title: str, xlabel: str, path: Path,
                colour_by: str | None = None, colour_order: list | None = None,
                reference: float | None = None, reference_label: str = "", fmt: str = "{:,.1f}",
                note: str | None = None) -> Path:
    """Draw sorted horizontal bars (largest at top), optionally coloured by a group column."""
    _require(data, [label, value] + ([colour_by] if colour_by else []))
    ordered = data.sort_values(value, ascending=True)
    if colour_by:
        groups = colour_order or list(dict.fromkeys(data[colour_by]))
        colours = colour_map(groups)
        bar_colours = ordered[colour_by].map(colours)
    else:
        groups, colours, bar_colours = [], {}, PALETTE[0]
    fig, ax = plt.subplots(figsize=(10, max(5, 0.36 * len(ordered) + 1.2)))
    bars = ax.barh(ordered[label], ordered[value], color=bar_colours, height=0.72)
    ax.bar_label(bars, labels=[fmt.format(v) for v in ordered[value]], padding=3, fontsize=8, color=TEXT)
    if reference is not None:
        ax.axvline(reference, color=TEXT, linestyle="--", linewidth=1)
        ax.text(reference, 1.0, f" {reference_label}", transform=ax.get_xaxis_transform(),
                fontsize=8.5, color=TEXT, va="bottom")
    if groups:
        handles = [matplotlib.patches.Patch(color=colours[name], label=name) for name in groups]
        ax.legend(handles=handles, frameon=False, loc="lower right",
                  title=colour_by.replace("_", " ").capitalize())
    ax.set_title(title, loc="left", pad=16)
    ax.set_xlabel(xlabel)
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    ax.set_xlim(0, ordered[value].max() * 1.12)
    return _save(fig, path, note)


def paired_barh(data: pd.DataFrame, label: str, columns: list, names: list, title: str,
                xlabel: str, path: Path, note: str | None = None) -> Path:
    """Draw two (or more) bars per row, e.g. government vs private hospitals per region."""
    _require(data, [label] + columns)
    colours = colour_map(names)
    ordered = data.iloc[::-1]
    positions = np.arange(len(ordered))
    height = 0.8 / len(columns)
    fig, ax = plt.subplots(figsize=(10, max(5, 0.42 * len(ordered) + 1.2)))
    for i, (column, name) in enumerate(zip(columns, names)):
        offset = ((len(columns) - 1) / 2 - i) * height
        bars = ax.barh(positions + offset, ordered[column], height * 0.9, color=colours[name], label=name)
        ax.bar_label(bars, fmt="{:,.0f}", padding=2, fontsize=7.5, color=TEXT)
    ax.set_yticks(positions, ordered[label])
    ax.set_title(title, loc="left")
    ax.set_xlabel(xlabel)
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="lower right")
    return _save(fig, path, note)


SOURCE = "Source: PSA Philippine Statistical Yearbook, Tables 9.14 and 9.18 (DOH data). Group 6 analysis."


def create_figures(results: dict, cleaned: dict, integrated: dict, crosswalk: pd.DataFrame,
                   output_dir: Path) -> list[Path]:
    """Draw the seven project figures from the analysis tables.

    Old PNG files in ``output_dir`` are removed first, so the folder always
    matches the current run.

    Returns
    -------
    list of Path
        Saved figure paths, in figure-number order.
    """
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()
    names = crosswalk.set_index("region_key")["region_name"]
    region_order = crosswalk["region_name"].tolist()
    figures = []

    # Fig 1 (Q1) - national trend by category, flagged jumps ringed.
    trend = results["q1_national_trend"]
    figures.append(line_chart(
        trend, "year", "national_total", "category",
        "Fig 1. Government medical practitioners, Philippines, 2013-2023",
        "Practitioners (persons)", out / "fig01_q1_national_practitioner_trend.png",
        highlight="large_change_flag", shade=(2018.5, 2020.5),
        shade_label="Reporting break: many regional\nseries jump in 2019-2020", note=SOURCE))

    # Fig 2 (Q1) - number of flagged region-level changes per year.
    flags = results["q1_anomalies_per_year"]
    figures.append(bar_chart(
        flags.assign(year=flags["year"].astype(str)), "year", "flagged_changes",
        "Fig 2. Region-category series that changed by more than 50% from the prior year",
        "Year", "Flagged series (out of 68)", out / "fig02_q1_flagged_changes_per_year.png",
        note=SOURCE + "  68 series = 17 regions x 4 categories."))

    # Fig 3 (Q2) - all practitioners by region and year.
    p = cleaned["practitioners"]
    totals = p.groupby(["region_key", "year"])["count"].sum(min_count=4).unstack("year")
    totals.index = totals.index.map(names)
    totals = totals.reindex(region_order)
    totals.index.name, totals.columns.name = "Region", "Year"
    figures.append(heatmap(
        totals, "Fig 3. Government medical practitioners by region and year (all four categories)",
        "Practitioners (persons)", out / "fig03_q2_regional_practitioner_heatmap.png",
        note=SOURCE + "  n/r = not reported (Caraga 2013 printed as 0 for all categories)."))

    # Fig 4 (Q2) - Gini concentration across regions.
    gini = results["q2_concentration_gini"].melt(id_vars="year", var_name="category", value_name="gini")
    figures.append(line_chart(
        gini, "year", "gini", "category",
        "Fig 4. How unevenly practitioners are spread across the 17 regions (Gini coefficient)",
        "Gini coefficient (0 = equal counts in every region)",
        out / "fig04_q2_concentration_gini.png", shade=(2018.5, 2020.5),
        shade_label="Reporting break", y_format="{:.2f}", legend_loc="lower left",
        note=SOURCE + "  Counts are not adjusted for population."))

    # Fig 5 (Q2, integrated) - workforce per government hospital.
    ratio = results["q2_workforce_per_gov_hospital"]
    latest = integrated["integrated"]["year"].max()
    matched = integrated["integrated"][integrated["integrated"]["year"] == latest]
    national = matched["total_practitioners"].sum() / matched["hospitals_government"].sum()
    figures.append(ranked_barh(
        ratio, "region_name", "practitioners_per_gov_hospital",
        f"Fig 5. Government practitioners per government hospital, {latest}",
        "Practitioners per government hospital (persons / hospital)",
        out / "fig05_q2_workforce_per_gov_hospital.png",
        colour_by="island_group", colour_order=["Luzon", "Visayas", "Mindanao"],
        reference=national, reference_label=f"Philippines: {national:,.1f}",
        note=SOURCE + "  Joined on (year, region). Practitioners include non-hospital staff (e.g. RHUs)."))

    # Fig 6 (Q3) - hospitals by sector and year.
    sector = cleaned["hospitals"]
    sector = sector[sector["sector"] != "Total"].groupby(["year", "sector"], as_index=False)["count"].sum()
    figures.append(grouped_bar(
        sector, "year", "count", "sector", "Fig 6. Regulated hospitals by ownership, Philippines, 2020-2024",
        "Hospitals", out / "fig06_q3_hospitals_by_sector.png",
        group_order=["Government", "Private"], note=SOURCE))

    # Fig 7 (Q3) - regional government vs private hospitals in the last year.
    last_year = int(cleaned["hospitals"]["year"].max())
    change = results["q3_hospital_regional_change"]
    figures.append(paired_barh(
        change, "region_name", [f"government_{last_year}", f"private_{last_year}"], ["Government", "Private"],
        f"Fig 7. Regulated hospitals by region and ownership, {last_year}", "Hospitals",
        out / "fig07_q3_regional_hospitals_by_sector.png", note=SOURCE))
    return figures

