# Advanced scenario analysis

PESIF 0.3.0 adds a reproducible analysis layer and a local browser interface around the deterministic annual-step model.

## Parameter-range ensemble

```bash
python -m pesif ensemble --scenario examples/reference_scenario.json --ranges examples/uncertainty_profile.json --runs 1000 --seed 42 --output results/ensemble.json
```

Each selected parameter is sampled independently from a user-defined uniform interval. A fixed seed makes the run reproducible for the same package version, scenario, profile, and runtime.

Supported parameters are:

- annual_emissions_gtco2
- annual_emissions_growth_rate
- sink_fraction_of_excess_co2
- equilibrium_climate_sensitivity_c
- temperature_adjustment_fraction

Each range must contain exactly min and max. Both endpoints are validated against the scenario schema. Unknown parameters, booleans, non-finite values, and out-of-range endpoints are rejected.

The report includes run count, seed, sampled ranges, total simulated steps, annual and terminal p05/p50/p95 percentiles, threshold-attainment frequencies, and median crossing years among runs reaching each threshold.

Limits: 2–10,000 runs and 250,000 total annual simulation steps.

## One-at-a-time sensitivity

```bash
python -m pesif sensitivity --scenario examples/reference_scenario.json --ranges examples/uncertainty_profile.json --steps 7 --output results/sensitivity.json
```

For each parameter, PESIF evaluates evenly spaced values from minimum to maximum while holding every other input fixed. Results include baseline deltas, terminal output spreads, and a descriptive ranking by temperature spread.

Limits: 3–51 steps per parameter and 255 model evaluations total. This is a screening method; it does not quantify interactions or causal effects.

## Scenario portfolio comparison

```bash
python -m pesif compare --scenarios examples/scenario_set.json --output results/comparison.json
```

The input is a JSON array of 2–25 scenario objects. Scenario names must be unique, and every scenario must share the same start year and horizon. Results include final CO2, final and peak temperature anomaly, cumulative modelled emissions, and modelled threshold-crossing years.

The report includes a descriptive ordering by final simulated temperature. It is not a recommendation or policy optimization.

## PESIF Studio

Launch the local browser interface with:

```bash
pesif serve
```

Studio calls the same Python functions as the CLI through a loopback-only `/api/v1` HTTP interface. It provides scenario editing, annual output charts, seeded ensemble analysis, one-at-a-time sensitivity, scenario comparison, and result downloads. See [WEB_APP.md](WEB_APP.md) for installation, API endpoints, request limits, and local deployment safeguards.

## Interpretation and reproducibility boundaries

Uniform parameter intervals are analyst-defined assumptions. They should not be described as measured uncertainty distributions unless independently justified by external evidence. The engine samples parameters independently and does not model correlations between them.

Percentiles and threshold-attainment frequencies are conditional on the chosen base scenario and intervals, independent-uniform sampling, seed, run count, simplified equations, and fixed horizon. They are not calibrated probabilities, confidence intervals for observed climate outcomes, forecasts, or policy advice. Sensitivity rankings are not causal attributions.

For core equations and major scientific omissions, see [MODEL.md](MODEL.md). A run already above a threshold at the initial state is counted as reaching that threshold in the scenario start year.
