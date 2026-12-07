"""Build an immutable, portable multi-crop release from the local source archives."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import islice
import io
import json
import csv
from pathlib import Path
import re
import shutil
import sys

from PIL import Image, ImageOps, __version__ as pillow_version

from unified_quality import assign_leakage_groups, difference_hash, exact_exclusions, perceptual_candidates
from unified_sources import BACKEND, all_records, file_sha256, source_inputs

SCRIPTS = Path(__file__).resolve().parent


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_records(path, rows):
    if path.suffix == ".jsonl":
        path.write_text("".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows), encoding="utf-8")
        return
    fields = sorted({key for row in rows for key in row})
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def format_record(entry, output, taxonomy):
    record, content, already_formatted = entry
    record = dict(record)
    key = f"{record['crop']}:{record['label']}"
    record.update({"schema_version": 1, "class_key": key, "class_id": taxonomy[key],
                   "split": "unassigned", "review_status": "not_reviewed",
                   "label_final": None, "consent_training": None, "domain": "in_domain"})
    for field in ("leaf_id", "plant_id", "plot_id", "session_id", "derivative_group_id"):
        record.setdefault(field, None)
    with Image.open(io.BytesIO(content)) as picture:
        picture.load()
        oriented = ImageOps.exif_transpose(picture).convert("RGB")
        if not already_formatted:
            record["original_width"], record["original_height"] = oriented.size
        image = ImageOps.pad(oriented, (256, 256), method=Image.Resampling.LANCZOS)
        relative = Path("images") / record["crop"] / f"{record['id']}.jpg"
        destination = output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        if already_formatted:
            if oriented.size != (256, 256) or picture.mode != "RGB":
                raise ValueError("Unexpected maize format")
            destination.write_bytes(content)
        else:
            image.save(destination, format="JPEG", quality=95, subsampling=0)
        with Image.open(destination) as saved:
            perceptual_hash = difference_hash(saved)
        record.update({"image": relative.as_posix(), "width": 256, "height": 256,
                       "image_sha256": file_sha256(destination), "dhash": perceptual_hash,
                       "quality_status": "decoded", "modified": True})
    return record


def summarize(output, records, pairs):
    primary = [r for r in records if r["eligible_primary"]]
    distribution = Counter((r["crop"], r["class_key"], r["source"], r["eligible_primary"]) for r in records)
    write_records(output / "distribution.csv", [
        {"crop": crop, "class_key": key, "source": source, "eligible_primary": eligible, "count": count}
        for (crop, key, source, eligible), count in sorted(distribution.items())])
    report = {
        "records": len(records), "primary_records": len(primary),
        "by_source": dict(Counter(r["source"] for r in records)),
        "primary_by_crop": dict(Counter(r["crop"] for r in primary)),
        "primary_by_class": dict(sorted(Counter(r["class_key"] for r in primary).items())),
        "label_conflict_records": sum(r["label_conflict"] for r in records),
        "exact_duplicate_records": sum(r["duplicate_of"] is not None for r in records),
        "leakage_group_count": len({r["leakage_group_id"] for r in records}),
        "largest_leakage_group": max(Counter(r["leakage_group_id"] for r in records).values()),
        "perceptual_candidate_pairs": len(pairs), "perceptual_review_status": "not_reviewed",
        "perceptual_method": "64-bit dHash; Hamming <= 4; candidates only, no automatic deletion",
        "quality_scope": "full decode, EXIF orientation, RGB; no human usability or blur review",
        "split_status": "unassigned; no independent plot/session field test exists in this release",
        "out_of_domain_records": 0, "phase_2_complete": False,
        "redistribution_status": "blocked_pending_cassava_terms_review; preserve per-source licenses",
    }
    write_records(output / "manifest.jsonl", records)
    write_records(output / "manifest.csv", records)
    write_records(output / "primary.jsonl", primary)
    write_records(output / "primary.csv", primary)
    write_records(output / "perceptual-candidates.jsonl", pairs)
    write_json(output / "report.json", report)
    return report


def build(version, root):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", version):
        raise ValueError("Version must be a single safe directory name")
    output = root / version
    staging = root / f".{version}.building"
    if output.exists() or staging.exists():
        raise FileExistsError("Release/staging already exists: choose a new version; never overwrite a release")
    inputs = {name: {"path": path.relative_to(BACKEND).as_posix(), "sha256": file_sha256(path)}
              for name, path in source_inputs().items()}
    registry = json.loads((SCRIPTS / "taxonomy.json").read_text(encoding="utf-8"))
    taxonomy = {row["class_key"]: row["class_id"] for row in registry["classes"]}
    if len(taxonomy) != len(registry["classes"]) or len(set(taxonomy.values())) != len(taxonomy):
        raise ValueError("Duplicate taxonomy keys/IDs")
    staging.mkdir(parents=True)
    records = []
    entries = iter(all_records())
    with ThreadPoolExecutor(max_workers=4) as pool:
        while batch := list(islice(entries, 64)):
            records.extend(pool.map(lambda entry: format_record(entry, staging, taxonomy), batch))
            if len(records) // 1000 != (len(records) - len(batch)) // 1000:
                print(f"Formatted {len(records)} images", flush=True)
    if len({r["id"] for r in records}) != len(records):
        raise ValueError("Duplicate record IDs")
    exact_exclusions(records)
    pairs = perceptual_candidates(records)
    assign_leakage_groups(records, pairs)
    report = summarize(staging, records, pairs)
    shutil.copyfile(SCRIPTS / "taxonomy.json", staging / "taxonomy.json")
    shutil.copyfile(SCRIPTS / "kaggle_loader.py", staging / "kaggle_loader.py")
    shutil.copyfile(BACKEND / "datasets/unified-README.md", staging / "README.md")
    release = {
        "schema_version": 1, "dataset_version": version, "inputs": inputs,
        "python": sys.version.split()[0], "pillow": pillow_version,
        "transformation": "EXIF transpose; RGB; proportional pad 256x256; JPEG quality95 subsampling0; reuse verified maize JPEGs",
        "excluded_archive_members": "test_images (unlabeled), TFRecords (alternate encoding), sample_submission (not ground truth)",
        "code_sha256": {p.name: file_sha256(p) for p in sorted(SCRIPTS.glob("*unified*.py"))},
        "files_sha256": {p.name: file_sha256(p) for p in sorted(staging.iterdir()) if p.is_file()},
    }
    write_json(staging / "release.json", release)
    staging.rename(output)
    print(json.dumps({"output": str(output), **report}, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True)
    parser.add_argument("--output-root", type=Path, default=BACKEND / "datasets/agropilot-unified")
    arguments = parser.parse_args()
    build(arguments.version, arguments.output_root.resolve())
