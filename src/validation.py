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

    # Compare parsed raw results with cleaned reference files, without replacing raw values.
    cleaned_dir = Path(cleaned_dir)
    ref_h = pd.read_csv(cleaned_dir / "T9_18_cleaned.csv")
    ref_p = pd.read_csv(cleaned_dir / "T9_14_cleaned.csv")
    h_map = {
        "BARMM":"BARMM", "Cordillera Administrative Region":"Cordillera Administrative Region",
        "MIMAROPA Region":"MIMAROPA Region", "NCR - National Capital Region":"NCR - National Capital Region",
        "Region I - Ilocos Region":"Region I - Ilocos Region", "Region II - Cagayan Valley":"Region II - Cagayan Valley",
        "Region III - Central Luzon":"Region III - Central Luzon", "Region IV-A CALABARZON":"Region IV-A  CALABARZON",
        "Region IX - Zamboanga Peninsula":"Region IX - Zamboanga Peninsula", "Region V - Bicol Region":"Region V - Bicol Region",
        "Region VI - Western Visayas":"Region VI - Western Visayas", "Region VII - Central Visayas":"Region VII - Central Visayas",
        "Region VIII - Eastern Visayas":"Region VIII - Eastern Visayas", "Region X - Northern Mindanao":"Region X - Northern Mindanao",
        "Region XI - Davao Region":"Region XI - Davao Region", "Region XII - SOCCSKSARGEN":"Region XII - SOCCSKSARGEN",
        "Region XIII - Caraga":"Region XIII - Caraga"
    }
    mismatch_count = 0
    for _, r in hospitals.iterrows():
        col = h_map[r.Region]
        match = ref_h[(ref_h.Year == r.Year) & (ref_h.Type == r.Type)]
        if len(match) and int(match.iloc[0][col]) != int(r.Count):
            mismatch_count += 1
    # Practitioner cleaned file uses abbreviated region names; compare using fixed positional mapping.
    p_ref_cols = ["NCR a","CAR","I b","II b","III b","IV-A","MIMA-ROPA","V b","VI","VII","VIII b","IX b","X","XI","XII b","Caraga","BARMM"]
    for _, r in practitioners.iterrows():
        match = ref_p[(ref_p.Year == r.Year) & (ref_p["Medical Practitioners"] == r["Medical Practitioners"])]
        if len(match):
            col = p_ref_cols[["NCR","CAR","Region I","Region II","Region III","Region IV-A","MIMAROPA","Region V","Region VI","Region VII","Region VIII","Region IX","Region X","Region XI","Region XII","Caraga","BARMM"].index(r.Region)]
            if int(match.iloc[0][col]) != int(r.Count):
                mismatch_count += 1
    if mismatch_count:
        issues.append(
            f"Raw-to-cleaned reference differences: {mismatch_count} cell(s). Raw values retained."
        )

    status = "PASS" if not issues else "REVIEW"
    summary = [
        f"Validation status: {status}",
        f"Practitioner rows: {len(practitioners)}",
        f"Hospital rows: {len(hospitals)}",
        f"Practitioner national-total checks passed: {int(pcheck.Matches.sum())}/{len(pcheck)}",
        f"Hospital Total = Government + Private checks passed: {int(wide.Matches.sum())}/{len(wide)}",
        f"Raw-to-cleaned differing cells: {mismatch_count}",
        "Notes: Raw CSV files are the processing source; cleaned CSV files are comparison references only.",
        "Issues: " + ("; ".join(issues) if issues else "None")
    ]
    (report_dir / "validation_report.txt").write_text("\n".join(summary), encoding="utf-8")
    pcheck.to_csv(report_dir / "practitioner_total_checks.csv", index=False)
    wide.to_csv(report_dir / "hospital_type_checks.csv", index=False)
    return {"status": status, "issues": issues, "reference_mismatches": mismatch_count}