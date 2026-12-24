import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV = {**os.environ, "PYTHONPATH": str(ROOT / "src")}


class AdvancedCliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "pesif", *map(str, args)],
            cwd=ROOT,
            env=ENV,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_ensemble_command_emits_reproducible_metadata(self):
        result = self.run_cli(
            "ensemble",
            "--scenario", ROOT / "examples/reference_scenario.json",
            "--ranges", ROOT / "examples/uncertainty_profile.json",
            "--runs", "12",
            "--seed", "77",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["analysis"], "parameter_range_ensemble")
        self.assertEqual(payload["runs"], 12)
        self.assertEqual(payload["seed"], 77)

    def test_sensitivity_command_emits_sweeps(self):
        result = self.run_cli(
            "sensitivity",
            "--scenario", ROOT / "examples/reference_scenario.json",
            "--ranges", ROOT / "examples/uncertainty_profile.json",
            "--steps", "3",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["analysis"], "one_at_a_time_sensitivity")
        self.assertEqual(payload["evaluations"], 15)

    def test_compare_command_emits_ranked_portfolio(self):
        result = self.run_cli(
            "compare", "--scenarios", ROOT / "examples/scenario_set.json"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["analysis"], "aligned_scenario_comparison")
        self.assertEqual(len(payload["scenarios"]), 3)
        self.assertEqual(len(payload["ranking_by_final_temperature_ascending"]), 3)

    def test_analysis_output_cannot_overwrite_input(self):
        scenario = ROOT / "examples/reference_scenario.json"
        result = self.run_cli(
            "ensemble",
            "--scenario", scenario,
            "--ranges", ROOT / "examples/uncertainty_profile.json",
            "--runs", "5",
            "--output", scenario,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("must not overwrite", result.stderr)
        self.assertIn("Reference scenario", scenario.read_text(encoding="utf-8"))

    def test_invalid_portfolio_shape_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "portfolio.json"
            path.write_text('{"not": "an array"}', encoding="utf-8")
            result = self.run_cli("compare", "--scenarios", path)
        self.assertEqual(result.returncode, 2)
        self.assertIn("must contain an array", result.stderr)


if __name__ == "__main__":
    unittest.main()
