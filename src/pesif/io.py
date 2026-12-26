"""Strict scenario loading and durable report I/O helpers."""

from __future__ import annotations

import csv
import io
import json
import math
import os
import tempfile
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from .model import ScenarioConfig, SimulationReport


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Build a JSON object while rejecting ambiguous duplicate keys."""
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON object key: {key!r}")
        result[key] = value
    return result


def _finite_float(token: str) -> float:
    value = float(token)
    if not math.isfinite(value):
        raise ValueError(f"JSON number is outside the finite numeric range: {token}")
    return value


def _reject_constant(token: str) -> None:
    raise ValueError(f"non-standard JSON numeric constant is not allowed: {token}")


def loads_json(content: str, *, source: str = "JSON input") -> Any:
    """Parse strict JSON, rejecting duplicate keys and non-finite numeric values."""
    try:
        return json.loads(
            content,
            object_pairs_hook=_unique_object,
            parse_float=_finite_float,
            parse_constant=_reject_constant,
        )
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"invalid JSON in {source} at line {exc.lineno}, "
            f"column {exc.colno}: {exc.msg}"
        ) from exc
    except (RecursionError, UnicodeError, ValueError) as exc:
        raise ValueError(f"invalid JSON in {source}: {exc}") from exc


def load_json(path: Path) -> Any:
    """Load strict JSON from a UTF-8 file."""
    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeError as exc:
        raise ValueError(f"input file {path} is not valid UTF-8: {exc}") from exc
    except OSError as exc:
        raise ValueError(f"cannot read input file {path}: {exc.strerror or exc}") from exc
    return loads_json(content, source=str(path))


def load_scenario(path: Path) -> ScenarioConfig:
    return ScenarioConfig.from_mapping(load_json(path))


def ensure_output_does_not_overwrite_inputs(
    output: Path, inputs: Iterable[Path]
) -> None:
    """Reject identical paths, symlinks, and hard links to source inputs."""
    output_resolved = output.resolve()
    for input_path in inputs:
        if output_resolved == input_path.resolve():
            raise ValueError(f"output path must not overwrite an input file: {input_path}")
        try:
            if output.samefile(input_path):
                raise ValueError(
                    f"output path must not overwrite an input file: {input_path}"
                )
        except OSError:
            # The output commonly does not exist yet; resolved-path comparison
            # above still catches ordinary path and symlink aliases.
            pass


def write_text_atomic(path: Path, content: str) -> None:
    """Write UTF-8 text to a sibling temporary file, then atomically replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_path = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
    )
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary_path, path)
    except BaseException:
        try:
            os.close(descriptor)
        except OSError:
            pass
        try:
            os.unlink(temporary_path)
        except OSError:
            pass
        raise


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
