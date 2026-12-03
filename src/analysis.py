from pathlib import Path
import pandas as pd

def run_analysis(practitioners, hospitals, output_dir):
    output_dir = Path(output_dir); output_dir.mkdir(parents=True, exist_ok=True)
    p = practitioners.groupby(["Year","Medical Practitioners"], as_index=False).agg(
        Total=("Count","sum"), Regional_Mean=("Count","mean"), Regional_Median=("Count","median"))
    p.to_csv(output_dir / "practitioner_year_category_statistics.csv", index=False)
    h = hospitals[hospitals.Type.isin(["Government","Private"])]
    hs = h.groupby(["Year","Type"], as_index=False).agg(Total=("Count","sum"))
    hs.to_csv(output_dir / "hospital_sector_annual_statistics.csv", index=False)
    regional = h.groupby(["Year","Type","Region"], as_index=False)["Count"].sum()
    regional.to_csv(output_dir / "hospital_regional_statistics.csv", index=False)
