"""Command-line interface for PESIF simulation and advanced analysis."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .io import (
    ensure_output_does_not_overwrite_inputs,
    load_scenario,
    render_csv,
    render_json,
    write_text_atomic,
)
from .model import ScenarioConfig, run_simulation


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pesif",
        description="Run PESIF's planetary-environment scenario tools.",
        epilog=(
            "Use 'pesif serve' for the local browser application, or "
            "'pesif ensemble', 'pesif sensitivity', and 'pesif compare' "
            "for advanced scenario analyses. Model outputs are illustrative, "
            "not validated climate forecasts."
        ),
    )
    parser.add_argument("--scenario", type=Path, help="path to a JSON scenario file; defaults to built-in inputs")
    parser.add_argument("--format", choices=("csv", "json"), default="csv", help="report format (default: csv)")
    parser.add_argument("--output", type=Path, help="write the report to a file instead of standard output")
    parser.add_argument("--version", action="version", version=f"PESIF {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments and arguments[0] in {"ensemble", "sensitivity", "compare"}:
        from .analysis_cli import main as analysis_main

        return analysis_main(arguments)
    if arguments and arguments[0] == "serve":
        from .webapp import main as web_main

        return web_main(arguments[1:])

    args = build_parser().parse_args(arguments)
    try:
        config = load_scenario(args.scenario) if args.scenario else ScenarioConfig()
        if args.output and args.scenario:
            ensure_output_does_not_overwrite_inputs(args.output, [args.scenario])
        report = run_simulation(config)
        rendered = render_json(report) if args.format == "json" else render_csv(report)
        if args.output:
            try:
                write_text_atomic(args.output, rendered)
            except OSError as exc:
                raise ValueError(
                    f"cannot write report to {args.output}: {exc.strerror or exc}"
                ) from exc
        else:
            sys.stdout.write(rendered)
        return 0
    except (ArithmeticError, OSError, TypeError, ValueError) as exc:
        print(f"pesif: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
