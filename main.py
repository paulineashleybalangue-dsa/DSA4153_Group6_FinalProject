"""Run the full Group 6 workflow: acquire -> inspect -> clean -> validate ->
integrate -> analyse -> visualise.

Usage::

    python main.py                    # writes to ./outputs
    python main.py --output-dir tmp   # writes somewhere else (used by tests)
    python main.py --log-level DEBUG

Exit code 0 means every stage finished; 1 means a stage raised a project
error (the message and stage are in outputs/logs/workflow.log).
"""

import argparse
import json
import logging
import platform
import sys
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from src.acquisition import acquire
from src.analysis import run_analysis
from src.cleaning import clean_raw_datasets, load_crosswalk
from src.config import ProjectPaths
from src.exceptions import WorkflowError
from src.inspections import inspect_inputs
from src.integration import integrate
from src.log_utils import setup_logging
from src.validation import validate
from src.viz import create_figures

PACKAGES = ["numpy", "pandas", "matplotlib", "seaborn", "pytest"]


def environment_info() -> dict:
    """Python and package versions for the run manifest."""
    versions = {}
    for name in PACKAGES:
        try:
            versions[name] = version(name)
        except PackageNotFoundError:
            versions[name] = "not installed"
    return {"python": platform.python_version(), "platform": platform.platform(), "packages": versions}


def run_workflow(paths: ProjectPaths, log: logging.Logger) -> dict:
    """Run every stage in order and return a summary of the run.

    Parameters
    ----------
    paths : ProjectPaths
        Input and output locations.
    log : logging.Logger
        Logger configured by :func:`src.log_utils.setup_logging`.

    Returns
    -------
    dict
        Validation status, integration report, analysis table names and figure paths.

    Raises
    ------
    WorkflowError
        Any project-specific failure (missing raw file, schema problem,
        failed validation, bad merge). The workflow stops at that stage.
    """
    log.info("[1/7] Acquisition")
    acquired = acquire(paths.raw, paths.manifest)

    log.info("[2/7] Inspection")
    inspections = inspect_inputs(acquired)
    for item in inspections:
        log.info("%s: %d rows, %d columns, %d empty cells, %d blank rows",
                 item["file"], item["rows"], item["columns"], item["empty_cells"], item["blank_rows"])

    log.info("[3/7] Cleaning")
    crosswalk = load_crosswalk(paths.crosswalk)
    cleaned = clean_raw_datasets(acquired, inspections, crosswalk, paths.processed)

    log.info("[4/7] Validation")
    validation = validate(cleaned, paths.reference, paths.crosswalk, paths.reports)

    log.info("[5/7] Integration")
    integrated = integrate(cleaned, crosswalk, paths.integrated)

    log.info("[6/7] Analysis")
    results = run_analysis(cleaned, integrated, crosswalk, paths.reports)

    log.info("[7/7] Visualization")
    figures = create_figures(results, cleaned, integrated, crosswalk, paths.figures)

    summary = {
        "finished_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "environment": environment_info(),
        "raw_sha256": {name: item["sha256"] for name, item in acquired.items()},
        "validation_status": validation["status"],
        "rows": {"practitioners": len(cleaned["practitioners"]), "hospitals": len(cleaned["hospitals"]),
                 "integrated_matched": integrated["report"]["matched_rows"]},
        "integration": {k: (v if isinstance(v, (int, str, list)) else bool(v))
                        for k, v in integrated["report"].items()},
        "analysis_tables": sorted(results),
        "figures": [p.name for p in figures],
    }
    (paths.outputs / "run_manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    log.info("Validation status: %s", validation["status"])
    log.info("WORKFLOW COMPLETED SUCCESSFULLY - %d tables, %d figures", len(results), len(figures))
    return summary


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point. Returns the process exit code."""
    parser = argparse.ArgumentParser(description="DSA4153 Group 6 workflow")
    parser.add_argument("--output-dir", type=Path, default=None, help="Folder for generated outputs")
    parser.add_argument("--log-level", default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    args = parser.parse_args(argv)

    paths = ProjectPaths(output_root=args.output_dir)
    log = setup_logging(paths.logs / "workflow.log", getattr(logging, args.log_level))
    try:
        run_workflow(paths, log)
    except WorkflowError as error:
        log.error("Workflow stopped: %s: %s", type(error).__name__, error)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
