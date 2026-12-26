# Model specification and limitations

## Purpose

PESIF 0.3.0 is an educational scenario calculator and analysis workbench. It exposes the assumptions used in a deliberately small annual-step model so users can understand how scenario inputs affect a simulated carbon stock and a lagged temperature-response indicator.

**It is not a calibrated climate model, an operational forecast, an attribution study, or policy advice.** It omits the carbon cycle's reservoirs and feedbacks, ocean heat uptake dynamics, aerosols, methane and other forcing agents, land-use change, spatial variation, and coupled Earth-system processes. The default values are demonstration parameters, not a claim that this model reproduces observed or projected climate behaviour.

## State and input variables

- `initial_co2_ppm`: starting atmospheric CO2 concentration.
- `preindustrial_co2_ppm`: reference concentration used by the simplified logarithmic response.
- `annual_emissions_gtco2`: first-year emissions input.
- `annual_emissions_growth_rate`: constant fractional annual change in emissions.
- `sink_fraction_of_excess_co2`: fraction of the atmospheric CO2 stock above the reference level removed per year.
- `equilibrium_climate_sensitivity_c`: illustrative equilibrium response parameter.
- `temperature_adjustment_fraction`: fraction of the gap to the modelled equilibrium temperature closed per annual step.
- `co2_per_ppm_gtco2`: conversion constant used to convert the model's net annual emissions to ppm.

## Annual equations

For simulation step `t`, with atmospheric concentration `C`, reference concentration `C0`, annual emissions `E`, sink fraction `s`, conversion `k`, and emissions growth `g`:

1. `E(t) = E(0) * (1 + g)^t`
2. `S(t) = max(C(t) - C0, 0) * k * s`
3. `C(t+1) = max(C0, C(t) + (E(t) - S(t)) / k)`
4. `T_eq(t+1) = ECS * log2(C(t+1) / C0)`
5. `T(t+1) = T(t) + a * (T_eq(t+1) - T(t))`

The output row for each year contains that step's emissions, sink estimate, net emissions, resulting CO2 concentration, equilibrium response, and lagged temperature anomaly. The annual output label is `start_year + step`; it is a simulation index, not a timestamp or observation date.

## Validation

The Python implementation rejects unknown JSON keys, duplicate object keys, booleans supplied as numbers, non-finite values, invalid ranges, empty scenario names, and horizons outside 1–500 years. The C++ reference executable validates its supported command-line options and ranges.

## Interpretation

Threshold messages at 1.5 °C and 2.0 °C refer only to the simulated temperature-anomaly series. They must not be interpreted as real-world threshold-crossing dates. The model has no uncertainty quantification and must not be used for investment, emergency, infrastructure, public-health, or governmental decisions.

## Advanced analysis interpretation

Ensemble analysis samples each user-specified parameter independently from a uniform interval. Percentiles and threshold-attainment frequencies describe only the resulting ensemble under the selected intervals, seed, model equations, and horizon. They are not empirical probability distributions or confidence intervals for the real climate system.

Sensitivity analysis varies one allowed parameter at a time around a fixed baseline. It does not estimate causal effects, parameter interactions, or global sensitivity.

Scenario comparison requires a common start year and horizon. Rankings compare outputs of the same simplified model under different input assumptions; they do not identify an optimal policy or establish real-world outcomes.

The Studio interface is a presentation layer over the same equations and analysis functions. It does not add scientific calibration, observations, or external datasets.


## Implementation regression reference

The repository includes `tests/fixtures/model_reference_v1.json`, a fixed scenario with locked numerical checkpoints. A Python unit test checks selected full-precision outputs against this fixture. When CMake finds a Python interpreter, CTest also runs the C++ command-line runner against the same scenario and compares every annual emissions, CO2, and temperature value with the Python implementation. The C++ runner prints four decimal places, so the parity check uses an absolute tolerance of `5.1e-5` for those CSV values.

These checks protect against accidental equation drift between implementations and catch changes to the established numerical baseline. They are software regression and implementation-consistency checks only. The fixture is generated from the project's own equations; it is not an observational dataset, an independent climate-model benchmark, a calibration target, or evidence of real-world predictive skill. External scientific validation would require independently sourced observations, documented data processing, a defensible evaluation design, and domain review.
