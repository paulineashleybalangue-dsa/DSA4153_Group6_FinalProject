"""Shared pytest fixtures.

Real-data fixtures are session-scoped: the raw files are parsed once and the
resulting tables are reused (tests must not modify them; use ``.copy()``).
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.acquisition import acquire  # noqa: E402
from src.cleaning import clean_raw_datasets, load_crosswalk  # noqa: E402
from src.config import ProjectPaths  # noqa: E402
from src.inspections import inspect_inputs  # noqa: E402
from src.integration import integrate  # noqa: E402


@pytest.fixture(scope="session")
def paths():
    return ProjectPaths()


@pytest.fixture(scope="session")
def crosswalk(paths):
    return load_crosswalk(paths.crosswalk)


@pytest.fixture(scope="session")
def acquired(paths):
    return acquire(paths.raw, paths.manifest)


@pytest.fixture(scope="session")
def cleaned(acquired, crosswalk, tmp_path_factory):
    out = tmp_path_factory.mktemp("processed")
    return clean_raw_datasets(acquired, inspect_inputs(acquired), crosswalk, out)


@pytest.fixture(scope="session")
def integrated(cleaned, crosswalk, tmp_path_factory):
    return integrate(cleaned, crosswalk, tmp_path_factory.mktemp("integrated"))


def raw_frame(text: str) -> pd.DataFrame:
    """Build a raw-style text table (like ``load_raw_table``) from CSV text."""
    from io import StringIO
    return pd.read_csv(StringIO(text), header=None, dtype=str, keep_default_na=False)


REGION_HEADER = ",,,NCR a,CAR,I b,II b,III b,IV-A,MIMA-ROPA,V b,VI,VII,VIII b,IX b,X,XI,XII b,Caraga,BARMM"


def practitioner_text(rows: list[str], header: str = REGION_HEADER) -> str:
    """Small Table 9.14-style CSV: title, header block, then the given rows."""
    lines = ["TABLE 9.14  Test" + "," * 19, ",Philippines,,Region" + "," * 16, header] + rows
    return "\n".join(lines) + "\n"


def region_values(start: int = 1) -> str:
    """17 comma-separated values start..start+16 and their sum (as national total)."""
    values = list(range(start, start + 17))
    return f'"{sum(values):,}",,' + ",".join(str(v) for v in values)
