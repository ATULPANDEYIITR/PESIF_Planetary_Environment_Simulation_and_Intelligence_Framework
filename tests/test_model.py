import math
import unittest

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


if __name__ == "__main__":
    unittest.main()
