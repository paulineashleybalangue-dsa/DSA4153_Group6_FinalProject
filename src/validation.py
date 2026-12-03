from pathlib import Path
import pandas as pd

def validate(practitioners, hospitals, cleaned_dir, report_dir):
    report_dir = Path(report_dir); report_dir.mkdir(parents=True, exist_ok=True)
    issues = []
    # Structural checks
    for name, df, expected in [
        ("practitioners", practitioners, 17),
        ("hospitals", hospitals, 17)
    ]:
        if df.isna().any().any():
            issues.append(f"{name}: missing values found")
        if df["Region"].nunique() != expected:
            issues.append(f"{name}: expected {expected} regions, found {df['Region'].nunique()}")
        if (df["Count"] < 0).any():
            issues.append(f"{name}: negative counts found")
    if set(practitioners["Year"].unique()) != set(range(2013, 2024)):
        issues.append("Practitioner year coverage differs from 2013-2023.")
    if set(hospitals["Year"].unique()) != set(range(2020, 2025)):
        issues.append("Hospital year coverage differs from 2020-2024.")

           # Regional totals vs national totals in practitioner source.
    pcheck = practitioners.groupby(["Year","Medical Practitioners"]).agg(
        Regional_Sum=("Count","sum"), National_Total=("National Total","first")).reset_index()
    pcheck["Matches"] = pcheck["Regional_Sum"] == pcheck["National_Total"]
    for _, r in pcheck.loc[~pcheck.Matches].iterrows():
        issues.append(f"Practitioner total mismatch: {r['Year']} {r['Medical Practitioners']}")
    # Government + private must equal total by year and region.
    wide = hospitals.pivot_table(index=["Year","Region"], columns="Type", values="Count", aggfunc="first").reset_index()
    wide["Matches"] = wide["Total"] == wide["Government"] + wide["Private"]
    for _, r in wide.loc[~wide.Matches].iterrows():
        issues.append(f"Hospital type mismatch: {r['Year']} {r['Region']}")
        