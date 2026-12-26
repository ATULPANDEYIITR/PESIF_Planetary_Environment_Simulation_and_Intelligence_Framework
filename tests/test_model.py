import json
import math
import unittest
from pathlib import Path

from pesif.model import ScenarioConfig, run_simulation


class ScenarioConfigTests(unittest.TestCase):
    def test_defaults_are_valid(self):
        config = ScenarioConfig()
        self.assertEqual(config.years, 30)
        self.assertEqual(config.start_year, 2025)

    def test_unknown_fields_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown scenario field"):
            ScenarioConfig.from_mapping({"annual_emission_gtco2": 12})

    def test_boolean_is_not_accepted_as_number_or_integer(self):
        with self.assertRaisesRegex(TypeError, "years must be an integer"):
            ScenarioConfig(years=True)
        with self.assertRaisesRegex(TypeError, "annual_emissions_gtco2 must be a finite number"):
            ScenarioConfig(annual_emissions_gtco2=True)

    def test_non_object_scenario_mapping_is_rejected(self):
        with self.assertRaisesRegex(TypeError, "scenario JSON must contain an object"):
            ScenarioConfig.from_mapping([])

    def test_non_finite_values_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "finite number"):
            ScenarioConfig(annual_emissions_gtco2=math.inf)

    def test_invalid_horizon_and_ranges_are_rejected(self):
        for kwargs in (
            {"years": 0},
            {"years": 501},
            {"sink_fraction_of_excess_co2": 1.0},
            {"initial_co2_ppm": 250.0},
            {"annual_emissions_growth_rate": 1.1},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                ScenarioConfig(**kwargs)


class SimulationTests(unittest.TestCase):
    def test_simulation_is_deterministic_and_has_expected_length(self):
        config = ScenarioConfig(years=5)
        first = run_simulation(config)
        second = run_simulation(config)
        self.assertEqual(first, second)
        self.assertEqual(len(first.records), 5)
        self.assertEqual(first.records[0].year, config.start_year)
        self.assertEqual(first.records[-1].year, config.start_year + 4)

    def test_positive_emissions_increase_co2_in_reference_case(self):
        report = run_simulation(ScenarioConfig(years=10, annual_emissions_gtco2=40.0))
        self.assertGreater(report.records[-1].co2_ppm, report.scenario.initial_co2_ppm)

    def test_zero_emissions_allow_modelled_sink_to_reduce_co2(self):
        report = run_simulation(ScenarioConfig(years=5, annual_emissions_gtco2=0.0))
        self.assertLess(report.records[-1].co2_ppm, report.scenario.initial_co2_ppm)

    def test_report_contains_threshold_insights(self):
        report = run_simulation(ScenarioConfig(years=1, initial_temperature_anomaly_c=1.6))
        self.assertTrue(any("already at or above 1.5" in note for note in report.insights))

    def test_outputs_are_finite(self):
        report = run_simulation(ScenarioConfig(years=20))
        for record in report.records:
            for value in (
                record.emissions_gtco2,
                record.sink_gtco2,
                record.co2_ppm,
                record.equilibrium_temperature_anomaly_c,
                record.temperature_anomaly_c,
            ):
                self.assertTrue(math.isfinite(value))



    def test_reference_fixture_matches_locked_model_checkpoints(self):
        fixture_path = Path(__file__).parent / "fixtures" / "model_reference_v1.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        config = ScenarioConfig.from_mapping(fixture["scenario"])
        report = run_simulation(config)

        for checkpoint in fixture["checkpoints"]:
            record = report.records[checkpoint["offset"]]
            self.assertEqual(record.year, checkpoint["year"])
            for field in (
                "emissions_gtco2",
                "co2_ppm",
                "equilibrium_temperature_anomaly_c",
                "temperature_anomaly_c",
            ):
                with self.subTest(year=record.year, field=field):
                    self.assertTrue(
                        math.isclose(
                            getattr(record, field),
                            checkpoint[field],
                            rel_tol=1e-12,
                            abs_tol=1e-10,
                        )
                    )

    def test_temperature_adjustment_does_not_overshoot_equilibrium(self):
        config = ScenarioConfig(years=30, temperature_adjustment_fraction=0.2)
        report = run_simulation(config)
        previous_temperature = config.initial_temperature_anomaly_c

        for record in report.records:
            lower = min(previous_temperature, record.equilibrium_temperature_anomaly_c)
            upper = max(previous_temperature, record.equilibrium_temperature_anomaly_c)
            self.assertGreaterEqual(record.temperature_anomaly_c, lower - 1e-12)
            self.assertLessEqual(record.temperature_anomaly_c, upper + 1e-12)
            previous_temperature = record.temperature_anomaly_c

if __name__ == "__main__":
    unittest.main()
