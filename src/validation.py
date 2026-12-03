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