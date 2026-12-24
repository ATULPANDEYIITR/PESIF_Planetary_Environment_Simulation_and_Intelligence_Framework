# PESIF | Planetary Environment Simulation and Intelligence Framework

PESIF is a reproducible, command-line scenario framework for exploring a small, transparent carbon-stock and temperature-response model. It provides a Python scenario and reporting interface plus a matching C++17 reference executable.

> **Model boundary:** PESIF 0.2.0 is educational software. It is not a calibrated climate model, a validated forecast, a measurement system, or policy advice. Its simplified assumptions and omissions are documented in [Model specification](docs/MODEL.md).

## What is included

- Annual-step scenario simulation with explicit emissions, atmospheric CO2, sink, and temperature-response parameters.
- Strict JSON configuration validation, including unknown-field and non-finite-value rejection.
- CSV and JSON reports with annual records and threshold-oriented model insights.
- A dependency-free Python package and command-line interface (Python 3.11+).
- A C++17 command-line reference executable built with CMake 3.20+.
- Reproducible seeded parameter-range ensembles with annual and terminal percentiles.
- One-at-a-time parameter sensitivity sweeps with descriptive impact ranking.
- Aligned scenario portfolio comparison with cumulative emissions and threshold-year summaries.
- Unit, CLI integration, native smoke tests, and GitHub Actions CI.

## Quick start

### Python

From the repository root:

```bash
python -m venv .venv
```

Activate the environment, then install the project:

```bash
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install .
```

Run a sample scenario and write a JSON report:

```bash
python -m pesif --scenario examples/reference_scenario.json --format json --output results/reference-report.json
```

Write CSV to standard output:

```bash
python -m pesif --scenario examples/rapid_reduction.json --format csv
```

The installed console command is also available:

```bash
pesif --scenario examples/reference_scenario.json --format csv --output results/reference.csv
```

For a source checkout without installing the package:

```bash
python main.py --scenario examples/reference_scenario.json --format json
```

### C++17

Requirements: CMake 3.20+ and a C++17-capable compiler.

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
ctest --test-dir build --output-on-failure
```

Run the executable (path may vary by generator/platform):

```bash
./build/pesif-cpp --years 30 --emissions 40 --growth-rate -0.02
```

Use `pesif-cpp --help` to view all supported options. The native executable emits CSV.

## Scenario configuration

A JSON scenario is an object containing any subset of the following fields. Omitted fields use the defaults shown.

| Field | Default | Valid range / meaning |
|---|---:|---|
| `name` | `Reference scenario` | Non-empty string, maximum 120 characters |
| `start_year` | `2025` | Integer, 0–9999; output year labels begin here |
| `years` | `30` | Integer, 1–500 |
| `initial_co2_ppm` | `420.0` | Positive; must be at least the reference concentration |
| `preindustrial_co2_ppm` | `280.0` | Positive reference concentration |
| `initial_temperature_anomaly_c` | `1.2` | -5 to 20 °C |
| `annual_emissions_gtco2` | `40.0` | Non-negative initial annual emissions |
| `annual_emissions_growth_rate` | `-0.02` | -1 to 1 fractional change per year |
| `sink_fraction_of_excess_co2` | `0.015` | 0 inclusive to 1 exclusive |
| `equilibrium_climate_sensitivity_c` | `3.0` | Greater than 0, up to 10 °C |
| `temperature_adjustment_fraction` | `0.05` | Greater than 0, up to 1 |
| `co2_per_ppm_gtco2` | `7.81` | Positive conversion constant |

See [`examples/reference_scenario.json`](examples/reference_scenario.json) and [`examples/rapid_reduction.json`](examples/rapid_reduction.json). Misspelled or unknown keys fail fast rather than being silently ignored.

## Output

CSV contains one row per simulated year: `year`, `emissions_gtco2`, `sink_gtco2`, `net_emissions_gtco2`, `co2_ppm`, `equilibrium_temperature_anomaly_c`, and `temperature_anomaly_c`.

JSON includes the model name/version/notice, the normalized scenario inputs, annual records, and derived insights for 1.5 °C and 2.0 °C modelled thresholds. Threshold dates are outputs of this simplified model, not real-world predictions.

## Advanced scenario analysis

PESIF 0.2.0 adds three analysis commands. Each writes a structured JSON report.

### Parameter-range ensemble

```bash
python -m pesif ensemble --scenario examples/reference_scenario.json --ranges examples/uncertainty_profile.json --runs 1000 --seed 42 --output results/ensemble.json
```

The report includes annual and terminal 5th/50th/95th percentiles, plus the fraction of sampled runs reaching the modelled 1.5 °C and 2.0 °C thresholds. These are conditional results under the selected uniform ranges and simplified model, not calibrated climate probabilities.

### One-at-a-time sensitivity

```bash
python -m pesif sensitivity --scenario examples/reference_scenario.json --ranges examples/uncertainty_profile.json --steps 7 --output results/sensitivity.json
```

Each parameter is varied independently while other inputs remain fixed. Results include baseline deltas, terminal CO2 and temperature spreads, and impact ordering by simulated temperature spread. This is not a causal analysis and does not quantify parameter interactions.

### Multi-scenario portfolio comparison

```bash
python -m pesif compare --scenarios examples/scenario_set.json --output results/comparison.json
```

Scenario sets must use unique names and share the same start year and horizon. Results include terminal CO2, terminal and peak temperature, cumulative modelled emissions, and threshold-crossing years. Rankings are descriptive, not policy recommendations.

See [Advanced analysis guide](docs/ADVANCED_ANALYSIS.md) for methods and interpretation limits. All analysis commands use the Python standard library and enforce workload limits.

## Tests and quality checks

Install the optional development linter, run lint checks, and execute the Python tests (the test suite itself uses only the standard library):

```bash
python -m pip install -e ".[dev]"
ruff check .
python -m unittest discover -s tests -v
```

Then run the CMake build and CTest commands in the C++ section. GitHub Actions lints Python sources, runs the test suite on supported Python versions, and builds/tests the C++ target.

## Architecture and model transparency

- [Architecture](docs/ARCHITECTURE.md)
- [Model specification, equations, and limitations](docs/MODEL.md)
- [Advanced analysis methods and interpretation](docs/ADVANCED_ANALYSIS.md)
- [Delivery plan](PLAN.md)
- [Progress ledger](PROGRESS.md)
- [Changelog](CHANGELOG.md)

## Configuration and deployment

PESIF 0.2.0 requires no API keys, cloud credentials, database, or external service. Inputs are provided as local JSON files. `.env.example` is included as a configuration note; no environment variables are currently required. The project is a local CLI/library and has no hosted deployment target or live URL. It can be packaged with `python -m pip install .` and built as a native executable with CMake.

## Troubleshooting

- **`No module named pesif`:** install the package with `python -m pip install .`, or use `python main.py` from the repository root.
- **Invalid scenario JSON:** validate the file syntax and use only the documented field names and ranges.
- **Output path errors:** ensure the destination directory is writable; PESIF creates parent directories for report output. The output path cannot be the same as the input scenario path.
- **CMake cannot find a compiler:** install a C++17-capable compiler and rerun CMake configuration.
- **Different Python version:** use Python 3.11 or later.

## Security and responsible use

Do not place credentials or private datasets in scenario files. Report files may contain user-provided scenario inputs. Review output before sharing. See [SECURITY.md](SECURITY.md) for reporting guidance and [docs/MODEL.md](docs/MODEL.md) for scientific limitations.
