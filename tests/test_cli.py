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
        return subprocess.run([sys.executable, "-m", "pesif", *map(str, args)], cwd=ROOT,
                              env=ENV, text=True, capture_output=True, check=False)

    def test_json_report_has_model_notice_and_records(self):
        result = self.run_cli("--scenario", ROOT / "examples/reference_scenario.json", "--format", "json")
        self.assertEqual(result.­ën®w(uí+zË¥¶Ë]zºék)hi