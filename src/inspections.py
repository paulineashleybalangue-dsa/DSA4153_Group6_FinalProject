from pathlib import Path
import pandas as pd

def inspect_file(path):
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(path)
    raw = pd.read_csv(path, header=None, dtype=str, keep_default_na=False)
    return {
        "file": path.name, "rows": len(raw), "columns": len(raw.columns),
        "empty_cells": int((raw == "").sum().sum()),
        "nonempty_rows": int((raw.apply(lambda r: any(str(x).strip() for x in r), axis=1)).sum()),
        "preview": raw.head(6).fillna("").to_dict(orient="records")
    }

def inspect_inputs(raw_dir):
    return [inspect_file(Path(raw_dir) / name) for name in ("T9_14_raw.csv", "T9_18_raw.csv")]
