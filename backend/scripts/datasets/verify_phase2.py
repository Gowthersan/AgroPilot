"""Independently audit a split release, including hash and group isolation."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
import json
from pathlib import Path

from PIL import Image

from phase2_quality import perceptual_hash
from unified_sources import file_sha256
from verify_unified import verify_image


def read_rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def audit_partitions(records):
    groups = defaultdict(set)
    allowed = {"train", "validation", "test", "pretrain", "ood_validation", "ood_test"}
    for row in records:
        if not row["eligible_primary"]:
            if row["split"] != "excluded":
                raise ValueError("Excluded record used")
            continue
        if row["split"] not in allowed:
            raise ValueError("Invalid split")
        if row["recommended_use"] == "pretraining" and row["split"] != "pretrain":
            raise ValueError("PlantVillage evaluation leakage")
        if (row["domain"] == "out_of_domain") != row["split"].startswith("ood_"):
            raise ValueError("Domain and split disagree")
        if row["source"] == "plantdoc" and row.get("original_split") == "test" and row["split"] != "test":
            raise ValueError("Original test used for training")
        for field in ("leakage_group_id", "source_sha256", "image_sha256", "derivative_group_id",
                      "plot_id", "plant_id", "leaf_id", "session_id"):
            if row.get(field):
                scope = row["source"] if field in ("plot_id", "plant_id", "leaf_id", "session_id") else ""
                groups[field, scope, row[field]].add(row["split"])
    if any(len(splits) > 1 for splits in groups.values()):
        raise ValueError("Related images cross partitions")


def audit_image(root, row):
    verify_image(root, row)
    if row.get("phash"):
        with Image.open(root / row["image"]) as image:
            if perceptual_hash(image) != row["phash"]:
                raise ValueError("pHash mismatch")


def verify(root):
    release = json.loads((root / "release.json").read_text(encoding="utf-8"))
    for name, checksum in release["files_sha256"].items():
        path = (root / name).resolve()
        if not path.is_relative_to(root) or file_sha256(path) != checksum:
            raise ValueError("Release file altered")
    records = read_rows(root / "manifest.jsonl")
    primary = read_rows(root / "primary.jsonl")
    by_id = {row["id"]: row for row in records}
    if len(by_id) != len(records) or primary != [row for row in records if row["eligible_primary"]]:
        raise ValueError("Invalid primary manifest")
    audit_partitions(records)
    classes = {row["class_key"]: row["class_id"] for row in json.loads((root / "taxonomy.json").read_text())["classes"]}
    for row in records:
        if row["domain"] == "in_domain" and classes[row["class_key"]] != row["class_id"]:
            raise ValueError("Disease class IDs changed")
        if row["domain"] == "out_of_domain" and row["class_id"] is not None:
            raise ValueError("OOD assigned a disease class")
    with ThreadPoolExecutor(max_workers=4) as pool:
        for number, _ in enumerate(pool.map(lambda row: audit_image(root, row), records), 1):
            if number % 5000 == 0:
                print(f"Verified {number} images", flush=True)
    for pair in read_rows(root / "perceptual-candidates.jsonl"):
        a, b = by_id[pair["left"]], by_id[pair["right"]]
        distance = (int(a[pair["method"]], 16) ^ int(b[pair["method"]], 16)).bit_count()
        if distance != pair["distance"] or a["leakage_group_id"] != b["leakage_group_id"]:
            raise ValueError("Invalid perceptual pair or group")
        if a["eligible_primary"] and b["eligible_primary"] and a["split"] != b["split"]:
            raise ValueError("Perceptual pair crosses partitions")
    for split in ("train", "validation", "test", "pretrain", "ood_validation", "ood_test"):
        with (root / f"{split}.csv").open(encoding="utf-8", newline="") as stream:
            actual = [row["id"] for row in csv.DictReader(stream)]
        if actual != [row["id"] for row in primary if row["split"] == split]:
            raise ValueError("Split CSV differs from manifest")
    report = json.loads((root / "report.json").read_text(encoding="utf-8"))
    frozen = json.loads((root / "test-freeze.json").read_text(encoding="utf-8"))
    expected_frozen = [{key: row[key] for key in ("id", "image_sha256", "class_key", "split", "leakage_group_id")}
                       for row in primary if row["split"] in ("test", "ood_test")]
    if frozen["samples"] != expected_frozen:
        raise ValueError("Frozen public test changed")
    counts = dict(Counter(row["split"] for row in primary))
    if report["split_counts"] != counts or report["records"] != len(records):
        raise ValueError("Incorrect distribution report")
    if report["phase_2_complete"] or report["evaluation_scope"] != "public_development_not_field":
        raise ValueError("Unsupported field completion claim")
    print(json.dumps({"result": "passed", "records": len(records), "primary": len(primary), "splits": counts}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path)
    verify(parser.parse_args().release.resolve())
