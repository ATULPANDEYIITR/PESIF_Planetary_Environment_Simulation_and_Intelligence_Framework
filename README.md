# PESIF | Planetary Environment Simulation and Intelligence Framework

PESIF is a transparent educational scenario-analysis application for exploring a simplified carbon-stock and temperature-response model. Version 0.3.0 includes **PESIF Studio**, a browser dashboard served locally by a dependency-free Python backend, the original command-line interface, a Python library, and a C++17 reference runner.

> **Scientific boundary:** PESIF is educational software. It is not a calibrated climate model, validated forecast, measurement system, attribution study, or policy advice. Read [the model specification](docs/MODEL.md) before interpreting outputs.

## Product capabilities

- Annual-step scenario simulation with explicit emissions, atmospheric CO₂, sink, and temperature-response parameters.
- Local browser dashboard for scenario editing, projections, charts, scenario presets, and JSON/CSV downloads.
- Seeded parameter-range ensembles with annual and terminal percentile summaries.
- One-at-a-time sensitivity sweeps with baseline deltas and descriptive impact ranking.
- Aligned scenario portfolio comparison with terminal CO₂, final/peak temperature, cumulative modelled emissions, and threshold-year summaries.
- Strict JSON input validation, bounded analysis workloads, atomic report output, and structured API errors.
- Dependency-free Python runtime and a standalone C++17 command-line reference executable.

## Quick start: PESIF Studio

Python 3.11 or later is required.

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install .
pesif serve
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install .
pesif serve
```

PESIF opens the browser at `http://127.0.0.1:8765/`. If it does not open automatically, paste that address into your browser.

To select another local port or suppress automatic browser launching:

```bash
python -m pesif serve --port 8787 --no-browser
```

The equivalent standalone command is `pesif-web`. Use `python -m pesif serve --help` or `pesif-web --help` for options.

**Local-only security boundary:** the server accepts loopback addresses only and refuses public/network-interface binding. It does not provide remote hosting, multi-user authentication, or TLS. Do not port-forward it, place it behind a public reverse proxy, or expose it to an untrusted network. See [Web application deployment](docs/WEB_APP.md) and [Security](SECURITY.md).

## What PESIF Studio provides

| Workspace | Function |
|---|---|
| Overview | App status, model boundary, and analysis navigation |
| Simulation | Edit all model parameters, load example presets, import/export scenario JSON, inspect annual CO₂ and temperature charts, download CSV/JSON |
| Ensemble lab | Seeded parameter-range sampling, percentiles, and conditional threshold-attainment summaries |
| Sensitivity | One-at-a-time sweeps and descriptive output-spread rankings |
| Compare | Compare 2–25 scenarios with aligned horizons |

The browser interface is packaged inside the Python wheel. It uses local CSS/JavaScript and the Python standard library; it does not load a remote frontend framework, fonts, chart library, or analytics script. Scenario and report data are kept in the current browser session unless you explicitly download or share them. No database or cloud service is involved.

## Command-line usage

Run a sample scenario and write a JSON report:

```bash
python -m pesif --scenario examples/reference_scenario.json --format json --output results/reference-report.json
```

Write CSV to standard output:

```bash
python -m pesif --scenario examples/rapid_reduction.json --format csv
```

Run the advanced analysis commands:

```bash
python -m pesif ensemble --scenario examples/reference_scenario.json --ranges examples/uncertainty_profile.json --runs 1000 --seed 42 --output results/ensemble.json

python -m pesif sensitivity --scenario examples/reference_scenario.json --ranges examples/uncertainty_profile.json --steps 7 --output results/sensitivity.json

python -m pesif compare --scenarios examples/scenario_set.json --output results/comparison.json
```

## Scenario configuration

A JSON scenario is an object containing any subset of the following fields. Omitted fields use the defaults.

| Field | Default | Valid range / meaning |
|---|---:|---|
| `name` | `Reference scenario` | Non-empty string, maximum 120 characters |
| `start_year` | `2025` | Integer, 0–9999; output year labels begin here |
| `years` | `30` | Integer, 1–500 |
| `initial_co2_ppm` | `420.0` | Positive; at least the reference concentration |
| `preindustrial_co2_ppm` | `280.0` | Positive reference concentration |
| `initial_temperature_anomaly_c` | `1.2` | -5 to 20 °C |
| `annual_emissions_gtco2` | `40.0` | Non-negative initial annual emissions |
| `annual_emissions_growth_rate` | `-0.02` | -1 to 1 fractional annual change |
| `sink_fraction_of_excess_co2` | `0.015` | 0 inclusive to 1 exclusive |
| `equilibrium_climate_sensitivity_c` | `3.0` | Greater than 0, up to 10 °C |
| `temperature_adjustment_fraction` | `0.05` | Greater than 0, up to 1 |
| `co2_per_ppm_gtco2` | `7.81` | Positive conversion constant |

Unknown keys, duplicate JSON keys, booleans supplied as numbers, non-finite numbers, and out-of-range values are rejected.

## C++17 reference executable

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

The C++ program emits CSV and is a standalone reference runner for the simplified core equations.

## Testing, quality checks, and packaging

```bash
python -m pip install -e ".[dev]"
ruff check .
python -m unittest discover -s tests -v
node --check src/pesif/web/app.js

cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
ctest --test-dir build --output-on-failure

python -m pip wheel --no-deps --wheel-dir dist .
```

The automated workflow runs Python 3.11–3.14 lint, test, CLI, wheel-content, CMake, and CTest checks, plus a local HTTP dashboard smoke suite on Ubuntu, Windows, and macOS.

## Documentation

- [Web application and deployment guide](docs/WEB_APP.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Model specification, equations, and limitations](docs/MODEL.md)
- [Advanced analysis methods and interpretation](docs/ADVANCED_ANALYSIS.md)
- [Security policy](SECURITY.md)
- [Delivery plan](PLAN.md)
- [Progress ledger](PROGRESS.md)
- [Changelog](CHANGELOG.md)

## Deployment boundary

PESIF 0.3.0 is deployable as a local Python application and distributable wheel. It has no hosted deployment target, public web service, authentication system, or database. Publishing to a package registry or deploying a public service requires a separate release/hosting decision and credentials; neither is fabricated by this project.
