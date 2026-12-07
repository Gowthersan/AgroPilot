"""Regression contracts for curation exclusions and portable reading."""
import csv
import io
import json
from hashlib import sha256
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

from PIL import Image, UnidentifiedImageError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/datasets"))
from assemble_unified import build, format_record
from kaggle_loader import load_samples
from package_unified import package
from unified_quality import assign_leakage_groups, exact_exclusions, perceptual_candidates
from verify_unified import verify_exact_conflicts, verify_perceptual_completeness


def record(identifier, label="maize:healthy", **changes):
    return {
        "id": identifier, "class_key": label,
        "source_sha256": identifier, "image_sha256": identifier,
        "source_eligible": True, "quality_status": "decoded", "variant": "color",
        "dhash": "0000000000000000", "source": "fixture", **changes,
    }


class UnifiedDatasetTests(unittest.TestCase):
    def test_ineligible_source_conflict_excludes_entire_exact_component(self):
        rows = [record("a"), record("b", source_sha256="a", source_eligible=False),
                record("c", "cassava:healthy", image_sha256="b")]
        exact_exclusions(rows)
        self.assertFalse(any(r["eligible_primary"] for r in rows))
        self.assertTrue(all(r["label_conflict"] for r in rows))
        verify_exact_conflicts(rows)
        rows[0]["label_conflict"] = False
        with self.assertRaisesRegex(ValueError, "conflict flags"):
            verify_exact_conflicts(rows)

    def test_duplicate_keeps_one_eligible_color_record(self):
        rows = [record("a", source_eligible=False, variant="grayscale"),
                record("b", source_sha256="a"), record("c", source_sha256="a")]
        exact_exclusions(rows)
        self.assertEqual([r["id"] for r in rows if r["eligible_primary"]], ["b"])
        self.assertEqual(rows[2]["duplicate_of"], "b")

    def test_perceptual_search_boundary_and_derivative_transitivity(self):
        rows = [record("a", dhash="0000000000000000", derivative_group_id="leaf"),
                record("b", "cassava:healthy", dhash="000000000000000f"),
                record("c", dhash="000000000000001f"),
                record("d", dhash="ffffffffffffffff", derivative_group_id="leaf")]
        exact_exclusions(rows)
        pairs = perceptual_candidates(rows)
        found = {(p["left"], p["right"]): p["distance"] for p in pairs}
        self.assertEqual(found, {("a", "b"): 4, ("b", "c"): 1})
        verify_perceptual_completeness(rows, pairs)
        with self.assertRaisesRegex(ValueError, "Missing"):
            verify_perceptual_completeness(rows, pairs[:-1])
        assign_leakage_groups(rows, pairs)
        self.assertEqual(len({r["leakage_group_id"] for r in rows}), 1)

    def test_plant_identity_is_scoped_to_source_and_kept_together(self):
        rows = [record("a", plant_id="plant"), record("b", plant_id="plant"),
                record("c", plant_id="plant", source="another-source")]
        exact_exclusions(rows)
        assign_leakage_groups(rows, [])
        self.assertEqual(rows[0]["leakage_group_id"], rows[1]["leakage_group_id"])
        self.assertNotEqual(rows[0]["leakage_group_id"], rows[2]["leakage_group_id"])

    def test_formatting_preserves_aspect_ratio_and_rejects_corruption(self):
        source = io.BytesIO()
        Image.new("RGB", (100, 50), "red").save(source, format="PNG")
        row = {"id": "image", "crop": "cassava", "label": "healthy"}
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            result = format_record((row, source.getvalue(), False), root, {"cassava:healthy": 10})
            with Image.open(root / result["image"]) as image:
                self.assertEqual((image.size, image.mode), ((256, 256), "RGB"))
                self.assertLess(max(image.getpixel((128, 0))), 15)
                self.assertGreater(image.getpixel((128, 128))[0], 240)
            with self.assertRaises(UnidentifiedImageError):
                format_record((row, b"broken", False), root, {"cassava:healthy": 10})

    def test_loader_is_portable_and_rejects_escape(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "leaf.jpg").write_bytes(b"image")
            fields = ["id", "image", "crop", "class_id", "recommended_use"]
            with (root / "primary.csv").open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields)
                writer.writeheader()
                writer.writerow(dict(zip(fields, ["a", "leaf.jpg", "cassava", 10, "development"])))
            samples = load_samples(root, crop="cassava")
            self.assertEqual(samples[0]["image_path"], str((root / "leaf.jpg").resolve()))
            self.assertEqual(samples[0]["class_id"], 10)
            text = (root / "primary.csv").read_text().replace("leaf.jpg", "../outside.jpg")
            (root / "primary.csv").write_text(text)
            with self.assertRaisesRegex(ValueError, "unsafe"):
                load_samples(root)

    def test_release_cannot_be_overwritten_or_escape_version_root(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "v1").mkdir()
            with self.assertRaises(FileExistsError):
                build("v1", root)
            with self.assertRaises(ValueError):
                build("../escape", root)

    def test_package_preserves_relative_files_and_blocks_tampering(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "v1"
            root.mkdir()
            (root / "images").mkdir()
            image = root / "images/a.jpg"
            image.write_bytes(b"fixture-image")
            row = {"image": "images/a.jpg", "image_sha256": sha256(image.read_bytes()).hexdigest()}
            manifest = root / "manifest.jsonl"
            manifest.write_text(json.dumps(row) + "\n")
            release = {"files_sha256": {"manifest.jsonl": sha256(manifest.read_bytes()).hexdigest()}}
            (root / "release.json").write_text(json.dumps(release))
            package(root)
            with zipfile.ZipFile(root.with_suffix(".zip")) as archive:
                self.assertEqual(set(archive.namelist()), {"release.json", "manifest.jsonl", "images/a.jpg"})
                self.assertEqual(archive.read("images/a.jpg"), b"fixture-image")
            with self.assertRaises(FileExistsError):
                package(root)
            moved = root.with_name("v2")
            root.rename(moved)
            (moved / "images/a.jpg").write_bytes(b"tampered")
            with self.assertRaisesRegex(ValueError, "changed release"):
                package(moved)


if __name__ == "__main__":
    unittest.main()
