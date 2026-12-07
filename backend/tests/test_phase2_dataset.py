"""Curation and partition contracts protecting future evaluation from leakage."""
import copy
import csv
import json
from pathlib import Path
import random
import sys
import tempfile
import unittest

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/datasets"))
from kaggle_loader import load_samples
from phase2_curation import curate
from phase2_quality import hash_pairs, inspect_image
from phase2_split import assign_splits, verify_split_contract
from unified_sources import file_sha256
from verify_phase2 import audit_partitions


def sample(identifier, **changes):
    return {"id": identifier, "leakage_group_id": identifier, "class_key": "cassava:healthy",
            "source_sha256": identifier, "image_sha256": identifier, "source": "fixture",
            "exact_group_id": identifier, "eligible_primary": True, "recommended_use": "development",
            "quality_status": "decoded", "domain": "in_domain", "exclusion_reasons": [], **changes}


class Phase2DatasetTests(unittest.TestCase):
    def test_partition_is_grouped_reproducible_and_respects_source_test(self):
        rows = [sample(str(n), leakage_group_id=str(n // 2)) for n in range(100)]
        rows += [sample("pv", recommended_use="pretraining"),
                 sample("official", source="plantdoc", original_split="test"),
                 sample("ood", domain="out_of_domain", class_key="ood:non_leaf")]
        other = copy.deepcopy(list(reversed(rows)))
        counts = assign_splits(rows)
        assign_splits(other)
        self.assertEqual({r["id"]: r["split"] for r in rows}, {r["id"]: r["split"] for r in other})
        self.assertEqual(rows[-3]["split"], "pretrain")
        self.assertEqual(rows[-2]["split"], "test")
        self.assertTrue(rows[-1]["split"].startswith("ood_"))
        self.assertTrue(65 <= counts["train"] <= 75)
        verify_split_contract(rows)
        audit_partitions(rows)
        rows[0]["split"] = "test" if rows[1]["split"] != "test" else "train"
        with self.assertRaisesRegex(ValueError, "cross partitions"):
            audit_partitions(rows)

    def test_incompatible_group_is_quarantined(self):
        for extra in ({"source": "plantdoc", "original_split": "test"}, {"domain": "out_of_domain"}):
            with self.subTest(extra=extra):
                rows = [sample("a", leakage_group_id="family", recommended_use="pretraining"),
                        sample("b", leakage_group_id="family", **extra)]
                assign_splits(rows)
                self.assertFalse(any(r["eligible_primary"] for r in rows))
                self.assertTrue(all(r["split"] == "excluded" for r in rows))
                self.assertIn("conflicting_split_constraints", rows[0]["exclusion_reasons"])
                audit_partitions(rows)

    def test_independent_audit_rejects_disease_in_ood_and_pretraining_in_test(self):
        for row in (sample("a", split="ood_test"), sample("b", recommended_use="pretraining", split="test")):
            with self.subTest(row=row):
                with self.assertRaises(ValueError):
                    audit_partitions([row])

    def test_visual_duplicate_conflict_is_excluded_without_relabeling(self):
        rows = [sample("a"), sample("b", class_key="cassava:bacterial_blight")]
        decisions = [{"left": "a", "right": "b", "decision": "duplicate"}]
        curate(rows, [], decisions, decisions)
        self.assertFalse(any(r["eligible_primary"] for r in rows))
        self.assertEqual(rows[1]["class_key"], "cassava:bacterial_blight")
        self.assertIn("perceptual_label_conflict", rows[0]["exclusion_reasons"])

    def test_uncertain_pair_is_grouped_but_not_deleted(self):
        rows = [sample("a"), sample("b")]
        pairs = [{"left": "a", "right": "b", "decision": "uncertain"}]
        curate(rows, [], pairs, pairs)
        self.assertTrue(all(r["eligible_primary"] for r in rows))
        self.assertEqual(rows[0]["leakage_group_id"], rows[1]["leakage_group_id"])

    def test_phash_candidates_match_exhaustive_radius_search(self):
        generator = random.Random(42)
        values = [generator.getrandbits(64) for _ in range(80)]
        values += [values[0] ^ 63, values[0] ^ 127]
        rows = [{"id": str(n), "phash": f"{v:016x}"} for n, v in enumerate(values)]
        expected = {(str(i), str(j)) for j in range(len(values)) for i in range(j)
                    if (values[i] ^ values[j]).bit_count() <= 6}
        self.assertEqual({(p["left"], p["right"]) for p in hash_pairs(rows)}, expected)

    def test_flat_image_is_flagged_and_changed_source_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            image = root / "flat.jpg"
            Image.new("RGB", (256, 256), "black").save(image)
            row = sample("flat", image="flat.jpg", image_sha256=file_sha256(image),
                         original_width=256, original_height=256)
            result = inspect_image(root, row)
            self.assertTrue(result["automatic_unusable"])
            image.write_bytes(b"corrupt")
            with self.assertRaisesRegex(ValueError, "Source changed"):
                inspect_image(root, row)

    def test_loader_selects_split_and_keeps_ood_out_of_disease_samples(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "image.jpg").write_bytes(b"fixture")
            fields = ["id", "image", "domain", "class_id", "split"]
            with (root / "primary.csv").open("w", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields)
                writer.writeheader()
                writer.writerows([dict(zip(fields, ["a", "image.jpg", "in_domain", "10", "train"])),
                                  dict(zip(fields, ["b", "image.jpg", "out_of_domain", "", "ood_test"]))])
            self.assertEqual([r["id"] for r in load_samples(root, split="train")], ["a"])
            self.assertEqual([r["id"] for r in load_samples(root)], ["a"])
            ood = load_samples(root, domain="out_of_domain", split="ood_test")
            self.assertIsNone(ood[0]["class_id"])


if __name__ == "__main__":
    unittest.main()
