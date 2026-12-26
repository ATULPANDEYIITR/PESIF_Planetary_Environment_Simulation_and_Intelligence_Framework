# PESIF Progress Ledger

Updated: 2026-12-26

## Completed

- Confirmed repository access and default branch: `main`.
- Confirmed the connected GitHub account has admin, maintain, and push permissions.
- Inspected the complete initial repository, its commit history, branches, issues, pull requests, and releases.
- Preserved original commit `54a8912e584b5f8f2de02372b2da26090199d061` in branch `backup-before-agent` before modifying `main`.
- Added `PLAN.md` and this progress ledger in commit `b3d655603c546822144a449e1a30f2d9c07be618`.
- Implemented a validated, deterministic annual-step carbon-stock and temperature-response scenario model in Python.
- Added JSON scenario loading, CSV/JSON report serialization, a user-facing CLI, and two sample scenarios.
- Upgraded the C++17 executable to a validated, configurable CSV-producing reference runner.
- Added 16 Python unit/CLI tests, CMake/CTest smoke and invalid-input checks, and GitHub Actions CI for Python 3.11–3.13, Ruff, CMake, and CTest.
- Added project packaging metadata, model/architecture documentation, security guidance, changelog, `.env.example`, and expanded `.gitignore`.
- Verified locally with Python 3.13.5, CMake 3.31.6, GNU C++ 14.2, and CTest 3.31.6: all 16 Python tests passed; C++ build passed; both CTest checks passed.
- Built a Python wheel, installed it into a clean virtual environment, and verified the installed `pesif` command and JSON report output.
- Verified GitHub Actions run #4 for commit `d2c5b3cb43df16a71c0a61c5e95f82f0979726de` passed on Python 3.11, 3.12, and 3.13. Each hosted job passed Ruff, 16 Python tests, installed-CLI verification, CMake build, and CTest.
- Diagnosed and fixed the initial hosted lint failure (malformed remote JSON reader, import order, stale `noqa`, and type-validation exception classes); no lint checks were disabled or removed.
- Rechecked source files after remote writes and corrected an initial CLI output-error line and malformed test/CI file contents before final verification.

## Baseline

- The initial Python and C++ programs only printed initialization messages.
- No simulation model, package metadata, tests, CI workflow, or substantive documentation existed.
- The original CMake target built one trivial C++ executable.
- No application dependencies or deployment configuration existed.

## Decisions

- Implement a deterministic educational scenario model; do not label output as a validated climate forecast.
- Python is the primary scenario and reporting interface; C++17 is a standalone reference executable.
- The Python runtime has no third-party dependencies. Ruff is a development-only CI tool.
- The project has no public hosted service target. PESIF Studio is deliberately local and loopback-only; no external service, paid API, credential, or production resource was introduced.
- No license file or license terms were added or changed.
- The original CLI and library remain supported. PESIF Studio is a local presentation layer over the same model, not a replacement or separate scientific engine; no paid hosting dependency was introduced.

## Pending / limitations

- A local GitHub clone could not be performed because this execution shell has no network/DNS access. A clean source-copy, local package-install, Python test, CMake build, and CTest verification were performed instead.
- GitHub Actions run #4 passed across Python 3.11–3.13. The final progress-documentation push triggers a new documentation-identical run.
- The connected GitHub actions do not expose tag creation. The original state is preserved in `backup-before-agent`; no tag or release is claimed.
- Ruff was not preinstalled in the offline shell; the hosted CI installed it and passed `ruff check .` in all three Python matrix jobs.
- No public deployment URL exists: PESIF Studio deliberately binds to loopback for single-user local operation; public multi-user hosting requires a separately designed authenticated and TLS-protected deployment.


## Advanced development — implementation update

- Added deterministic, seeded ensemble sampling with annual and terminal p05/p50/p95 summaries and conditional threshold-attainment frequencies.
- Added one-at-a-time parameter sensitivity sweeps with baseline deltas and terminal-output spread ranking.
- Added horizon-aligned scenario portfolio comparison with terminal CO2, final/peak temperature, cumulative modelled emissions, and threshold-crossing years.
- Added dedicated ensemble, sensitivity, and compare CLI commands, two example analysis inputs, 13 analysis-engine tests, and 5 advanced CLI tests.
- Added strict parameter allowlists, endpoint validation, a 250,000-step ensemble budget, and a 255-evaluation sensitivity budget.
- Updated package/model version to 0.2.0 and added advanced analysis documentation and interpretation guardrails.
## Reliability hardening — pull request #1

- Centralized JSON file parsing for the primary and advanced-analysis CLIs. Inputs now reject duplicate object keys, NaN/Infinity constants, and values that overflow to non-finite floats.
- Changed report output to write and fsync a sibling temporary file before atomic replacement. A failed replacement preserves an existing report and cleans up the temporary file.
- Added input/output alias checks for resolved paths, symlinks, and hard links.
- Corrected C++ start-year validation so the calendar boundary check does not perform an overflowing signed addition.
- Exported `validate_parameter_ranges` from the top-level `pesif` package after the existing tests exposed the missing public API symbol.
- Added strict JSON, atomic-write, hard-link protection, and C++ boundary regression coverage.
- Aligned the CMake project version with package version 0.2.0, pinned GitHub Actions dependencies to commit SHAs, and expanded the CI matrix to Python 3.11–3.14.
- Updated architecture documentation and the unreleased changelog.

## Latest hosted validation

- GitHub Actions run #21 for commit `586fda39624ce2490e87718fdccd8fc625ae323e` completed successfully: https://github.com/ATULPANDEYIITR/PESIF_Planetary_Environment_Simulation_and_Intelligence_Framework/actions/runs/51909285293
- Python 3.11, 3.12, 3.13, and 3.14 each passed Ruff, all 39 Python unit/CLI tests, installed-CLI smoke verification, CMake configuration/build, and all 4 CTest checks.
- The reliability changes are proposed in pull request #1 on branch `feat/reliability-and-validation-hardening`. At this ledger update, the branch is 7 commits ahead of `main`, 0 behind; the PR is open and has not been merged.
- A local clone/test could not be run in the current execution environment because DNS/network access to GitHub was unavailable. Test and build evidence above comes from the GitHub-hosted workflow, not a local execution.
- A v0.2.0 release tag remains uncreated; no release or deployment is claimed.


## PESIF Studio — 0.3.0 application milestone

- Added the local PESIF Studio browser application with Overview, Simulation, Ensemble Lab, Sensitivity, and Scenario Comparison workspaces.
- Added a loopback-only HTTP API, static asset allowlisting, same-origin protections, request-size and concurrency bounds, and browser security headers.
- Packaged the UI assets into the Python wheel and added `pesif serve` and `pesif-web` launch commands.
- Preserved the existing Python library, CLI, scenario schema, equations, analysis workflows, and C++17 reference runner.
- Documented that Studio is for single-user local use and is not a public or multi-user hosted service.
- Hosted workflow run #29 passed on Python 3.11, 3.12, 3.13, and 3.14, with dashboard smoke checks passing on Ubuntu, Windows, and macOS.

## Scientific implementation verification — current development

- Added `tests/fixtures/model_reference_v1.json` with four locked full-precision checkpoints for a fixed 12-year scenario.
- Added Python regression coverage for the numerical checkpoints and the no-overshoot property of the temperature adjustment step.
- Added `tests/test_cpp_parity.py` and an optional CTest integration that compares every annual C++ emissions, CO2, and temperature value with the canonical Python engine at an absolute tolerance of `5.1e-5`, accounting for the C++ four-decimal CSV output.
- Updated the model and architecture specifications, changelog, and delivery plan to explain the regression controls and their scientific limits.
- These checks verify implementation consistency only. They do not validate the model against observations, establish predictive skill, or calibrate parameters.
- Hosted workflow run #30 for exact head commit `9ec13120f6fb116b8fb8adbbc3154978d244572a` was queued at the time of this ledger update; its result remains pending.
