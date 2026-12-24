"""Advanced scenario analytics for reproducible PESIF model exploration."""

from __future__ import annotations

import math
import random
from collections.abc import Mapping, Sequence
from dataclasses import replace
from typing import Any

from .model import MODEL_NOTICE, MODEL_VERSION, ScenarioConfig, run_simulation

ANALYSIS_NOTICE = (
    "Analytical outputs are conditional on this simplified educational model and the "
    "user-supplied parameter ranges. They are not calibrated climate probabilities, "
    "forecasts, causal estimates, or policy recommendations."
)
ANALYZABLE_PARAMETERS = frozenset(
    {
        "annual_emissions_gtco2",
        "annual_emissions_growth_rate",
        "sink_fraction_of_excess_co2",
        "equilibrium_climate_sensitivity_c",
        "temperature_adjustment_fraction",
    }
)
MAX_ENSEMBLE_RUNS = 10_000
MAX_ENSEMBLE_STEPS = 250_000
MAX_SENSITIVITY_STEPS = 51
MAX_SENSITIVITY_EVALUATIONS = 255


def _finite_number(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{label} must be a finite number")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{label} must be a finite number")
    return result


def validate_parameter_ranges(
    base: ScenarioConfig, raw_ranges: Mapping[str, Any]
) -> dict[str, tuple[float, float]]:
    """Validate a parameter allowlist and lower/upper values against the base schema."""
    if not isinstance(base, ScenarioConfig):
        raise TypeError("base must be a ScenarioConfig instance")
    if not isinstance(raw_ranges, Mapping) or not raw_ranges:
        raise ValueError("parameter ranges must be a non-empty JSON object")
    if len(raw_ranges) > len(ANALYZABLE_PARAMETERS):
        raise ValueError("too many parameter ranges were supplied")

    unknown = sorted(set(raw_ranges) - ANALYZABLE_PARAMETERS)
    if unknown:
        raise ValueError(f"unsupported analysis parameter(s): {', '.join(unknown)}")

    normalized: dict[str, tuple[float, float]] = {}
    for parameter in sorted(raw_ranges):
        specification = raw_ranges[parameter]
        if not isinstance(specification, Mapping):
            raise TypeError(f"range for {parameter} must be an object")
        if set(specification) != {"min", "max"}:
            raise ValueError(f"range for {parameter} must contain exactly min and max")
        lower = _finite_number(specification["min"], f"{parameter}.min")
        upper = _finite_number(specification["max"], f"{parameter}.max")
        if lower >= upper:
            raise ValueError(f"range for {parameter} requires min to be less than max")

        # Reuse the authoritative configuration schema at both endpoints.
        replace(base, **{parameter: lower})
        replace(base, **{parameter: upper})
        normalized[parameter] = (lower, upper)
    return normalized


def _percentile(values: Sequence[float], percent: float) -> float:
    if not values:
        raise ValueError("cannot calculate a percentile from an empty sample")
    ordered = sorted(values)
    position = (len(ordered) - 1) * percent / 100.0
    lower_index = math.floor(position)
    upper_index = math.ceil(position)
    if lower_index == upper_index:
        return ordered[lower_index]
    fraction = position - lower_index
    return ordered[lower_index] + (ordered[upper_index] - ordered[lower_index]) * fraction


def _summary(values: Sequence[float]) -> dict[str, float]:
    return {
        "p05": _percentile(values, 5.0),
        "p50": _percentile(values, 50.0),
        "p95": _percentile(values, 95.0),
    }


def _threshold_crossing_year(config: ScenarioConfig, threshold: float) -> int | None:
    if config.initial_temperature_anomaly_c >= threshold:
        return config.start_year
    return next(
        (row.year for row in run_simulation(config).records if row.temperature_anomaly_c >= threshold),
        None,
    )


def _terminal_metrics(config: ScenarioConfig) -> dict[str, Any]:
    report = run_simulation(config)
    final = report.records[-1]
    peak = max(report.records, key=lambda row: row.temperature_anomaly_c)
    return {
        "scenario": config.name,
        "final_year": final.year,
        "final_co2_ppm": final.co2_ppm,
        "final_temperature_anomaly_c": final.temperature_anomaly_c,
        "peak_temperature_anomaly_c": peak.temperature_anomaly_c,
        "peak_temperature_year": peak.year,
        "cumulative_emissions_gtco2": sum(row.emissions_gtco2 for row in report.records),
        "threshold_crossing_years": {
            str(threshold): (
                config.start_year
                if config.initial_temperature_anomaly_c >= threshold
                else next(
                    (row.year for row in report.records if row.temperature_anomaly_c >= threshold),
                    None,
                )
            )
            for threshold in (1.5, 2.0)
        },
    }


def run_ensemble(
    base: ScenarioConfig,
    parameter_ranges: Mapping[str, Any],
    *,
    runs: int = 1000,
    seed: int = 42,
) -> dict[str, Any]:
    """Run deterministic seeded independent-uniform parameter-range samples."""
    if not isinstance(base, ScenarioConfig):
        raise TypeError("base must be a ScenarioConfig instance")
    if isinstance(runs, bool) or not isinstance(runs, int):
        raise TypeError("runs must be an integer")
    if not 2 <= runs <= MAX_ENSEMBLE_RUNS:
        raise ValueError(f"runs must be between 2 and {MAX_ENSEMBLE_RUNS}")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed must be an integer")
    if not 0 <= seed <= 2**63 - 1:
        raise ValueError("seed must be between 0 and 2^63 - 1")

    ranges = validate_parameter_ranges(base, parameter_ranges)
    total_steps = runs * base.years
    if total_steps > MAX_ENSEMBLE_STEPS:
        raise ValueError(
            f"ensemble exceeds the compute budget ({total_steps} steps; "
            f"maximum {MAX_ENSEMBLE_STEPS})"
        )

    generator = random.Random(seed)
    co2_by_year: list[list[float]] = [[] for _ in range(base.years)]
    temperature_by_year: list[list[float]] = [[] for _ in range(base.years)]
    final_co2: list[float] = []
    final_temperature: list[float] = []
    crossing_years: dict[float, list[float]] = {1.5: [], 2.0: []}

    for _ in range(runs):
        sampled = {
            parameter: generator.uniform(lower, upper)
            for parameter, (lower, upper) in ranges.items()
        }
        sampled_config = replace(base, **sampled)
        report = run_simulation(sampled_config)
        for index, row in enumerate(report.records):
            co2_by_year[index].append(row.co2_ppm)
            temperature_by_year[index].append(row.temperature_anomaly_c)

        final = report.records[-1]
        final_co2.append(final.co2_ppm)
        final_temperature.append(final.temperature_anomaly_c)
        for threshold in crossing_years:
            crossing = (
                base.start_year
                if base.initial_temperature_anomaly_c >= threshold
                else next(
                    (row.year for row in report.records if row.temperature_anomaly_c >= threshold),
                    None,
                )
            )
            if crossing is not None:
                crossing_years[threshold].append(float(crossing))

    annual = [
        {
            "year": base.start_year + index,
            "co2_ppm": _summary(co2_by_year[index]),
            "temperature_anomaly_c": _summary(temperature_by_year[index]),
        }
        for index in range(base.years)
    ]
    threshold_summary = {}
    for threshold, years_reached in crossing_years.items():
        threshold_summary[str(threshold)] = {
            "attainment_frequency": len(years_reached) / runs,
            "runs_reaching_threshold": len(years_reached),
            "median_crossing_year_among_reaching_runs": (
                _percentile(years_reached, 50.0) if years_reached else None
            ),
        }

    return {
        "analysis": "parameter_range_ensemble",
        "model_version": MODEL_VERSION,
        "model_notice": MODEL_NOTICE,
        "analysis_notice": ANALYSIS_NOTICE,
        "method": "independent uniform sampling within each user-specified parameter range",
        "scenario": base.name,
        "seed": seed,
        "runs": runs,
        "simulated_steps": total_steps,
        "parameter_ranges": {
            name: {"min": lower, "max": upper}
            for name, (lower, upper) in ranges.items()
        },
        "terminal_percentiles": {
            "co2_ppm": _summary(final_co2),
            "temperature_anomaly_c": _summary(final_temperature),
        },
        "threshold_attainment": threshold_summary,
        "annual_percentiles": annual,
    }


def run_sensitivity(
    base: ScenarioConfig,
    parameter_ranges: Mapping[str, Any],
    *,
    steps: int = 7,
) -> dict[str, Any]:
    """Run independent one-at-a-time parameter sweeps around a fixed baseline."""
    if not isinstance(base, ScenarioConfig):
        raise TypeError("base must be a ScenarioConfig instance")
    if isinstance(steps, bool) or not isinstance(steps, int):
        raise TypeError("steps must be an integer")
    if not 3 <= steps <= MAX_SENSITIVITY_STEPS:
        raise ValueError(f"steps must be between 3 and {MAX_SENSITIVITY_STEPS}")

    ranges = validate_parameter_ranges(base, parameter_ranges)
    evaluations = steps * len(ranges)
    if evaluations > MAX_SENSITIVITY_EVALUATIONS:
        raise ValueError(
            f"sensitivity analysis exceeds the evaluation budget "
            f"({evaluations}; maximum {MAX_SENSITIVITY_EVALUATIONS})"
        )

    baseline = _terminal_metrics(base)
    sweeps = []
    for parameter, (lower, upper) in ranges.items():
        points = []
        for index in range(steps):
            value = lower + (upper - lower) * index / (steps - 1)
            tested = replace(base, **{parameter: value})
            metrics = _terminal_metrics(tested)
            points.append(
                {
                    "parameter_value": value,
                    "final_co2_ppm": metrics["final_co2_ppm"],
                    "final_temperature_anomaly_c": metrics["final_temperature_anomaly_c"],
                    "delta_co2_ppm_vs_baseline": (
                        metrics["final_co2_ppm"] - baseline["final_co2_ppm"]
                    ),
                    "delta_temperature_c_vs_baseline": (
                        metrics["final_temperature_anomaly_c"]
                        - baseline["final_temperature_anomaly_c"]
                    ),
                }
            )
        temperature_values = [point["final_temperature_anomaly_c"] for point in points]
        co2_values = [point["final_co2_ppm"] for point in points]
        sweeps.append(
            {
                "parameter": parameter,
                "range": {"min": lower, "max": upper},
                "temperature_spread_c": max(temperature_values) - min(temperature_values),
                "co2_spread_ppm": max(co2_values) - min(co2_values),
                "points": points,
            }
        )

    sweeps.sort(key=lambda item: (-item["temperature_spread_c"], item["parameter"]))
    return {
        "analysis": "one_at_a_time_sensitivity",
        "model_version": MODEL_VERSION,
        "model_notice": MODEL_NOTICE,
        "analysis_notice": (
            ANALYSIS_NOTICE
            + " One-at-a-time sweeps vary one parameter while holding all other inputs fixed; "
            "they do not estimate interactions or causal effects."
        ),
        "scenario": base.name,
        "steps_per_parameter": steps,
        "evaluations": evaluations,
        "baseline": baseline,
        "impact_ranking_by_temperature_spread": [
            item["parameter"] for item in sweeps
        ],
        "sweeps": sweeps,
    }


def compare_scenarios(configurations: Sequence[ScenarioConfig]) -> dict[str, Any]:
    """Compare 2–25 scenarios with identical start years and simulation horizons."""
    if isinstance(configurations, (str, bytes)) or not isinstance(configurations, Sequence):
        raise TypeError("scenarios must be a sequence of ScenarioConfig objects")
    if not 2 <= len(configurations) <= 25:
        raise ValueError("scenario comparison requires between 2 and 25 scenarios")
    if any(not isinstance(config, ScenarioConfig) for config in configurations):
        raise TypeError("every scenario must be a ScenarioConfig instance")

    names = [config.name for config in configurations]
    if len(set(names)) != len(names):
        raise ValueError("scenario names must be unique")
    horizons = {(config.start_year, config.years) for config in configurations}
    if len(horizons) != 1:
        raise ValueError("scenarios must share the same start_year and years for comparison")

    results = [_terminal_metrics(config) for config in configurations]
    ranking = sorted(
        results,
        key=lambda item: (item["final_temperature_anomaly_c"], item["scenario"]),
    )
    return {
        "analysis": "aligned_scenario_comparison",
        "model_version": MODEL_VERSION,
        "model_notice": MODEL_NOTICE,
        "analysis_notice": (
            ANALYSIS_NOTICE
            + " Rankings are descriptive outputs for the selected assumptions, "
            "not recommendations or evidence that one policy is preferable."
        ),
        "common_start_year": configurations[0].start_year,
        "common_horizon_years": configurations[0].years,
        "scenarios": results,
        "ranking_by_final_temperature_ascending": [
            item["scenario"] for item in ranking
        ],
    }
