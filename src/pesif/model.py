"""Validated configuration and deterministic illustrative simulation model."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from typing import Any

MODEL_NAME = "PESIF illustrative carbon-temperature model"
MODEL_VERSION = "0.3.0"
MODEL_NOTICE = (
    "Educational scenario model only. Results are not calibrated forecasts, "
    "measurements, policy assessments, or operational climate projections."
)


@dataclass(frozen=True, slots=True)
class ScenarioConfig:
    """Inputs for one annual-step scenario projection."""

    name: str = "Reference scenario"
    start_year: int = 2025
    years: int = 30
    initial_co2_ppm: float = 420.0
    preindustrial_co2_ppm: float = 280.0
    initial_temperature_anomaly_c: float = 1.2
    annual_emissions_gtco2: float = 40.0
    annual_emissions_growth_rate: float = -0.02
    sink_fraction_of_excess_co2: float = 0.015
    equilibrium_climate_sensitivity_c: float = 3.0
    temperature_adjustment_fraction: float = 0.05
    co2_per_ppm_gtco2: float = 7.81

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip() or len(self.name) > 120:
            raise ValueError("name must be a non-empty string of at most 120 characters")
        if isinstance(self.start_year, bool) or not isinstance(self.start_year, int):
            raise TypeError("start_year must be an integer")
        if not 0 <= self.start_year <= 9999:
            raise ValueError("start_year must be between 0 and 9999")
        if isinstance(self.years, bool) or not isinstance(self.years, int):
            raise TypeError("years must be an integer")
        if not 1 <= self.years <= 500:
            raise ValueError("years must be between 1 and 500")
        if self.start_year + self.years - 1 > 9999:
            raise ValueError("start_year plus years exceeds the supported calendar range")

        self._number("initial_co2_ppm", self.initial_co2_ppm, minimum=0.0, inclusive=False)
        self._number("preindustrial_co2_ppm", self.preindustrial_co2_ppm, minimum=0.0, inclusive=False)
        if self.initial_co2_ppm < self.preindustrial_co2_ppm:
            raise ValueError("initial_co2_ppm must be at least preindustrial_co2_ppm")
        self._number("initial_temperature_anomaly_c", self.initial_temperature_anomaly_c, -5.0, 20.0)
        self._number("annual_emissions_gtco2", self.annual_emissions_gtco2, 0.0)
        self._number("annual_emissions_growth_rate", self.annual_emissions_growth_rate, -1.0, 1.0)
        self._number("sink_fraction_of_excess_co2", self.sink_fraction_of_excess_co2, 0.0, 1.0, upper_inclusive=False)
        self._number("equilibrium_climate_sensitivity_c", self.equilibrium_climate_sensitivity_c, 0.0, 10.0, inclusive=False)
        self._number("temperature_adjustment_fraction", self.temperature_adjustment_fraction, 0.0, 1.0, inclusive=False)
        self._number("co2_per_ppm_gtco2", self.co2_per_ppm_gtco2, 0.0, inclusive=False)

    @staticmethod
    def _number(
        field: str,
        value: Any,
        minimum: float | None = None,
        maximum: float | None = None,
        *,
        inclusive: bool = True,
        upper_inclusive: bool = True,
    ) -> None:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{field} must be a finite number")
        if not math.isfinite(float(value)):
            raise ValueError(f"{field} must be a finite number")
        if minimum is not None and (value < minimum or (not inclusive and value == minimum)):
            operator = "greater than" if not inclusive else "at least"
            raise ValueError(f"{field} must be {operator} {minimum}")
        if maximum is not None and (value > maximum or (not upper_inclusive and value == maximum)):
            operator = "less than" if not upper_inclusive else "at most"
            raise ValueError(f"{field} must be {operator} {maximum}")

    @classmethod
    def from_mapping(cls, values: Mapping[str, Any]) -> ScenarioConfig:
        """Create a config while rejecting misspelled or unsupported fields."""
        if not isinstance(values, Mapping):
            raise TypeError("scenario JSON must contain an object")
        allowed = set(cls.__dataclass_fields__)
        unknown = sorted(set(values) - allowed)
        if unknown:
            raise ValueError(f"unknown scenario field(s): {', '.join(unknown)}")
        try:
            return cls(**dict(values))
        except TypeError as exc:
            raise ValueError(f"invalid scenario configuration: {exc}") from exc


@dataclass(frozen=True, slots=True)
class YearResult:
    year: int
    emissions_gtco2: float
    sink_gtco2: float
    net_emissions_gtco2: float
    co2_ppm: float
    equilibrium_temperature_anomaly_c: float
    temperature_anomaly_c: float


@dataclass(frozen=True, slots=True)
class SimulationReport:
    scenario: ScenarioConfig
    records: tuple[YearResult, ...]
    insights: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "model": {"name": MODEL_NAME, "version": MODEL_VERSION, "notice": MODEL_NOTICE},
            "scenario": asdict(self.scenario),
            "records": [asdict(record) for record in self.records],
            "insights": list(self.insights),
        }


def _build_insights(config: ScenarioConfig, records: tuple[YearResult, ...]) -> tuple[str, ...]:
    final = records[-1]
    co2_change = final.co2_ppm - config.initial_co2_ppm
    temperature_change = final.temperature_anomaly_c - config.initial_temperature_anomaly_c
    messages = [
        f"Atmospheric CO2 changes by {co2_change:+.2f} ppm over {config.years} simulated years.",
        f"Temperature anomaly changes by {temperature_change:+.2f} °C in this simplified model.",
    ]
    for threshold in (1.5, 2.0):
        if config.initial_temperature_anomaly_c >= threshold:
            messages.append(f"The initial temperature anomaly is already at or above {threshold:.1f} °C.")
            continue
        crossing = next((row.year for row in records if row.temperature_anomaly_c >= threshold), None)
        if crossing is None:
            messages.append(f"The {threshold:.1f} °C threshold is not reached within this scenario horizon.")
        else:
            messages.append(f"The modelled temperature anomaly first reaches {threshold:.1f} °C in {crossing}.")
    return tuple(messages)


def run_simulation(config: ScenarioConfig) -> SimulationReport:
    """Run a deterministic, annual-step illustrative carbon/temperature scenario."""
    if not isinstance(config, ScenarioConfig):
        raise TypeError("config must be a ScenarioConfig instance")

    co2 = float(config.initial_co2_ppm)
    temperature = float(config.initial_temperature_anomaly_c)
    records: list[YearResult] = []

    for offset in range(config.years):
        emissions = config.annual_emissions_gtco2 * ((1.0 + config.annual_emissions_growth_rate) ** offset)
        sink = max(co2 - config.preindustrial_co2_ppm, 0.0) * config.co2_per_ppm_gtco2 * config.sink_fraction_of_excess_co2
        net_emissions = emissions - sink
        co2 = max(config.preindustrial_co2_ppm, co2 + net_emissions / config.co2_per_ppm_gtco2)
        equilibrium = config.equilibrium_climate_sensitivity_c * math.log2(co2 / config.preindustrial_co2_ppm)
        temperature += config.temperature_adjustment_fraction * (equilibrium - temperature)

        values = (emissions, sink, net_emissions, co2, equilibrium, temperature)
        if not all(math.isfinite(value) for value in values):
            raise ArithmeticError("simulation produced a non-finite result; reduce scenario magnitude or horizon")
        records.append(
            YearResult(
                year=config.start_year + offset,
                emissions_gtco2=emissions,
                sink_gtco2=sink,
                net_emissions_gtco2=net_emissions,
                co2_ppm=co2,
                equilibrium_temperature_anomaly_c=equilibrium,
                temperature_anomaly_c=temperature,
            )
        )

    immutable_records = tuple(records)
    return SimulationReport(config, immutable_records, _build_insights(config, immutable_records))
