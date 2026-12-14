import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import reference_regression as reference


class ReferenceRegressionTests(unittest.TestCase):
    def test_changed_prediction_fails(self):
        row = {key: key for key in reference.KEYS}
        rows = [dict(row, expected={"label": "expected", "confidence": 0.9}) for _ in range(54)]
        payload = {"schema": 1, "split": "validation", "samples": rows}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "reference.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            with patch.object(reference, "REFERENCE", path), patch.object(reference, "select_rows", return_value=[row] * 54), \
                    patch.object(reference, "run", return_value=[{"label": "changed", "confidence": 0.9}] * 54), \
                    patch("sys.argv", ["reference_regression.py"]):
                with self.assertRaisesRegex(AssertionError, "Inference regression"):
                    reference.main()


if __name__ == "__main__":
    unittest.main()
