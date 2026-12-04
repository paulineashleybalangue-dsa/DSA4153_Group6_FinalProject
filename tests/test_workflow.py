
from pathlib import Path
import subprocess
import sys

import pandas as pd
from src.viz import create_visualizations


def test_visualization_outputs(tmp_path):
    """Check that all eight visualizations are generated."""

    practitioners = pd.DataFrame({
        "Year": [2020, 2021, 2020, 2021],
        "Medical Practitioners": ["Doctors", "Doctors", "Nurses", "Nurses"],
        "Region": ["NCR", "NCR", "CAR", "CAR"],
        "Count": [100, 120, 200, 230],
    })

    hospitals = pd.DataFrame({
        "Year": [2020, 2021, 2020, 2021, 2020, 2021, 2020, 2021],
        "Type": [
            "Government", "Government", "Government", "Government",
            "Private", "Private", "Private", "Private",
        ],
        "Region": ["NCR", "NCR", "CAR", "CAR"] * 2,
        "Count": [50, 55, 30, 35, 20, 25, 10, 15],
    })

    practitioner_stats = pd.DataFrame({
        "Year": [2020, 2021, 2020, 2021],
        "Medical Practitioners": ["Doctors", "Doctors", "Nurses", "Nurses"],
        "Total": [100, 120, 200, 230],
    })

    hospital_stats = pd.DataFrame({
        "Year": [2020, 2021, 2020, 2021],
        "Type": ["Government", "Government", "Private", "Private"],
        "Total": [50, 55, 30, 35],
    })

    regional = pd.DataFrame({
        "Year": [2021, 2021, 2021, 2021],
        "Type": ["Government", "Private", "Government", "Private"],
        "Region": ["NCR", "NCR", "CAR", "CAR"],
        "Count": [10, 8, 5, 4],
    })

    summary = pd.DataFrame({
        "Sector": ["Government", "Private"],
        "Percent change": [10.0, 16.67],
    })

    files = create_visualizations(
        practitioners,
        hospitals,
        practitioner_stats,
        hospital_stats,
        regional,
        summary,
        tmp_path,
    )

    expected_files = {
        "practitioner_trends.png",
        "hospital_sector_comparison.png",
        "regional_hospital_distribution.png",
        "hospital_sector_change.png",
        "medical_practitioners_line_2013_2023.png",
        "practitioners_regional_year_heatmap.png",
        "hospitals_grouped_bar_by_year_and_sector.png",
        "hospitals_regional_year_sector_heatmap.png",
    }

    generated_files = {Path(file).name for file in files}

    assert generated_files == expected_files
    assert len(files) == 8

    for file in files:
        assert Path(file).exists()
        assert Path(file).stat().st_size > 0


def test_complete_workflow():
    """Check that the entire project workflow runs successfully."""

    root = Path(__file__).resolve().parents[1]

    result = subprocess.run(
        [sys.executable, str(root / "main.py")],
        cwd=root,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stdout + result.stderr
    assert "Validation status: PASS" in result.stdout
    assert "WORKFLOW COMPLETED SUCCESSFULLY" in result.stdout
