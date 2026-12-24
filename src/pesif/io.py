"""Scenario loading and report rendering helpers."""

from __future__ import annotations

import csv
import io
import json
from pathlib import Path
from typing import Any

from .model import ScenarioConfig, SimulationReport


def load_scenario(path: Path) -> ScenarioConfig:
    try:
        with path.open(""r, encoding="utf-8") as handle:
            payload: Any = json.load(handle)
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {path} at line {exc.lineno}, column {exc.colno}: {exc.msg}") from exc
    except OSError as exc:
        raise ValueError(f"cannot read scenario file {path}: {exc.strerror or exc}") from exc
    return ScenarioConfig.from_mapping(payload)


def render_json(report: SimulationReport) -> str:
    return json.dumps(report.to_dict(), indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def render_csv(report: SimulationReport) -> str:
    buffer = io.StringIO(newline="")
    fieldnames = list(report.records[0].__dataclass_fields__)
    writer = csv.DictWriter(buffer, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for record in report.records:
        writer.writerow({field: getattr(record, field) for field in fieldnames})
    return buffer.getvalue()
