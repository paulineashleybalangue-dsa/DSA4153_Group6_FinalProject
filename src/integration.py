from pathlib import Path
import pandas as pd

def integrate(practitioners, hospitals, output_dir):
    """Create a combined project index without joining unlike measures."""
    output_dir = Path(output_dir); output_dir.mkdir(parents=True, exist_ok=True)
    p = practitioners.groupby(["Year","Medical Practitioners"], as_index=False)["Count"].sum()
    p = p.rename(columns={"Count":"Government Practitioners"})
    h = hospitals[hospitals.Type.isin(["Government","Private"])].groupby(
        ["Year","Type"], as_index=False)["Count"].sum()
    h = h.pivot(index="Year", columns="Type", values="Count").reset_index()
    h.columns.name = None
    h = h.rename(columns={"Government":"Government Hospitals","Private":"Private Hospitals"})
    # Separate files preserve different coverage and units.
    p.to_csv(output_dir / "practitioner_annual_summary.csv", index=False)
    h.to_csv(output_dir / "hospital_annual_summary.csv", index=False)
    pd.DataFrame([
        {"Dataset":"T9_14","Measure":"Government medical practitioners","Start year":2013,"End year":2023,"Unit":"Persons/count"},
        {"Dataset":"T9_18","Measure":"Regulated hospitals by ownership type","Start year":2020,"End year":2024,"Unit":"Hospitals/count"}
    ]).to_csv(output_dir / "integrated_data_catalog.csv", index=False)
    return p, h