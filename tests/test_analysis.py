import unittest

import pesif


RANGES = {
    "annual_emissions_gtco2": {"min": 30.0, "max": 45.0},
    "annual_emissions_growth_rate": {"min": -0.06, "max": -0.01},
    "sink_fraction_of_excess_co2": {"min": 0.01, "max": 0.02},
    "equilibrium_climate_sensitivity_c": {"min": 2.0, "max": 4.0},
    "temperature_adjustment_fraction": {"min": 0.03, "max": 0.08},
}


class ParameterRangeTests(unittest.TestCase):
    def test_valid_ranges_are_normalized_in_stable_order(self):
        ranges = pesif.validate_parameter_ranges(pesif.ScenarioConfig(), RANGES)
        self.assertEqual(list(ranges), sorted(RANGES))
        self.assertEqual(ranges["annual_emissions_gtco2"], (30.0, 45.0))

    def test_unknown_parameter_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unsupported analysis parameter"):
            pesif.validate_parameter_ranges(
                pesif.ScenarioConfig(), {"years": {"min": 5, "max": 10}}
            )

    def test_missing_range_boundary_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "exactly min and max"):
            pesif.validate_parameter_ranges(
                pesif.ScenarioConfig(), {"annual_emissions_gtco2": {"min": 10}}
            )

    def test_boolean_and_non_finite_boundaries_are_rejected(self):
        with self.assertRaises(TypeError):
            pesif.validate_parameter_ranges(
                pesif.ScenarioConfig(),
                {"annual_emissions_gtco2": {"min": True, "max": 45}},
            )
        with self.assertRaises(ValueError):
            pesif.validate_parameter_ranges(
                pesif.ScenarioConfig(),
                {"annual_emissions_gtco2": {"min": 10, "max": float("inf")}},
            )

    def test_bounds_must_satisfy_the_model_schema(self):
        with self.assertRaises(ValueError):
            pesif.validate_parameter_ranges(
                pesif.ScenarioConfig(),
                {"sink_fraction_of_excess_co2": {"min": 0.0, "max": 1.0}},
            )


class EnsembleTests(unittest.TestCase):
    def test_ensemble_is_reproducible_for_a_fixed_seed(self):
        first = pesif.run_ensemble(pesif.ScenarioConfig(years=8), RANGES, runs=40, seed=19)
        second = pesif.run_ensemble(pesif.ScenarioConfig(years=8), RANGES, runs=40, seed=19)
        self.assertEqual(first, second)
        self.assertEqual(first["seed"], 19)
        self.assertEqual(first["runs"], 40)

    def test_percentiles_are_ordered_and_threshold_frequency_is_bounded(self):
        report = pesif.run_ensemble(pesif.ScenarioConfig(years=6), RANGES, runs=25, seed=5)
        summary = report["terminal_percentiles"]["temperature_anomaly_c"]
        self.assertLessEqual(summary["p05"], summary["p50"])
        self.assertLessEqual(summary["p50"], summary["p95"])
        for threshold in report["threshold_attainment"].values():
            self.assertGreaterEqual(threshold["attainment_frequency"], 0.0)
            self.assertLessEqual(threshold["attainment_frequency"], 1.0)
        self.assertEqual(len(report["annual_percentiles"]), 6)

    def test_compute_budget_is_enforced(self):
        with self.assertRaisesRegex(ValueError, "compute budget"):
            pesif.run_ensemble(pesif.ScenarioConfig(years=500), RANGES, runs=1000)

    def test_initial_threshold_state_counts_as_attained(self):
        config = pesif.ScenarioConfig(years=4, initial_temperature_anomaly_c=1.6)
        report = pesif.run_ensemble(config, RANGES, runs=8, seed=3)
        threshold = report["threshold_attainment"]["1.5"]
        self.assertEqual(threshold["attainment_frequency"], 1.0)
        self.assertEqual(threshold["median_crossing_year_among_reaching_runs"], config.start_year)

    def test_runs_must_be_at_least_two(self):
        with self.assertRaisesRegex(ValueError, "between 2"):
            pesif.run_ensemble(pesif.ScenarioConfig(), RANGES, runs=1)


class SensitivityTests(unittest.TestCase):
    def test_sensitivity_returns_baseline_points_and_impact_order(self):
        report = pesif.run_sensitivity(pesif.ScenarioConfig(years=8), RANGES, steps=5)
        self.assertEqual(report["evaluations"], 25)
        self.assertEqual(len(report["sweeps"]), 5)
        self.assertEqual(len(report["sweeps"][0]["points"]), 5)
        self.assertEqual(
            set(report["impact_ranking_by_temperature_spread"]),
            set(RANGES),
        )
        emissions_sweep = next(
            item for item in report["sweeps"]
            if item["parameter"] == "annual_emissions_gtco2"
        )
        self.assertTrue(all(point["parameter_value"] >= 0 for point in emissions_sweep["points"]))


class ScenarioComparisonTests(unittest.TestCase):
    def test_comparison_requires_aligned_horizons(self):
        scenarios = [
            pesif.ScenarioConfig(name="A", years=10),
            pesif.ScenarioConfig(name="B", years=9),
        ]
        with self.assertRaisesRegex(ValueError, "same start_year and years"):
            pesif.compare_scenarios(scenarios)

    def test_comparison_reports_all_scenarios_and_ranking(self):
        scenarios = [
            pesif.ScenarioConfig(name="Baseline", years=10),
            pesif.ScenarioConfig(
                name="Lower emissions",
                years=10,
                annual_emissions_gtco2=25.0,
                annual_emissions_growth_rate=-0.05,
            ),
        ]
        report = pesif.compare_scenarios(scenarios)
        self.assertEqual(len(report["scenarios"]), 2)
        self.assertEqual(len(report["ranking_by_final_temperature_ascending"]), 2)
        self.assertEqual(report["common_horizon_years"], 10)
        self.assertEqual(report["ranking_by_final_temperature_ascending"][0], "Lower emissions")


if __name__ == "__main__":
    unittest.main()
