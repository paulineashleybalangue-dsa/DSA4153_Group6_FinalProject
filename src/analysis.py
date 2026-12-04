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
      # Overall change across the observed series, not a causal COVID effect.
    summary = []
    for kind, g in hs.groupby("Type"):
        g = g.sort_values("Year")
        summary.append({"Sector":kind,"First year":int(g.iloc[0].Year),"First year count":int(g.iloc[0].Total),
                        "Last year":int(g.iloc[-1].Year),"Last year count":int(g.iloc[-1].Total),
                        "Absolute change":int(g.iloc[-1].Total-g.iloc[0].Total),
                        "Percent change":round((g.iloc[-1].Total/g.iloc[0].Total-1)*100,2)})
    pd.DataFrame(summary).to_csv(output_dir / "hospital_sector_change_2020_2024.csv", index=False)
    return p, hs, regional

