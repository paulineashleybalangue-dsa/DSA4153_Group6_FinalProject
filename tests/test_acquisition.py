"""Acquisition and inspection: required files, hashes, required fields."""

import json
import shutil

import pytest

from src.acquisition import acquire, check_required_fields, load_raw_table, sha256_file, write_manifest
from src.exceptions import DataAcquisitionError, SchemaError
from src.inspections import inspect_table


def copy_raw(paths, tmp_path):
    """Copy the real raw files and manifest into a temporary folder."""
    for f in paths.raw.glob("*"):
        shutil.copy2(f, tmp_path / f.name)
    return tmp_path


def edit_one_value(path):
    """Change one printed number ("2,927" -> "2,928") without changing the layout."""
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace('"2,927"', '"2,928"', 1), encoding="utf-8")


def test_malformed_csv_raises(tmp_path):
    bad = tmp_path / "T9_14_raw.csv"
    bad.write_text("a,b\n1,2,3,4\n")
    with pytest.raises(DataAcquisitionError, match="well-formed"):
        load_raw_table(bad)


def test_acquire_real_files_pass_hash_check(paths):
    acquired = acquire(paths.raw, paths.manifest)
    assert set(acquired) == {"T9_14_raw.csv", "T9_18_raw.csv"}
    assert all(item["hash_ok"] for item in acquired.values())


def test_missing_raw_file_raises(paths, tmp_path):
    raw = copy_raw(paths, tmp_path)
    (raw / "T9_18_raw.csv").unlink()
    with pytest.raises(DataAcquisitionError, match="missing"):
        acquire(raw, raw / "MANIFEST.json")


def test_empty_raw_file_raises(tmp_path):
    empty = tmp_path / "T9_14_raw.csv"
    empty.write_text("")
    with pytest.raises(DataAcquisitionError, match="empty"):
        load_raw_table(empty)


def test_changed_raw_file_fails_hash_check(paths, tmp_path):
    raw = copy_raw(paths, tmp_path)
    edit_one_value(raw / "T9_14_raw.csv")
    with pytest.raises(DataAcquisitionError, match="manifest"):
        acquire(raw, raw / "MANIFEST.json")


def test_hash_mismatch_only_warns_when_not_strict(paths, tmp_path):
    raw = copy_raw(paths, tmp_path)
    edit_one_value(raw / "T9_14_raw.csv")
    acquired = acquire(raw, raw / "MANIFEST.json", strict=False)
    assert acquired["T9_14_raw.csv"]["hash_ok"] is False


def test_wrong_title_raises(paths):
    table = load_raw_table(paths.raw / "T9_14_raw.csv")
    with pytest.raises(SchemaError, match="title"):
        check_required_fields(table, "T9_14_raw.csv", "TABLE 9.99")


def test_missing_required_label_raises(paths):
    table = load_raw_table(paths.raw / "T9_18_raw.csv")
    table = table.replace("BARMM", "ARMM")
    with pytest.raises(SchemaError, match="BARMM"):
        check_required_fields(table, "T9_18_raw.csv", "TABLE 9.18")


def test_manifest_round_trip(paths, tmp_path):
    raw = copy_raw(paths, tmp_path)
    manifest = write_manifest(raw, raw / "new_manifest.json")
    stored = json.loads((raw / "new_manifest.json").read_text())
    assert stored["files"]["T9_14_raw.csv"]["sha256"] == sha256_file(raw / "T9_14_raw.csv")
    assert manifest["files"].keys() == stored["files"].keys()


def test_inspection_counts_known_raw_problems(acquired):
    summary = inspect_table(acquired["T9_18_raw.csv"]["table"], "T9_18_raw.csv")
    assert summary["line_break_cells"] == 5          # five "Govern-\nment" header cells
    assert summary["thousands_separator_cells"] == 5  # national totals such as "1,283"
    assert summary["rows"] == 23 and summary["columns"] == 16
