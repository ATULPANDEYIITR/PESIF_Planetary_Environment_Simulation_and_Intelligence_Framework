import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from pesif.io import (
    ensure_output_does_not_overwrite_inputs,
    load_json,
    write_text_atomic,
)


class StrictJsonTests(unittest.TestCase):
    def test_duplicate_keys_are_rejected_in_nested_objects(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "duplicate.json"
            source.write_text('{"profile": {"min": 1, "min": 2}}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate JSON object key"):
                load_json(source)

    def test_non_finite_and_non_standard_numbers_are_rejected(self):
        for payload in ('{"value": 1e999}', '{"value": NaN}', '{"value": Infinity}'):
            with self.subTest(payload=payload), tempfile.TemporaryDirectory() as directory:
                source = Path(directory) / "invalid-number.json"
                source.write_text(payload, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "invalid JSON"):
                    load_json(source)


class AtomicReportTests(unittest.TestCase):
    def test_atomic_write_creates_nested_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "nested" / "report.json"
            write_text_atomic(output, '{"ok": true}\n')
            self.assertEqual(output.read_text(encoding="utf-8"), '{"ok": true}\n')

    def test_failed_replace_preserves_previous_report_and_cleans_temporary_file(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "report.json"
            output.write_text("previous report", encoding="utf-8")
            with patch("pesif.io.os.replace", side_effect=OSError("simulated failure")), self.assertRaisesRegex(
                OSError, "simulated failure"
            ):
                write_text_atomic(output, "new report")
            self.assertEqual(output.read_text(encoding="utf-8"), "previous report")
            self.assertEqual(list(Path(directory).glob(".report.json.*.tmp")), [])

    def test_output_aliases_to_an_input_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.json"
            alias = Path(directory) / "alias.json"
            source.write_text("{}", encoding="utf-8")
            try:
                os.link(source, alias)
            except (OSError, NotImplementedError):
                self.skipTest("hard links are unavailable in this environment")
            with self.assertRaisesRegex(ValueError, "must not overwrite"):
                ensure_output_does_not_overwrite_inputs(alias, [source])


if __name__ == "__main__":
    unittest.main()
