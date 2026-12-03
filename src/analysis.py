from pathlib import Path
import pandas as pd

def run_analysis(practitioners, hospitals, output_dir):
    output_dir = Path(output_dir); output_dir.mkdir(parents=True, exist_ok=True)
    p = practitioners.groupby(["Year","Medical Practitioners"], as_index=False).agg(
        Total=("Count","sum"), Regional_Mean=("Count","mean"), Regional_Median=("Count","median"))
    p.to_csv(output_dir / "practitioner_year_category_statistics.csv", index=False)