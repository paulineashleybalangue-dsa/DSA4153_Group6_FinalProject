from pathlib import Path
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

def parse_hospitals(raw_path):
    """Parse T9_18 wide year/type columns into one record per year/type/region."""
    df = pd.read_csv(raw_path, header=None, dtype=str, keep_default_na=False)
    records = []
    for _, row in df.iterrows():
        label = re.sub(r"\s+", " ", str(row.iloc[0])).strip()
        if label not in {"Total Number of Hospitals", *[re.sub(r"\s+", " ", x).strip() for x in HOSPITAL_REGIONS]}:
            continue
        if label == "Total Number of Hospitals":
            continue
        region = re.sub(r"\s+", " ", label).strip()
        for year_index, year in enumerate(range(2020, 2025)):
            start = 1 + year_index * 3
            total, government, private = (_num(row.iloc[start+i]) for i in range(3))
            for kind, value in (("Total", total), ("Government", government), ("Private", private)):
                records.append({"Year": year, "Type": kind, "Region": region, "Count": value})
    result = pd.DataFrame(records)
    if result.empty:
        raise ValueError("No hospital records found in raw file.")
    return result

def clean_raw_datasets(raw_dir, output_dir):
    raw_dir, output_dir = Path(raw_dir), Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    practitioners = parse_practitioners(raw_dir / "T9_14_raw.csv")
    hospitals = parse_hospitals(raw_dir / "T9_18_raw.csv")
    # Export normalized, analysis-ready files.
    practitioners.to_csv(output_dir / "medical_practitioners_long.csv", index=False)
    hospitals.to_csv(output_dir / "regulated_hospitals_long.csv", index=False)
    practitioners.pivot_table(index=["Year", "Medical Practitioners"], columns="Region",
        values="Count", aggfunc="first").reset_index().to_csv(output_dir / "medical_practitioners_wide.csv", index=False)
    hospitals.pivot_table(index=["Year", "Type"], columns="Region",
        values="Count", aggfunc="first").reset_index().to_csv(output_dir / "regulated_hospitals_wide.csv", index=False)
    return practitioners, hospitals