# Changelog

All notable project changes are recorded here.

## Unreleased

- Export `validate_parameter_ranges` from the top-level package so the documented analysis validator is available as a stable public API.
- Reject duplicate JSON object keys, non-standard numeric constants, and floating-point overflow during scenario and analysis input loading.
- Write CSV and JSON report files through sibling temporary files and atomic replacement; preserve existing reports when replacement fails.
- Detect output paths that alias source inputs through hard links as well as ordinary paths and symlinks.
- Guard C++ calendar-range validation against signed integer overflow and add boundary regression checks.
- Pin the GitHub Actions dependencies to the commits already resolved by the repository's hosted runner and extend the CI Python matrix through 3.14.
- Repair the import-order issue that caused the latest hosted Ruff job to fail.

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
