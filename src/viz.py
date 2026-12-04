from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

def create_visualizations(practitioners, hospitals, regional, summary, output_dir):
    """Generate and save project visualizations."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 1. Medical practitioners by category over time
    plt.figure(figsize=(10, 6))

    for category, group in practitioners.groupby("Medical Practitioners"):
        group = group.sort_values("Year")
        plt.plot(
            group["Year"],
            group["Total"],
            marker="o",
            label=category
        )

    plt.title("Medical Practitioners by Category Over Time")
    plt.xlabel("Year")
    plt.ylabel("Number of Practitioners")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / "practitioner_trends.png", dpi=300)
    plt.close()

    # 2. Government vs. Private Hospitals
    plt.figure(figsize=(10, 6))

    for sector, group in hospitals.groupby("Type"):
        group = group.sort_values("Year")
        plt.plot(
            group["Year"],
            group["Total"],
            marker="o",
            label=sector
        )

    plt.title("Government vs. Private Hospitals Over Time")
    plt.xlabel("Year")
    plt.ylabel("Number of Hospitals")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / "hospital_sector_comparison.png", dpi=300)
    plt.close()

    # 3. Regional Hospital Distribution
    latest_year = regional["Year"].max()
    latest = regional[regional["Year"] == latest_year]

    pivot = latest.pivot(
        index="Region",
        columns="Type",
        values="Count"
    ).fillna(0)

    pivot = pivot.sort_values(
        by="Government",
        ascending=True
    )

    pivot[["Government", "Private"]].plot(
        kind="barh",
        figsize=(11, 8)
    )

    plt.title(f"Regional Hospital Distribution ({latest_year})")
    plt.xlabel("Number of Hospitals")
    plt.ylabel("Region")
    plt.legend(title="Hospital Sector")
    plt.tight_layout()
    plt.savefig(output_dir / "regional_hospital_distribution.png", dpi=300)
    plt.close()

    # 4. Hospital Sector Percentage Change
    plt.figure(figsize=(8, 5))
    plt.bar(summary["Sector"], summary["Percent change"])

    plt.title("Hospital Sector Change (2020–2024)")
    plt.xlabel("Hospital Sector")
    plt.ylabel("Percentage Change (%)")
    plt.axhline(0, linewidth=0.8)
    plt.tight_layout()
    plt.savefig(output_dir / "hospital_sector_change.png", dpi=300)
    plt.close()

    return [
        output_dir / "practitioner_trends.png",
        output_dir / "hospital_sector_comparison.png",
        output_dir / "regional_hospital_distribution.png",
        output_dir / "hospital_sector_change.png"
    ]
