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


---

# Advanced development plan — v0.2.0

## Product direction

Evolve PESIF from a single-scenario educational simulator into a reproducible scenario-analysis workbench. Keep the deterministic model as the core and add analytical tooling around it. Do not claim calibration, predictive validity, causal inference, or policy optimization.

## Advanced definition of done

- [x] Reproducible seeded parameter-range ensembles with explicit seed and uniform sampling.
- [x] Per-year and terminal percentile summaries (5th, 50th, 95th) with threshold-attainment frequencies.
- [x] One-at-a-time parameter sensitivity sweeps with baseline deltas and ranked output.
- [x] Multi-scenario comparison with aligned start year and horizon, terminal metrics, cumulative emissions, and transparent rankings.
- [x] Strict validation of analysis profiles, parameter allowlists, run/step limits, and scenario-set alignment.
- [x] Dedicated ensemble, sensitivity, and compare CLI commands while preserving the existing simulation command.
- [x] Example uncertainty profile and scenario portfolio.
- [x] Unit and CLI regression tests for reproducibility, bounds, malformed input, comparison alignment, and output safety.
- [x] Model/analysis caveats documented and package version updated.
- [ ] Hosted CI passes across supported Python versions for the final v0.2.0 tree.

## Milestones

1. **A1 — Analysis contracts:** completed. Parameter-range schema, allowlists, compute-budget guards, and strict range validation.
2. **A2 — Ensemble engine:** completed. Seeded uniform sampling, annual percentiles, terminal intervals, and threshold frequencies.
3. **A3 — Sensitivity engine:** completed. One-at-a-time sweeps, baseline deltas, and impact ranking.
4. **A4 — Scenario portfolio:** completed. Aligned multi-scenario comparison and structured summaries.
5. **A5 — CLI and examples:** completed. Three analysis commands, profile examples, and safe output handling.
6. **A6 — Quality and release:** implementation and documentation complete; final hosted CI verification pending.

## Advanced analysis guardrails

- Uniform parameter ranges are user-defined stress-test assumptions, not empirical probability distributions.
- Reported ensemble percentiles and threshold frequencies are conditional on the chosen ranges, uniform sampler, seed, and simplified model.
- Sensitivity is one-at-a-time and does not estimate interactions or causal effects.
- Scenario ranking is descriptive model output, not a policy recommendation.
- A compute budget caps total ensemble simulation steps to prevent accidental runaway workloads.


---

# Scientific implementation verification milestone

## Objective

Protect the existing illustrative equations from accidental divergence across the Python and C++ implementations without changing the model or implying external scientific validation.

## Definition of done

- [x] Add a versioned internal reference scenario with full-precision numerical checkpoints.
- [x] Add Python regression tests against the locked checkpoints.
- [x] Add an optional CTest comparison of every C++ annual output row against the Python model, accounting for four-decimal CSV output.
- [x] Document the distinction between implementation consistency and empirical/model validation.
- [ ] Any future empirical validation must use independently sourced observations, documented provenance and transformations, a pre-specified evaluation design, and domain review.
