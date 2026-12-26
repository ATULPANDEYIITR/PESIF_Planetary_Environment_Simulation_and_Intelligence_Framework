# Architecture

## Product shape

PESIF is a local-first Python application with four interfaces over one deterministic model:
- Python library functions.
- Command-line simulation and analysis commands.
- PESIF Studio, a packaged browser interface backed by a loopback-only HTTP server.
- A standalone C++17 reference runner for the core annual-step equations.

No database, external API, cloud account, or runtime third-party package is required.

## Components

- `src/pesif/model.py`: immutable scenario and output data types, validation, annual-step simulation, and threshold insights.
- `src/pesif/analysis.py`: reproducible ensemble sampling, one-at-a-time sensitivity analysis, and aligned scenario comparison.
- `src/pesif/io.py`: strict JSON parsing, duplicate-key/non-finite rejection, CSV/JSON rendering, output-path alias checks, and atomic report writes.
- `src/pesif/cli.py`: primary simulation CLI and command routing.
- `src/pesif/analysis_cli.py`: orchestration for ensemble, sensitivity, and scenario comparison workflows.
- `src/pesif/webapp.py`: local-only HTTP server, versioned JSON API, safe static-asset delivery, request validation, bounded concurrent analysis, and browser launch.
- `src/pesif/web/`: packaged HTML, CSS, and JavaScript for PESIF Studio. It uses no remote frontend assets or JavaScript dependencies.
- `main.py`: source-checkout compatibility launcher for the Python CLI.
- `main.cpp`: standalone C++17 reference implementation with validated options and CSV output.
- `examples/`: version-controlled scenario and analysis inputs.
- `tests/`: model, analytics, CLI, strict I/O, and HTTP integration tests, plus a locked regression fixture and Python/C++ trajectory-parity check.
- `.github/workflows/ci.yml`: Python-version checks, cross-platform dashboard smoke tests, wheel asset verification, CMake, and CTest.

## Data flow

1. A CLI or HTTP request supplies JSON scenario inputs. The shared strict loader rejects duplicate keys, non-standard numeric constants, and values that overflow to non-finite floats.
2. `ScenarioConfig` validates fields before simulation; analysis profiles and portfolios reuse the same schema.
3. `run_simulation` produces immutable annual records and model-derived threshold notes.
4. The analysis engine runs deterministic seeded ensembles, bounded parameter sweeps, or horizon-aligned scenario comparisons.
5. The CLI writes CSV/JSON reports atomically. Studio returns structured JSON from the same library functions and renders results in the browser.
6. Studio serves only a small static-asset allowlist and the `/api/v1` endpoints. It validates Host and Origin headers, rejects cross-site fetch metadata, enforces a 1 MiB request limit, and allows at most two concurrent analysis operations.
7. Errors are returned as structured JSON; the CLI uses standard error and exit code 2.

## Local application security model

The HTTP server binds only to an IP address identified as loopback and refuses all non-loopback interfaces. It does not implement remote authentication or TLS because remote exposure is deliberately unsupported. Same-origin checks, CSP/security headers, bounded request bodies, and bounded analysis concurrency defend the local application boundary; they are not a substitute for a public web-service security architecture.

## Regression controls

- `tests/fixtures/model_reference_v1.json` stores an internal numerical baseline for a fixed scenario.
- Python unit tests compare selected full-precision checkpoints with that baseline.
- CTest adds an optional Python/C++ trajectory comparison when a Python interpreter is available. It compares every annual row at a tolerance that accounts for the C++ CSV's four-decimal formatting.
- This verifies implementation consistency, not agreement with measured climate observations or predictive accuracy.

## Design constraints

The Python runtime has no third-party dependencies. The C++ executable uses only the C++ standard library. Model and analysis functions are deterministic and do not read files, access networks, or mutate global state. The HTTP application is an optional local presentation layer and does not change the simulation equations.
