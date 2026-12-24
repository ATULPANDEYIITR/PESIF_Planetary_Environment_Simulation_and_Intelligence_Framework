# PESIF Progress Ledger

Updated: 2026-12-24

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
- The project has no hosted service or deployment target. No external service, paid API, credential, or production resource was introduced.
- No license file or license terms were added or changed.
- The existing command-line product was retained; no unrelated web dashboard or paid hosting dependency was introduced.

## Pending / limitations

- A local GitHub clone could not be performed because this execution shell has no network/DNS access. A clean source-copy, local package-install, Python test, CMake build, and CTest verification were performed instead.
- GitHub Actions run #4 passed across Python 3.11–3.13. The final progress-documentation push triggers a new documentation-identical run.
- The connected GitHub actions do not expose tag creation. The original state is preserved in `backup-before-agent`; no tag or release is claimed.
- Ruff was not preinstalled in the offline shell; the hosted CI installed it and passed `ruff check .` in all three Python matrix jobs.
- No live deployment URL exists: PESIF is a local CLI/library and the repository had no hosting target or deployment configuration.


## Advanced development — implementation update

- Added deterministic, seeded ensemble sampling with annual and terminal p05/p50/p95 summaries and conditional threshold-attainment frequencies.
- Added one-at-a-time parameter sensitivity sweeps with baseline deltas and terminal-output spread ranking.
- Added horizon-aligned scenario portfolio comparison with terminal CO2, final/peak temperature, cumulative modelled emissions, and threshold-crossing years.
- Added dedicated ensemble, sensitivity, and compare CLI commands, two example analysis inputs, 13 analysis-engine tests, and 5 advanced CLI tests.
- Added strict parameter allowlists, endpoint validation, a 250,000-step ensemble budget, and a 255-evaluation sensitivity budget.
- Updated package/model version to 0.2.0 and added advanced analysis documentation and interpretation guardrails.
- Pending: validate the pushed v0.2.0 source tree with hosted CI and record its final status.
