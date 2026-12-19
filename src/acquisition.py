"""Stage 1 - Acquisition: load the raw PSA tables repeatably and check them.

The raw CSV files in ``data/raw`` were downloaded once by hand from the PSA
Philippine Statistical Yearbook (see ``docs/data_documentation.md``). They are
never edited. This module

* confirms each required file exists,
* compares its SHA-256 hash with ``data/raw/MANIFEST.json`` so any change to
  a raw file is detected,
* checks required fields: the title row, and the header labels that later
  stages rely on.
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from src.config import RAW_FILES
from src.exceptions import DataAcquisitionError, SchemaError
from src.log_utils import get_logger

log = get_logger("acquisition")

# Header text that must appear somewhere in each raw table (required fields).
REQUIRED_MARKERS = {
    "T9_14_raw.csv": ["Philippines", "Region", "NCR a", "BARMM", "Doctors", "Midwives"],
    "T9_18_raw.csv": ["Regions", "Total", "Private", "Total Number of Hospitals", "BARMM"],
}


def sha256_file(path: Path) -> str:
    """Return the SHA-256 hex digest of a file, read in 64 KB chunks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_raw_table(path: Path) -> pd.DataFrame:
    """Read a raw PSA CSV exactly as text.

    ``header=None`` keeps the multi-row title/header block, ``dtype=str``
    stops pandas from guessing types (values like ``"1,166"`` would otherwise
    become strings in some columns and numbers in others), and
    ``keep_default_na=False`` keeps blank cells as ``""`` so they can be counted.

    Raises
    ------
    DataAcquisitionError
        If the file does not exist, is empty, or is not a well-formed CSV.
    """
    path = Path(path)
    if not path.exists():
        raise DataAcquisitionError(f"Required raw dataset is missing: {path}")
    if path.stat().st_size == 0:
        raise DataAcquisitionError(f"Raw dataset is empty: {path}")
    try:
        return pd.read_csv(path, header=None, dtype=str, keep_default_na=False)
    except pd.errors.ParserError as error:
        raise DataAcquisitionError(f"{path.name} is not a well-formed CSV: {error}") from error


def check_required_fields(table: pd.DataFrame, file_name: str, title_text: str) -> None:
    """Check the title row and required header labels of a raw table.

    Parameters
    ----------
    table : pd.DataFrame
        Raw table from :func:`load_raw_table`.
    file_name : str
        Used to look up the required labels and in error messages.
    title_text : str
        Text the first cell must contain, e.g. ``"TABLE 9.14"``.

    Raises
    ------
    SchemaError
        If the title or any required label is missing.
    """
    first_cell = str(table.iat[0, 0]) if table.size else ""
    if title_text not in first_cell:
        raise SchemaError(f"{file_name}: title row should contain {title_text!r}, found {first_cell[:60]!r}")

    # Normalise whitespace once for the whole table (vectorised, no row loop).
    cells = pd.Series(table.to_numpy().ravel(), dtype="string")
    present = set(cells.str.replace(r"\s+", " ", regex=True).str.strip())
    missing = [m for m in REQUIRED_MARKERS.get(file_name, []) if m not in present]
    if missing:
        raise SchemaError(f"{file_name}: required header labels missing: {missing}")


def write_manifest(raw_dir: Path, manifest_path: Path) -> dict:
    """Record the hash and size of every required raw file (run once after download)."""
    raw_dir = Path(raw_dir)
    entries = {}
    for name in RAW_FILES:
        path = raw_dir / name
        entries[name] = {"sha256": sha256_file(path), "bytes": path.stat().st_size}
    manifest = {"created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "files": entries}
    Path(manifest_path).write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def acquire(raw_dir: Path, manifest_path: Path | None = None, strict: bool = True) -> dict:
    """Load and check every required raw table.

    Parameters
    ----------
    raw_dir : Path
        Folder holding the raw CSV files.
    manifest_path : Path or None
        Expected hashes. If ``None`` or the file does not exist, the hash
        check is skipped with a warning.
    strict : bool
        If True, a hash mismatch raises. If False, it is only logged.

    Returns
    -------
    dict
        ``{file_name: {"table": DataFrame, "sha256": str, "hash_ok": bool | None}}``

    Raises
    ------
    DataAcquisitionError
        Missing/empty file, or hash mismatch when ``strict`` is True.
    SchemaError
        Title row or required header labels are missing.
    """
    raw_dir = Path(raw_dir)
    expected = {}
    if manifest_path is not None and Path(manifest_path).exists():
        expected = json.loads(Path(manifest_path).read_text(encoding="utf-8"))["files"]
    else:
        log.warning("No raw-data manifest found; skipping hash check.")

    acquired = {}
    for name, title in RAW_FILES.items():
        path = raw_dir / name
        table = load_raw_table(path)
        check_required_fields(table, name, title)
        digest = sha256_file(path)
        hash_ok = None
        if name in expected:
            hash_ok = digest == expected[name]["sha256"]
            if not hash_ok:
                message = f"{name} differs from the recorded manifest hash; the raw file has changed."
                if strict:
                    raise DataAcquisitionError(message)
                log.warning(message)
        log.info("Acquired %s: %d rows x %d columns, sha256=%s..., hash_ok=%s",
                 name, table.shape[0], table.shape[1], digest[:12], hash_ok)
        acquired[name] = {"table": table, "sha256": digest, "hash_ok": hash_ok, "path": path}
    return acquired
