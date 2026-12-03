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