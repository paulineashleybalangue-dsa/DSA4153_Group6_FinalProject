
from pathlib import Path
import textwrap

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def create_visualizations(
    practitioners,
    hospitals,
    practitioner_stats,
    hospital_stats,
    regional,
    summary,
    output_dir
):
    """Generate eight visualizations: four original and four additional."""

    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    # Remove stale PNGs so each workflow run leaves exactly eight figures.
    for old_png in out.glob("*.png"):
        old_png.unlink()

    created = []

    # ==========================================================
    # ORIGINAL VISUALIZATIONS
    # ==========================================================

    # 1. Medical practitioners by category over time - Line Graph
    fig, ax = plt.subplots(figsize=(11, 6.5))

    for category, group in practitioner_stats.groupby(
        "Medical Practitioners"
    ):
        group = group.sort_values("Year")
        ax.plot(
            group["Year"],
            group["Total"],
            marker="o",
            linewidth=2,
            label=category
        )

    ax.set_title("Medical Practitioners by Category Over Time")
    ax.set_xlabel("Year")
    ax.set_ylabel("Number of practitioners")
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(title="Practitioner category")
    fig.tight_layout()

    path = out / "practitioner_trends.png"
    fig.savefig(path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    created.append(path)

    # 2. Government vs. Private Hospitals - Line Graph
    fig, ax = plt.subplots(figsize=(10, 6))

    for kind, group in hospital_stats.groupby("Type"):
        group = group.sort_values("Year")
        ax.plot(
            group["Year"],
            group["Total"],
            marker="o",
            linewidth=2.2,
            label=kind
        )

    ax.set_title("Government vs. Private Hospitals (2020–2024)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Number of hospitals")
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(title="Hospital sector")
    fig.tight_layout()

    path = out / "hospital_sector_comparison.png"
    fig.savefig(path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    created.append(path)

    # 3. Regional Hospital Distribution - Horizontal Bar Graph
    latest_year = regional["Year"].max()

    latest = regional[regional["Year"] == latest_year]

    regional_pivot = latest.pivot_table(
        index="Region",
        columns="Type",
        values="Count",
        aggfunc="sum",
        fill_value=0
    )

    regional_pivot = regional_pivot.sort_values(
        "Government",
        ascending=True
    )

    fig, ax = plt.subplots(figsize=(11, 8))

    regional_pivot.plot(
        kind="barh",
        ax=ax,
        width=0.8
    )

    ax.set_title(
        f"Regional Distribution of Government and Private Hospitals ({latest_year})"
    )
    ax.set_xlabel("Number of hospitals")
    ax.set_ylabel("Region")
    ax.grid(True, axis="x", alpha=0.25)
    ax.legend(title="Hospital sector")
    fig.tight_layout()

    path = out / "regional_hospital_distribution.png"
    fig.savefig(path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    created.append(path)

    # 4. Hospital Sector Percentage Change - Bar Graph
    fig, ax = plt.subplots(figsize=(9, 6))

    bars = ax.bar(
        summary["Sector"],
        summary["Percent change"]
    )

    ax.bar_label(
        bars,
        fmt="%.2f%%",
        padding=3
    )

    ax.set_title("Hospital Sector Percentage Change (2020–2024)")
    ax.set_xlabel("Hospital sector")
    ax.set_ylabel("Percentage change (%)")
    ax.axhline(0, linewidth=0.8)
    ax.grid(True, axis="y", alpha=0.25)
    fig.tight_layout()

    path = out / "hospital_sector_change.png"
    fig.savefig(path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    created.append(path)

    # ==========================================================
    # ADDITIONAL VISUALIZATIONS FROM THE REFERENCE ZIP
    # ==========================================================

    # 5. Medical Practitioners by Category - Line Graph
    p = (
        practitioners.groupby(
            ["Year", "Medical Practitioners"],
            as_index=False
        )["Count"].sum()
    )

    fig, ax = plt.subplots(figsize=(11, 6.5))

    for category, group in p.groupby(
        "Medical Practitioners",
        sort=False
    ):
        group = group.sort_values("Year")

        ax.plot(
            group["Year"],
            group["Count"],
            marker="o",
            linewidth=2.2,
            markersize=5,
            label=category
        )

    ax.set_title(
        "Government Medical Practitioners by Category (2013–2023)",
        pad=14
    )
    ax.set_xlabel("Year")
    ax.set_ylabel("Number of practitioners")
    ax.set_xticks(sorted(p["Year"].unique()))
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(
        title="Practitioner category",
        ncol=2,
        frameon=False
    )
    fig.tight_layout()

    path = out / "medical_practitioners_line_2013_2023.png"
    fig.savefig(path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    created.append(path)

    # 6. Practitioner Regional Heatmap
    region_year = (
        practitioners.groupby(
            ["Region", "Year"],
            as_index=False
        )["Count"].sum()
    )

    region_pivot = region_year.pivot(
        index="Region",
        columns="Year",
        values="Count"
    )

    region_pivot = region_pivot.reindex(
        columns=sorted(region_pivot.columns)
    ).fillna(0)

    region_matrix = region_pivot.to_numpy(dtype=float)

    fig_height = max(
        8.0,
        len(region_pivot.index) * 0.48
    )

    fig, ax = plt.subplots(figsize=(13, fig_height))

    image = ax.imshow(
        region_matrix,
        aspect="auto",
        cmap="YlGnBu",
        interpolation="nearest"
    )

    year_labels = [
        str(int(year))
        for year in region_pivot.columns
    ]

    ax.set_xticks(np.arange(len(year_labels)))
    ax.set_xticklabels(year_labels, fontsize=8)

    wrapped_regions = [
        "\n".join(textwrap.wrap(str(region), width=28))
        for region in region_pivot.index
    ]

    ax.set_yticks(np.arange(len(wrapped_regions)))
    ax.set_yticklabels(wrapped_regions, fontsize=8)

    ax.set_title(
        "Government Medical Practitioners by Region and Year (2013–2023)",
        pad=16
    )
    ax.set_xlabel("Year")
    ax.set_ylabel("Region")

    max_value = np.nanmax(region_matrix)

    for row in range(region_matrix.shape[0]):
        for col in range(region_matrix.shape[1]):
            value = int(region_matrix[row, col])

            ax.text(
                col,
                row,
                f"{value:,}",
                ha="center",
                va="center",
                fontsize=6.2,
                color=(
                    "black"
                    if region_matrix[row, col] < max_value * 0.58
                    else "white"
                )
            )

    colorbar = fig.colorbar(image, ax=ax, pad=0.02)
    colorbar.set_label("Combined number of practitioners")

    ax.set_xticks(
        np.arange(-0.5, len(year_labels), 1),
        minor=True
    )
    ax.set_yticks(
        np.arange(-0.5, len(wrapped_regions), 1),
        minor=True
    )

    ax.grid(
        which="minor",
        color="white",
        linestyle="-",
        linewidth=0.6
    )

    ax.tick_params(which="minor", bottom=False, left=False)

    fig.tight_layout()

    path = out / "practitioners_regional_year_heatmap.png"
    fig.savefig(path, dpi=240, bbox_inches="tight")
    plt.close(fig)
    created.append(path)

    # Restrict hospital comparisons to Government and Private.
    sector = hospitals[
        hospitals["Type"].isin(["Government", "Private"])
    ].copy()

    years = sorted(
        int(year)
        for year in sector["Year"].unique()
    )

    regions = list(
        dict.fromkeys(sector["Region"].tolist())
    )

    # 7. Government vs. Private Hospitals - Grouped Bar Graph
    annual = (
        sector.groupby(["Year", "Type"])["Count"]
        .sum()
        .unstack("Type")
        .reindex(
            index=years,
            columns=["Government", "Private"]
        )
        .fillna(0)
    )

    fig, ax = plt.subplots(figsize=(10.5, 6.5))

    x = np.arange(len(annual.index))
    width = 0.36

    bars_gov = ax.bar(
        x - width / 2,
        annual["Government"],
        width,
        label="Government"
    )

    bars_pri = ax.bar(
        x + width / 2,
        annual["Private"],
        width,
        label="Private"
    )

    ax.bar_label(
        bars_gov,
        padding=3,
        fontsize=8,
        fmt="%.0f"
    )

    ax.bar_label(
        bars_pri,
        padding=3,
        fontsize=8,
        fmt="%.0f"
    )

    ax.set_title(
        "Regulated Hospitals by Sector (2020–2024)",
        pad=14
    )
    ax.set_xlabel("Year")
    ax.set_ylabel("Number of regulated hospitals")
    ax.set_xticks(
        x,
        [str(year) for year in annual.index]
    )
    ax.set_ylim(
        0,
        max(annual.max()) * 1.16
    )
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend(
        title="Hospital sector",
        frameon=False
    )

    fig.tight_layout()

    path = out / "hospitals_grouped_bar_by_year_and_sector.png"
    fig.savefig(path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    created.append(path)

    # 8. Hospital Regional Heatmap
    pivot = sector.pivot_table(
        index="Region",
        columns=["Year", "Type"],
        values="Count",
        aggfunc="sum",
        fill_value=0
    )

    ordered_columns = [
        (year, kind)
        for year in years
        for kind in ["Government", "Private"]
        if (year, kind) in pivot.columns
    ]

    pivot = pivot.reindex(
        index=regions,
        columns=pd.MultiIndex.from_tuples(ordered_columns)
    ).fillna(0)

    matrix = pivot.to_numpy(dtype=float)

    fig_height = max(
        8.5,
        len(pivot.index) * 0.48
    )

    fig, ax = plt.subplots(figsize=(15, fig_height))

    image = ax.imshow(
        matrix,
        aspect="auto",
        cmap="YlOrRd",
        interpolation="nearest"
    )

    column_labels = [
        f"{year}\n{'Govt' if kind == 'Government' else 'Private'}"
        for year, kind in ordered_columns
    ]

    ax.set_xticks(np.arange(len(column_labels)))
    ax.set_xticklabels(column_labels, fontsize=8)

    wrapped_regions = [
        "\n".join(textwrap.wrap(str(region), width=28))
        for region in pivot.index
    ]

    ax.set_yticks(np.arange(len(wrapped_regions)))
    ax.set_yticklabels(wrapped_regions, fontsize=8)

    ax.set_title(
        "Regulated Hospitals by Region, Year, and Sector (2020–2024)",
        pad=18
    )
    ax.set_xlabel("Year and hospital sector")
    ax.set_ylabel("Region")

    max_value = np.nanmax(matrix)

    for row in range(matrix.shape[0]):
        for col in range(matrix.shape[1]):
            value = int(matrix[row, col])

            ax.text(
                col,
                row,
                f"{value:,}",
                ha="center",
                va="center",
                fontsize=6.5,
                color=(
                    "black"
                    if matrix[row, col] < max_value * 0.58
                    else "white"
                )
            )

    colorbar = fig.colorbar(image, ax=ax, pad=0.02)
    colorbar.set_label("Number of regulated hospitals")

    ax.set_xticks(
        np.arange(-0.5, len(column_labels), 1),
        minor=True
    )
    ax.set_yticks(
        np.arange(-0.5, len(wrapped_regions), 1),
        minor=True
    )

    ax.grid(
        which="minor",
        color="white",
        linestyle="-",
        linewidth=0.6
    )

    ax.tick_params(which="minor", bottom=False, left=False)

    fig.tight_layout()

    path = out / "hospitals_regional_year_sector_heatmap.png"
    fig.savefig(path, dpi=240, bbox_inches="tight")
    plt.close(fig)
    created.append(path)

    return [str(path) for path in created]
