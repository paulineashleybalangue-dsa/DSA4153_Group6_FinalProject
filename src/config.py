"""Project-wide paths and constants.

Every other module receives paths as parameters, so tests can point the
workflow at a temporary folder. ``ProjectPaths`` gathers the default
locations used by ``main.py`` and the notebook.
"""

from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Raw source files and the text each title row must contain.
PRACTITIONER_FILE = "T9_14_raw.csv"
HOSPITAL_FILE = "T9_18_raw.csv"
RAW_FILES = {
    PRACTITIONER_FILE: "TABLE 9.14",
    HOSPITAL_FILE: "TABLE 9.18",
}

PRACTITIONER_CATEGORIES = ["Doctors", "Dentists", "Nurses", "Midwives"]
HOSPITAL_SECTORS = ["Total", "Government", "Private"]

PRACTITIONER_YEARS = list(range(2013, 2024))   # 2013-2023
HOSPITAL_YEARS = list(range(2020, 2025))       # 2020-2024
EXPECTED_REGION_COUNT = 17

# Year-over-year changes larger than this (in percent) are flagged for review.
ANOMALY_THRESHOLD_PCT = 50.0


@dataclass(frozen=True)
class ProjectPaths:
    """Folder layout for one workflow run.

    Parameters
    ----------
    root : Path
        Project root. Inputs are read from ``root/data``.
    output_root : Path, optional
        Where generated files go. Defaults to ``root/outputs``; tests pass a
        temporary folder so they never overwrite the committed outputs.
    """

    root: Path = ROOT
    output_root: Path | None = None

    @property
    def raw(self) -> Path:
        return self.root / "data" / "raw"

    @property
    def reference(self) -> Path:
        return self.root / "data" / "reference"

    @property
    def crosswalk(self) -> Path:
        return self.reference / "region_crosswalk.csv"

    @property
    def manifest(self) -> Path:
        return self.raw / "MANIFEST.json"

    @property
    def outputs(self) -> Path:
        return Path(self.output_root) if self.output_root else self.root / "outputs"

    @property
    def processed(self) -> Path:
        return self.outputs / "processed"

    @property
    def integrated(self) -> Path:
        return self.outputs / "integrated"

    @property
    def reports(self) -> Path:
        return self.outputs / "reports"

    @property
    def figures(self) -> Path:
        return self.outputs / "figures"

    @property
    def logs(self) -> Path:
        return self.outputs / "logs"
