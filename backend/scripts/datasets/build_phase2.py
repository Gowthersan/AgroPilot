"""Derive immutable public-development partitions from a verified v1 corpus."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys

from PIL import __version__ as pillow_version

from assemble_unified import format_record, write_json, write_records
from phase2_curation import curate
from phase2_split import assign_splits, verify_split_contract, SEED, RATIOS
from phase2_quality import hash_pairs, inspect_image
from unified_quality import perceptual_candidates
from unified_sources import BACKEND, file_sha256

SCRIPTS = Path(__file__).resolve().parent


def read_rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def add_ood(output):
    source = BACKEND / "datasets/ood-sources"
    inventory = json.loads((source / "inventory.json").read_text(encoding="utf-8"))
    rows = []
    for item in inventory["records"]:
        path = source / item["path"]
        if file_sha256(path) != item["sha256"]:
            raise ValueError("OOD source checksum mismatch")
        identifier = sha256(f"scikit-image/{item['source_path']}".encode()).hexdigest()
        row = {"id": identifier, "crop": "unknown", "label": "non_leaf", "source": "scikit_image_ood",
               "source_eligible": True, "source_label": item["domain_reason"],
               "source_sha256": item["sha256"], "original_file": path.relative_to(BACKEND).as_posix(),
               "variant": "color", "annotation_status": "agent_non_leaf_qc",
               "recommended_use": "rejection_development", "exact_group_id": identifier,
               **{key: item[key] for key in ("source_url", "source_revision", "source_path", "license", "license_url", "attribution")}}
        row = format_record((row, path.read_bytes(), False), output, {"unknown:non_leaf": -1})
        row.update({"domain": "out_of_domain", "class_key": "ood:non_leaf", "class_id": None,
                    "eligible_primary": True, "v1_eligible_primary": False, "exclusion_reasons": [],
                    "qc_review_status": "agent_visual_review", "label_conflict": False,
                    "duplicate_of": None, "leakage_group_id": identifier})
        rows.append(row)
    return rows


def copy_image(source, output, row):
    path = (source / row["image"]).resolve()
    if not path.is_relative_to(source) or file_sha256(path) != row["image_sha256"]:
        raise ValueError("Unsafe or changed v1 image")
    destination = output / row["image"]
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path, destination)


def build(source, output, scan, review):
    if output.exists() or output.with_name("." + output.name + ".building").exists():
        raise FileExistsError("Release already exists; never overwrite")
    staging = output.with_name("." + output.name + ".building")
    inputs = [source / "release.json", source / "manifest.jsonl", scan / "quality.jsonl",
              scan / "phash-pairs.jsonl", review, BACKEND / "datasets/ood-sources/inventory.json"]
    inputs_sha = {p.relative_to(BACKEND).as_posix(): file_sha256(p) for p in inputs}
    parent = json.loads((source / "release.json").read_text(encoding="utf-8"))
    if file_sha256(source / "manifest.jsonl") != parent["files_sha256"]["manifest.jsonl"]:
        raise ValueError("Parent manifest changed")
    code_sha = {p.name: file_sha256(p) for p in SCRIPTS.glob("*.py")}
    records = read_rows(source / "manifest.jsonl")
    decisions = json.loads(review.read_text(encoding="utf-8"))
    staging.mkdir(parents=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for number, _ in enumerate(pool.map(lambda r: copy_image(source, staging, r), records), 1):
            if number % 5000 == 0:
                print(f"Copied {number} verified images", flush=True)
    ood = add_ood(staging)
    records.extend(ood)
    metrics = read_rows(scan / "quality.jsonl") + [inspect_image(staging, row) for row in ood]
    if {r["id"] for r in metrics} != {r["id"] for r in records if r["eligible_primary"]}:
        raise ValueError("Quality scan does not cover the selected parent records and OOD")
    pairs = [{**pair, "method": "dhash"} for pair in perceptual_candidates(records)] + hash_pairs(metrics)
    curate(records, metrics, decisions, pairs)
    for row in ood:
        row["v1_eligible_primary"] = False
        row["qc_review_status"] = "agent_visual_review"
    split_counts = assign_splits(records)
    verify_split_contract(records)
    primary = [r for r in records if r["eligible_primary"]]
    write_records(staging / "manifest.jsonl", records)
    write_records(staging / "manifest.csv", records)
    write_records(staging / "primary.jsonl", primary)
    write_records(staging / "primary.csv", primary)
    for split in (*RATIOS, "pretrain", "ood_validation", "ood_test"):
        write_records(staging / f"{split}.csv", [r for r in primary if r["split"] == split])
    write_json(staging / "test-freeze.json", {
        "evaluation_scope": "public_development_not_field", "seed": SEED,
        "policy": "Do not tune thresholds or train on test/ood_test; new data require a new release.",
        "samples": [{key: row[key] for key in ("id", "image_sha256", "class_key", "split", "leakage_group_id")}
                    for row in primary if row["split"] in ("test", "ood_test")]})
    write_records(staging / "perceptual-candidates.jsonl", pairs)
    write_json(staging / "visual-qc-decisions.json", decisions)
    distribution = Counter((r["split"], r["class_key"], r["source"]) for r in primary)
    write_records(staging / "distribution.csv", [{"split": split, "class_key": key, "source": origin, "count": count}
                                                 for (split, key, origin), count in sorted(distribution.items())])
    report = {"records": len(records), "primary_records": len(primary), "split_counts": split_counts,
              "excluded_records": len(records) - len(primary), "phase_2_complete": False,
              "field_test_status": "absent; user confirms no field photos", "seed": SEED,
              "development_target_ratios": RATIOS, "evaluation_scope": "public_development_not_field",
              "exclusion_reasons": dict(Counter(reason for r in records for reason in r["exclusion_reasons"])),
              "flagged_quality_records": sum(bool(r.get("quality_flags")) for r in records),
              "perceptual_candidates": len(pairs), "visually_reviewed_pairs": len(decisions),
              "unreviewed_candidate_pairs": len({(tuple(sorted((p["left"], p["right"]))), p["method"]) for p in pairs}
                                                - {(tuple(sorted((p["left"], p["right"]))), p["method"]) for p in decisions}),
              "largest_leakage_group": max(Counter(r["leakage_group_id"] for r in records).values()),
              "missing_development_evaluation_classes": sorted({r["class_key"] for r in primary if r["domain"] == "in_domain"}
                                                               - {r["class_key"] for r in primary if r["split"] in ("validation", "test")})}
    write_json(staging / "report.json", report)
    for name in ("taxonomy.json",):
        shutil.copyfile(source / name, staging / name)
    shutil.copyfile(SCRIPTS / "kaggle_loader.py", staging / "kaggle_loader.py")
    shutil.copyfile(BACKEND / "datasets/phase2-README.md", staging / "README.md")
    write_json(staging / "ood-source-inventory.json", json.loads(inputs[-1].read_text(encoding="utf-8")))
    if code_sha != {p.name: file_sha256(p) for p in SCRIPTS.glob("*.py")}:
        raise ValueError("Code changed during build; rebuild from stable sources")
    write_json(staging / "release.json", {"schema_version": 2, "dataset_version": output.name,
               "parent_version": "v1", "python": sys.version.split()[0], "pillow": pillow_version,
               "inputs_sha256": inputs_sha, "code_sha256": code_sha,
               "files_sha256": {p.name: file_sha256(p) for p in staging.iterdir() if p.is_file()}})
    staging.rename(output)
    print(json.dumps(report, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=BACKEND / "datasets/agropilot-unified/v1")
    parser.add_argument("--output", type=Path, default=BACKEND / "datasets/agropilot-unified/v2")
    parser.add_argument("--scan", type=Path, default=BACKEND / "datasets/phase2-review/scan-v1")
    parser.add_argument("--review", type=Path, required=True)
    args = parser.parse_args()
    build(args.source.resolve(), args.output.resolve(), args.scan.resolve(), args.review.resolve())
