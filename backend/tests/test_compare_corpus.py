import importlib.util
import tempfile
import unittest
from pathlib import Path

HAS_RUNTIME = all(importlib.util.find_spec(name) for name in ("torch", "torchvision"))


@unittest.skipUnless(HAS_RUNTIME, "PyTorch and torchvision are required")
class CompareCorpusTests(unittest.TestCase):
    def setUp(self):
        from scripts.compare_corpus import load_rows, summarize
        self.load_rows, self.summarize = load_rows, summarize

    def test_unmapped_predictions_are_errors(self):
        result = self.summarize(["a", "a", "b"], ["a", None, "a"], ["a", "b"])
        self.assertAlmostEqual(result["accuracy"], 1 / 3)
        self.assertEqual(result["confusion_matrix"]["a"]["unmapped"], 1)
        self.assertEqual(result["per_class"]["b"]["recall"], 0)

    def test_same_cohort_excludes_unmapped_truth_and_rejects_duplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "leaf.jpg").write_bytes(b"image")
            manifest = root / "samples.csv"
            manifest.write_text("id,image,class_key\n1,leaf.jpg,maize:healthy\n"
                                "2,leaf.jpg,maize:rust_unspecified\n", encoding="utf-8")
            rows, excluded = self.load_rows(manifest, root, {"maize:healthy"}, "maize:")
            self.assertEqual([row[0] for row in rows], ["1"])
            self.assertEqual(excluded, {"maize:rust_unspecified": 1})
            manifest.write_text("id,image,class_key\n1,leaf.jpg,maize:healthy\n"
                                "1,leaf.jpg,maize:healthy\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                self.load_rows(manifest, root, {"maize:healthy"}, "maize:")
