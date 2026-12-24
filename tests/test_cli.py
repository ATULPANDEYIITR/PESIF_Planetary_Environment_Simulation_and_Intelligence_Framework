import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
ENV = {**os.environ, "PYTHONPATH": str(ROOT / "src")}


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "pesif", *map(str, args)],
            cwd=ROOT,
            env=ENV,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_json_report_has_model_notice_and_records(self):
        result = self.run_cli(
            "--scenario", ROOT / "examples/reference_scenario.json", "--format", "json"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["scenario"]["name"], "Reference scenario")
        self.assertEqual(len(payload["records"]), 30)
        self.assertIn("not calibrated forecasts", payload["model"]["notice"])

    def test_csv_report_has_header_and_rows(self):
        result = self.run_cli("--format", "csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.startswith("year,emissions_gtco2,"))
        self.assertEqual(len(result.stdout.strip().splitlines()), 31)

    def test_invalid_json_is_a_clean_error(self):
        with tempfile.TemporaryDirectory() as directory:
            scenario = Path(directory) / "invalid.json"
            scenario.write_text("{not-json", encoding="utf-8")
            result = self.run_cli("--scenario", scenario)
        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid JSON", result.stderr)

    def test_output_does_not_overwrite_scenario_file(self):
        scenario = ROOT / "examples/reference_scenario.json"
        result = self.run_cli("--scenario", scenario, "--output", scenario)
        self.assertEqual(result.returncode, 2)
        self.assertIn("must not overwrite", result.stderr)

    def test_file_output_is_written(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "nested" / "report.csv"
            result = self.run_cli("--output", destination)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(destination.is_file())
            self.assertTrue(destination.read_text(encoding="utf-8").startswith("year,"))


if __name__ == "__main__":
    unittest.main()
