# Architecture

## Components

- `src/pesif/model.py`: immutable scenario and output data types, input validation, annual-step simulation, and threshold insights.
- `src/pesif/analysis.py`: reproducible ensemble sampling, one-at-a-time sensitivity analysis, and aligned scenario comparison.
- `src/pesif/io.py`: strict JSON loading, duplicate-key and non-finite-number rejection, CSV/JSON rendering, output-path alias checks, and atomic report writes.
- `src/pesif/analysis_cli.py`: command parsing and orchestration for ensemble, sensitivity, and scenario comparison workflows.
- `src/pesif/cli.py`: primary simulation command, file handling, and concise error reporting.
- `main.py`: source-checkout compatibility launcher for the Python CLI.
- `main.cpp`: standalone C++17 reference implementation with validated options and CSV output.
- `examples/`: version-controlled, reviewable scenario inputs.
- `tests/`: standard-library unit and CLI integration tests.
- `.github/workflows/ci.yml`: pinned GitHub Actions dependencies, Python-version matrix, lint, package/CLI, CMake, and CTest validation.

## Data flow

1. The CLI reads JSON through the shared strict loader. Duplicate object keys, non-standard numeric constants, and values that overflow to non-finite floats are rejected.
2. `ScenarioConfig` validates every scenario field before simulation starts; analysis profiles and portfolios reuse the same schema.
3. `run_simulation` produces immutable annual result records and derived threshold notes.
4. The analysis engine runs deterministic seeded ensembles, bounded parameter sweeps, or horizon-aligned scenario comparisons.
5. Renderers produce CSV or JSON in memory. File output is written to a sibling temporary file and atomically replaces the destination only after the complete write succeeds.
6. Errors are reported to standard error with exit code 2; successful runs return 0.

## Design constraints

The Python runtime has no third-party dependencies. The C++ executable uses only the C++ standard library. Simulation functions are deterministic and do not read files, access networks, or mutate global state. The C++ implementation provides a native reference path for the documented default model equations; the Python package is the primary interface for named JSON scenarios and machine-readable insights.

The project is a local CLI/library. It does not require a database, hosted API, network access, or credentials.
