"""CLI entry points for advanced PESIF scenario analyses."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .analysis import compare_scenarios, run_ensemble, run_sensitivity
from .model import ScenarioConfig


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pesif",
        description="Advanced, reproducible PESIF scenario analysis.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    ensemble = commands.add_parser(
        "ensemble", help="run seeded uniform parameter-range ensemble analysis"
    )
    ensemble.add_argument("--scenario", type=Path, required=True, help="base scenario JSON file")
    ensemble.add_argument("--ranges", type=Path, required=True, help="parameter range profile JSON file")
    ensemble.add_argument("--runs", type=int, default=1000, help="ensemble size (default: 1000)")
    ensemble.add_argument("--seed", type=int, default=42, help="reproducibility seed (default: 42)")
    ensemble.add_argument("--output", type=Path, help="write JSON report to this path")

    sensitivity = commands.add_parser(
        "sensitivity", help="run one-at-a-time parameter sensitivity analysis"
    )
    sensitivity.add_argument("--scenario", type=Path, required=True, help="base scenario JSON file")
    sensitivity.add_argument("--ranges", type=Path, required=True, help="parameter range profile JSON file")
    sensitivity.add_argument("--steps", type=int, default=7, help="values per parameter (default: 7)")
    sensitivity.add_argument("--output", type=Path, help="write JSON report to this path")

    comparison = commands.add_parser(
        "compare", help="compare a portfolio of horizon-aligned scenario inputs"
    )
    comparison.add_argument("--scenarios", type=Path, required=True, help="JSON array of scenario objects")
    comparison.add_argument("--output", type=Path, help="write JSON report to this path")
    return parser


def _read_json(path: Path) -> Any:
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"invalid JSON in {path} at line {exc.lineno}, column {exc.colno}: {exc.msg}"
        ) from exc
    except OSError as exc:
        raise ValueError(f"cannot read input file {path}: {exc.strerror or exc}") from exc


def _write_report(payload: dict[str, Any], output: Path | None, inputs: list[Path]) -> None:
    if output is not None:
        output_resolved = output.resolve()
        if any(output_resolved == item.resolve() for item in inputs):
            raise ValueError("output path must not overwrite an input file")
    rendered = json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if output is None:
        sys.stdout.write(rendered)
        return
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered, encoding="utf-8", newline="")
    except OSError as exc:
        raise ValueError(f"cannot write report to {output}: {exc.strerror or exc}") from exc


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "ensemble":
            scenario = ScenarioConfig.from_mapping(_read_json(args.scenario))
            ranges = _read_json(args.ranges)
            report = run_ensemble(scenario, ranges, runs=args.runs, seed=args.seed)
            _write_report(report, args.output, [args.scenario, args.ranges])
        elif args.command == "sensitivity":
            scenario = ScenarioConfig.from_mapping(_read_json(args.scenario))
            ranges = _read_json(args.ranges)
            report = run_sensitivity(scenario, ranges, steps=args.steps)
            _write_report(report, args.output, [args.scenario, args.ranges])
        elif args.command == "compare":
            raw_scenarios = _read_json(args.scenarios)
            if not isinstance(raw_scenarios, list):
                raise TypeError("scenario portfolio JSON must contain an array of objects")
            scenarios = [ScenarioConfig.from_mapping(item) for item in raw_scenarios]
            report = compare_scenarios(scenarios)
            _write_report(report, args.output, [args.scenarios])
        else:
            raise ValueError(f"unsupported analysis command: {args.command}")
        return 0
    except (ArithmeticError, OSError, TypeError, ValueError) as exc:
        print(f"pesif: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
