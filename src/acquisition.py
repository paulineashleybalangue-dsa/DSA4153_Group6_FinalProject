from pathlib import Path
import shutil

def acquire(raw_dir, output_dir):
    """Confirm raw source files are present and preserve an acquisition copy."""
    raw_dir, output_dir = Path(raw_dir), Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    copied = []
    for name in ("T9_14_raw.csv", "T9_18_raw.csv"):
        source = raw_dir / name
        if not source.exists():
            raise FileNotFoundError(f"Required raw dataset is missing: {source}")
        target = output_dir / name
        shutil.copy2(source, target)
        copied.append(str(target))
    return copied
