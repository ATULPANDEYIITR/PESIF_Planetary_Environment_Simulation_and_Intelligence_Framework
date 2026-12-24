"""Command-line interface for PESIF scenario simulations."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from . import __version__
from .io import load_scenario, render_csv, render_json
from .model import ScenarioConfig, run_simulation


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pesif",
        description="Run a transparent educational carbon-temperature scenario.",
        epilog="Model outputs are illustrative and are not validated climate forecasts.",
    )
    parser.add_argument("--scenario", type=Path, help="path to a JSON scenario file; defaults to built-in inputs")
    parser.add_argument("--format", choices=("csv", "json"), default="csv", help="report format (default: csv)")
    parser.add_argument("--output", type=Path, help="write the report to a file instead of standard output")
    parser.add_argument("--version", action="version", version=f"PESIF {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        config = load_scenario(args.scenario) if args.scenario else ScenarioConfig()
        if args.scenario and args.output and args.scenario.resolve() == args.output.resolve():
            raise ValueError("output path must not overwrite the input scenario file")
        report = run_simulation(config)
        rendered = render_json(report) if args.format == "json" else render_csv(report)
        if args.output:
            try:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(rendered, encoding="utf-8", newline="")
            except OSError as exc:
                raise ValueError(f"cannot write report to {args.output}: {exc.strerror or exc}") from exc
        else:
            sys.stdout.write(rendered)
        return 0
    except (ArithmeticError, OSError, TypeError, ValueError) as exc:
        print(f"pesif: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
