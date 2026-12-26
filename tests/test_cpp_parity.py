"""Compare the C++ CLI trajectory with the canonical Python model."""

from __future__ import annotations

import csv
import io
import json
import math
import subprocess
import sys
from pathlib import Path

from pesif.model import ScenarioConfig, run_simulation

ABSOLUTE_TOLERANCE = 5.1e-5
EXPECTED_COLUMNS = ["year", "emissions_gtco2", "co2_ppm", "temperature_anomaly_c"]


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: test_cpp_parity.py PATH_TO_PESIF_CPP")

    executable = Path(sys.argv[1])
    if not executable.is_file():
        raise SystemExit(f"C++ executable does not exist: {executable}")

    fixture_path = Path(__file__).parent / "fixtures" / "model_reference_v1.json"
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    scenario = fixture["scenario"]

    # The current C++ runner intentionally fixes these shared reference constants.
    if scenario["preindustrial_co2_ppm"] != 280.0 or scenario["co2_per_ppm_gtco2"] != 7.81:
        raise SystemExit("fixture constants do not match the C++ runner's fixed reference constants")

    options = (
        ("--start-year", str(scenario["start_year"])),
        ("--years", str(scenario["years"])),
        ("--emissions", format(scenario["annual_emissions_gtco2"], ".17g")),
        ("--growth-rate", format(scenario["annual_emissions_growth_rate"], ".17g")),
        ("--initial-co2", format(scenario["initial_co2_ppm"], ".17g")),
        ("--initial-temperature", format(scenario["initial_temperature_anomaly_c"], ".17g")),
        ("--sink-fraction", format(scenario["sink_fraction_of_excess_co2"], ".17g")),
        ("--sensitivity", format(scenario["equilibrium_climate_sensitivity_c"], ".17g")),
        ("--temperature-response", format(scenario["temperature_adjustment_fraction"], ".17g")),
    )
    command = [str(executable)]
    for option, value in options:
        command.extend((option, value))

    completed = subprocess.run(command, check=False, capture_output=True, text=True)
    if completed.returncode != 0:
        raise SystemExit(f"C++ runner failed ({completed.returncode}): {completed.stderr.strip()}")

    reader = csv.DictReader(io.StringIO(completed.stdout))
    if reader.fieldnames != EXPECTED_COLUMNS:
        raise SystemExit(f"unexpected C++ CSV columns: {reader.fieldnames!r}")
    cpp_rows = list(reader)

    python_report = run_simulation(ScenarioConfig.from_mapping(scenario))
    if len(cpp_rows) != len(python_report.records):
        raise SystemExit(
            f"trajectory length mismatch: C++={len(cpp_rows)}, Python={len(python_report.records)}"
        )

    fields = (
        ("emissions_gtco2", "emissions_gtco2"),
        ("co2_ppm", "co2_ppm"),
        ("temperature_anomaly_c", "temperature_anomaly_c"),
    )
    for index, (cpp_row, python_row) in enumerate(zip(cpp_rows, python_report.records, strict=True)):
        if int(cpp_row["year"]) != python_row.year:
            raise AssertionError(
                f"year mismatch at offset {index}: C++={cpp_row['year']}, Python={python_row.year}"
            )
        for csv_field, python_field in fields:
            actual = float(cpp_row[csv_field])
            expected = getattr(python_row, python_field)
            if not math.isclose(actual, expected, rel_tol=0.0, abs_tol=ABSOLUTE_TOLERANCE):
                raise AssertionError(
                    f"{csv_field} mismatch at year {python_row.year}: "
                    f"C++={actual}, Python={expected}, tolerance={ABSOLUTE_TOLERANCE}"
                )

    print(
        f"C++/Python reference parity passed for {len(cpp_rows)} annual rows "
        f"(absolute tolerance {ABSOLUTE_TOLERANCE:g})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
