"""End-to-end: the whole workflow runs from the command line into a temporary folder."""

import json
import shutil
import subprocess
import sys

from tests.conftest import ROOT


def run_main(*args):
    return subprocess.run([sys.executable, str(ROOT / "main.py"), *args], cwd=ROOT,
                          capture_output=True, text=True, timeout=300)


def test_complete_workflow(tmp_path):
    result = run_main("--output-dir", str(tmp_path))
    assert result.returncode == 0, result.stderr
    assert "WORKFLOW COMPLETED SUCCESSFULLY" in result.stderr       # log goes to stderr
    manifest = json.loads((tmp_path / "run_manifest.json").read_text())
    assert manifest["validation_status"] == "PASS"
    assert manifest["rows"] == {"practitioners": 748, "hospitals": 255, "integrated_matched": 68}
    assert len(list((tmp_path / "figures").glob("*.png"))) == 7
    assert (tmp_path / "logs" / "workflow.log").stat().st_size > 0


def test_workflow_reports_missing_raw_file_and_exits_1(tmp_path):
    """Run a copy of the project with one raw file removed."""
    copy = tmp_path / "project"
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("outputs", ".git", "__pycache__", ".pytest_cache",
                                                              "notebooks", "report", "slides", "docs"))
    (copy / "data" / "raw" / "T9_18_raw.csv").unlink()
    result = subprocess.run([sys.executable, str(copy / "main.py")], cwd=copy,
                            capture_output=True, text=True, timeout=300)
    assert result.returncode == 1
    assert "DataAcquisitionError" in result.stderr
    assert "T9_18_raw.csv" in (copy / "outputs" / "logs" / "workflow.log").read_text()
