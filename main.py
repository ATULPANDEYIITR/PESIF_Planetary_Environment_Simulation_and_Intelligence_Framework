"""Compatibility entry point for running PESIF from a source checkout."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from pesif.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
