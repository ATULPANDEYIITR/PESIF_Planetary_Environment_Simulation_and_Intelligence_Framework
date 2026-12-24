# PESIF Delivery Plan

## Product scope

PESIF is a small, reproducible planetary-environment scenario framework. The first complete release will provide a transparent educational carbon-stock and temperature-response model, a Python package and command-line interface, a matching C++17 reference executable, machine-readable scenario inputs, and repeatable validation.

The model is illustrative. It is not an operational climate model, a calibrated forecast, a policy assessment, or a substitute for peer-reviewed Earth-system modelling.

## Definition of done

- [ ] A validated scenario schema rejects unknown fields, invalid ranges, booleans masquerading as numbers, and non-finite values.
- [ ] Simulation is deterministic and bounded to a documented maximum horizon.
- [ ] The model reports annual emissions, a simple atmospheric CO2 stock estimate, and lagged temperature response.
- [ ] Threshold insights are calculated from simulated values and clearly described as model outputs.
- [ ] Python package and CLI support JSON input plus CSV/JSON output, with actionable errors and non-zero failure exits.
- [ ] The C++17 executable builds with CMake and validates command-line inputs.
- [ ] Automated unit, CLI, and native build smoke tests pass.
- [ ] CI installs no application runtime dependencies and runs tests on supported Python versions.
- [ ] README, model notes, architecture, changelog, environment example, ignore rules, and progress ledger are maintained.
- [ ] A clean checkout can be built and tested using documented commands.
- [ ] No secrets, user data, production resources, or license terms are changed.

## Prioritized milestones

1. **M1 — Baseline and safety:** preserve the starting commit, inspect repository state, record assumptions, and establish the scope.
2. **M2 — Simulation core:** implement immutable configuration/result types, validation, deterministic calculations, and threshold insights.
3. **M3 — User interfaces:** implement a Python CLI with JSON scenario input and CSV/JSON output; upgrade the C++17 reference executable.
4. **M4 — Quality gates:** add focused tests, CMake/CTest integration, and GitHub Actions CI.
5. **M5 — Product documentation:** write setup, usage, model assumptions, limitations, architecture, configuration, deployment, and troubleshooting guidance.
6. **M6 — Release verification:** run all local checks, review the final diff for secrets and scope, verify repository CI, and tag a release if the available GitHub operations permit it.

## Engineering decisions

- Python is the primary scenario authoring and reporting interface because its standard library provides JSON, CSV, and CLI support without runtime dependencies.
- C++17 remains a small native reference executable because it is already part of the repository.
- Both implementations use a documented simplified annual-step model; outputs are not represented as measured or validated forecasts.
- No credentials, hosted services, paid APIs, or deployment resources are required. No live deployment is appropriate for this command-line framework.
- The existing repository has no license file. This work will not add or change a license.
