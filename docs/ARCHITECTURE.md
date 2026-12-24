# Architecture

## Components

- `src/pesif/model.py`: immutable scenario and output data types, input validation, annual-step simulation, and threshold insights.
- `src/pesif/io.py`: JSON scenario loading and CSV/JSON report serialization.
- `src/pesif/cli.py`: argument parsing, file handling, and concise error reporting.
- `main.py`: source-checkout compatibility launcher for the Python CLI.
- `main.cpp`: standalone C++17 reference implementation with validated options and CSV output.
- `examples/`: version-controlled, reviewable scenario inputs.
- `tests/`: standard-library unit and CLI integration tests.
- `.github/workflows/ci.yml`: Python matrix checks plus CMake/CTest validation.

## Data flow

1. The CLI reads a JSON object or uses the documented built-in scenario defaults.
2. `ScenarioConfig` validates every field before the simulation starts.
3. `run_simulation` produces immutable annual result records and derived threshold notes.
4. The renderer serializes the same report to CSV or JSON.
5. Errors are reported to standard error with exit code 2; successful runs return 0.

## Design constraints

The Python runtime has no third-party dependencies. The C++ executable uses only the C++ standard library. Simulation functions are deterministic and do not read files, access networks, or mutate global state. The C++ implementation provides a native reference path for the same core equations; the Python package is the primary interface for named JSON scenarios and machine-readable insights.
