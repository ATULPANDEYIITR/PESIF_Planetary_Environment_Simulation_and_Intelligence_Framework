# Changelog

All notable project changes are recorded here.

## Unreleased

- Add locked numerical regression checkpoints and a CTest Python/C++ annual-trajectory parity check; document that these are implementation-consistency controls, not empirical climate validation.

- Add PESIF Studio, a responsive browser dashboard for model simulation, ensemble sampling, sensitivity analysis, and scenario comparison.
- Add a dependency-free, loopback-only HTTP server with a versioned JSON API, health/metadata endpoints, safe static-asset allowlisting, structured errors, and browser launch support.
- Package Studio's HTML, CSS, and JavaScript assets inside the Python wheel and register the `pesif-web` entry point alongside `pesif serve`.
- Add same-origin Host/Origin checks, cross-site request rejection, a 1 MiB JSON body limit, two-operation concurrency bound, restrictive CSP, and browser security headers.
- Add HTTP integration tests for all four analysis workflows, static assets, malformed input, request limits, and local-interface restrictions.
- Add cross-platform dashboard smoke tests for Ubuntu, Windows, and macOS, JavaScript syntax checks, and wheel asset verification.
- Bump the package and model version to 0.3.0.

## 0.2.0 - 2026-12-24

- Added reproducible seeded parameter-range ensembles with annual and terminal percentile summaries.
- Added conditional threshold-attainment frequencies with explicit interpretation notices.
- Added one-at-a-time sensitivity sweeps with baseline deltas and descriptive impact ordering.
- Added horizon-aligned multi-scenario portfolio comparison and terminal-output ranking.
- Added advanced CLI commands, parameter-range profile, and scenario portfolio examples.
- Added regression tests for reproducibility, validation, compute budgets, sensitivity, and scenario alignment.
- Updated package metadata and advanced analysis documentation.

## 0.1.0 - 2026-12-24

- Replaced initialization-only programs with an educational annual-step carbon/temperature scenario model.
- Added validated JSON scenarios, Python CLI, CSV/JSON reporting, and a C++17 reference executable.
- Added unit and CLI tests, CMake/CTest checks, and GitHub Actions CI.
- Added model limitations, architecture, setup, configuration, deployment, troubleshooting, and security documentation.
