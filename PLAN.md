# PESIF Delivery Plan

## Product scope

PESIF is a reproducible, command-line planetary-environment scenario framework. Release 0.1.0 provides a transparent educational carbon-stock and temperature-response model, a Python package and CLI, a matching C++17 reference executable, JSON scenario inputs, and automated validation.

The model is illustrative. It is not an operational climate model, calibrated forecast, policy assessment, or substitute for peer-reviewed Earth-system modelling.

## Definition of done

- [x] A validated scenario schema rejects unknown fields, invalid ranges, booleans masquerading as numbers, and non-finite values.
- [x] Simulation is deterministic and bounded to a documented maximum horizon.
- [x] The model reports annual emissions, a simplified atmospheric CO2 stock, and lagged temperature response.
- [x] Threshold insights are calculated from simulated values and described as model outputs.
- [x] Python package and CLI support JSON input plus CSV/JSON output, actionable errors, and non-zero failure exits.
- [x] The C++17 executable builds with CMake and validates command-line inputs.
- [x] Automated unit, CLI, and native build smoke tests pass locally.
- [x] CI is configured for linting, supported Python versions, CMake build, and CTest.
- [x] README, model notes, architecture, changelog, environment example, ignore rules, and progress ledger are maintained.
- [x] A local clean-source-copy build/test and package-install verification pass using documented commands.
- [x] No secrets, user data, production resources, or license terms are changed.
- [x] GitHub-hosted CI passes on Python 3.11, 3.12, and 3.13, including lint, installed CLI, CMake, and CTest checks.
- [ ] A v0.1.0 release tag has been created.

## Prioritized milestones

1. **M1 — Baseline and safety:** completed. Preserved the original commit in `backup-before-agent`, inspected repository state, and recorded scope.
2. **M2 — Simulation core:** completed. Added immutable configuration/result types, validation, deterministic calculations, and threshold insights.
3. **M3 — User interfaces:** completed. Added a Python CLI with JSON scenario input and CSV/JSON output, plus the C++17 reference executable.
4. **M4 — Quality gates:** completed. Added focused tests, CMake/CTest integration, and GitHub Actions CI; hosted matrix run #4 passed all three supported Python versions.
5. **M5 — Product documentation:** completed. Added setup, usage, model assumptions, limitations, architecture, deployment, and troubleshooting guidance.
6. **M6 — Release verification:** local and hosted CI verification completed. Release tagging remains pending because the connected GitHub interface does not expose tag creation.

## Engineering decisions

- Python is the primary scenario authoring and reporting interface; its runtime uses only the standard library.
- C++17 remains a standalone reference executable because it was present in the starter repository.
- Both implementations use the documented simplified annual-step model; outputs are not represented as measured or validated forecasts.
- No credentials, hosted services, paid APIs, or deployment resources are required. No live deployment is appropriate for this command-line framework.
- The repository has no license file. This work does not add or change a license.
