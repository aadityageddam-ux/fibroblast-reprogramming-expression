"""Run preparation and plotting in order with the current Python interpreter."""

import subprocess
import sys
from pathlib import Path


if __name__ == "__main__":
    scripts = Path(__file__).resolve().parent / "scripts"
    for name in ("prepare_data.py", "plot_figures.py"):
        result = subprocess.run([sys.executable, str(scripts / name)], check=False)
        if result.returncode:
            raise SystemExit(result.returncode)
