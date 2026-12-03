from pathlib import Path
import pandas as pd

def integrate(practitioners, hospitals, output_dir):
    """Create a combined project index without joining unlike measures."""
    output_dir = Path(output_dir); output_dir.mkdir(parents=True, exist_ok=True)