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