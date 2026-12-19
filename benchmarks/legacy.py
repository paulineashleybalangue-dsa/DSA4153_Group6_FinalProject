"""Original (submitted) implementations, kept only for the performance comparison.

Copied from the version graded on 14 Dec 2026 (src/cleaning.py and the
practitioner part of src/validation.py). Not used by the workflow.
"""

import re

import pandas as pd

PRACTITIONER_REGIONS = [
    "NCR", "CAR", "Region I", "Region II", "Region III", "Region IV-A",
    "MIMAROPA", "Region V", "Region VI", "Region VII", "Region VIII",
    "Region IX", "Region X", "Region XI", "Region XII", "Caraga", "BARMM"
]
HOSPITAL_REGIONS = [
    "BARMM", "Cordillera Administrative Region", "MIMAROPA Region",
    "NCR - National Capital Region", "Region I - Ilocos Region",
    "Region II - Cagayan Valley", "Region III - Central Luzon",
    "Region IV-A CALABARZON", "Region IX - Zamboanga Peninsula",
    "Region V - Bicol Region", "Region VI - Western Visayas",
    "Region VII - Central Visayas", "Region VIII - Eastern Visayas",
    "Region X - Northern Mindanao", "Region XI - Davao Region",
    "Region XII - SOCCSKSARGEN", "Region XIII - Caraga"
]

def _num(value):
    s = str(value).strip().replace(",", "").replace(" ", "")
    if not s or s.lower() in {"nan", "na", "-", "—"}:
        return None
    return int(float(s))

def parse_practitioners(raw_path):
    """Parse the annual blocks in T9_14 raw source; raw values remain authoritative."""
    df = pd.read_csv(raw_path, header=None, dtype=str, keep_default_na=False)
    records = []
    current_year = None
    for _, row in df.iterrows():
        first = str(row.iloc[0]).strip()
        if re.fullmatch(r"20\d{2}|201\d", first):
            current_year = int(first)
            continue
        category = first.title()
        if current_year and category in {"Doctors", "Dentists", "Nurses", "Midwives"}:
            total = _num(row.iloc[1]) if len(row) > 1 else None
            # The source has 17 regional columns after the blank separator.
            values = [_num(row.iloc[i]) for i in range(3, min(20, len(row)))]
            if len(values) != 17:
                raise ValueError(f"Expected 17 regional values for {current_year} {category}; got {len(values)}")
            for region, value in zip(PRACTITIONER_REGIONS, values):
                records.append({"Year": current_year, "Medical Practitioners": category,
                                "Region": region, "Count": value, "National Total": total})
    result = pd.DataFrame(records)
    if result.empty:
        raise ValueError("No practitioner records found in raw file.")
    return result


def legacy_reference_mismatches(practitioners, ref_p):
    """Original row-by-row comparison with the reference file (iterrows + boolean filter per row)."""
    mismatch_count = 0
    p_ref_cols = ["NCR a","CAR","I b","II b","III b","IV-A","MIMA-ROPA","V b","VI","VII","VIII b","IX b","X","XI","XII b","Caraga","BARMM"]
    for _, r in practitioners.iterrows():
        match = ref_p[(ref_p.Year == r.Year) & (ref_p["Medical Practitioners"] == r["Medical Practitioners"])]
        if len(match):
            col = p_ref_cols[["NCR","CAR","Region I","Region II","Region III","Region IV-A","MIMAROPA","Region V","Region VI","Region VII","Region VIII","Region IX","Region X","Region XI","Region XII","Caraga","BARMM"].index(r.Region)]
            if int(match.iloc[0][col]) != int(r.Count):
                mismatch_count += 1
    return mismatch_count
