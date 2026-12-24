"""Compatibility entry point for running PESIF from a source checkout."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from pesif.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
