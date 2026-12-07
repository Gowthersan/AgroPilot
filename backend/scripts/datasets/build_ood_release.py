"""Extend a frozen public release with a separately reviewed OOD collection."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import shutil

from assemble_unified import format_record, write_json, write_records
from phase2_quality import inspect_image
from phase2_split import verify_split_contract
from unified_sources import file_sha256
from verify_phase2 import audit_partitions


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def build(parent, candidates, destination, version=None):
    if destination.exists():
        raise FileExistsError(f"Release already exists: {destination}")
    proposed = load_json(candidates / "proposed-partitions.json")
    rights = load_json(candidates / "rights-review.json")
    hash_review = load_json(candidates / "full-hash-review.json")
    if hash_review["pairs"] or hash_review["checked_new"] != len(proposed["records"]):
        raise ValueError("Perceptual review is incomplete or contains unresolved pairs")
    approved = {row["title"]: row for row in rights["records"] if row["approved"]}
    reviewed = [row for row in proposed["records"] if row["title"] in approved]
    for row in reviewed:
        if any(row[field] != approved[row["title"]][field]
               for field in ("sha256", "license", "author", "description_url")):
            raise ValueError(f"Rights review does not match candidate: {row['title']}")
    if not reviewed:
        raise ValueError("No candidates have verified rights")
    shutil.copytree(parent, destination)
    records = [json.loads(line) for line in (parent / "manifest.jsonl").read_text(encoding="utf-8").splitlines()]
    if hash_review["checked_old"] != len(records):
        raise ValueError("Perceptual review did not cover the parent manifest")
    old_frozen = load_json(parent / "test-freeze.json")
    added = []
    for item in reviewed:
        source = candidates / item["file"]
        if file_sha256(source) != item["sha256"]:
            raise ValueError(f"Candidate checksum changed: {item['title']}")
        identifier = sha256(("commons/" + item["title"]).encode("utf-8")).hexdigest()
        group = sha256(("commons/" + item["review_group"]).encode("utf-8")).hexdigest()
        row = {"id": identifier, "crop": "unknown", "label": "non_leaf", "source": "wikimedia_commons_ood",
               "source_eligible": True, "source_label": item["query"], "source_sha256": item["sha256"],
               "original_file": item["file"], "variant": "color", "annotation_status": "agent_non_leaf_qc",
               "recommended_use": "rejection_development", "exact_group_id": identifier,
               "source_url": item["download_url"], "source_path": item["title"],
               "license": item["license"], "license_url": item["license_url"] or item["description_url"],
               "attribution": item["author"], "description_url": item["description_url"]}
        row = format_record((row, source.read_bytes(), False), destination, {"unknown:non_leaf": -1})
        row.update({"domain": "out_of_domain", "class_key": "ood:non_leaf", "class_id": None,
                    "eligible_primary": True, "v1_eligible_primary": False, "exclusion_reasons": [],
                    "qc_review_status": "agent_visual_review", "label_conflict": False, "duplicate_of": None,
                    "leakage_group_id": group, "split": item["proposed_split"],
                    "family_split": item["proposed_split"], "evaluation_scope": "public_development_not_field"})
        row.update({key: value for key, value in inspect_image(destination, row).items() if key != "id"})
        if row["automatic_unusable"]:
            raise ValueError(f"Candidate failed quality checks: {item['title']}")
        for other in records + added:
            for field, limit in (("dhash", 4), ("phash", 6)):
                if other.get(field) and (int(row[field], 16) ^ int(other[field], 16)).bit_count() <= limit:
                    raise ValueError(f"Unresolved perceptual match: {item['title']} and {other['id']}")
        added.append(row)
    records.extend(added)
    verify_split_contract(records)
    audit_partitions(records)
    primary = [row for row in records if row["eligible_primary"]]
    for name, rows in (("manifest", records), ("primary", primary)):
        for suffix in ("jsonl", "csv"):
            write_records(destination / f"{name}.{suffix}", rows)
    for split in ("train", "validation", "test", "pretrain", "ood_validation", "ood_test"):
        write_records(destination / f"{split}.csv", [row for row in primary if row["split"] == split])
    frozen = [{key: row[key] for key in ("id", "image_sha256", "class_key", "split", "leakage_group_id")}
              for row in primary if row["split"] in ("test", "ood_test")]
    if not all(sample in frozen for sample in old_frozen["samples"]):
        raise ValueError("Existing frozen test changed")
    old_frozen["samples"] = frozen
    write_json(destination / "test-freeze.json", old_frozen)
    distribution = Counter((r["split"], r["class_key"], r["source"]) for r in primary)
    write_records(destination / "distribution.csv", [{"split": split, "class_key": key, "source": source, "count": count}
                 for (split, key, source), count in sorted(distribution.items())])
    report = load_json(parent / "report.json")
    report.update({"records": len(records), "primary_records": len(primary),
                   "split_counts": dict(Counter(row["split"] for row in primary)),
                   "ood_additions": len(added)})
    write_json(destination / "report.json", report)
    write_json(destination / "ood-commons-rights.json", rights)
    write_json(destination / "ood-commons-partitions.json", proposed)
    write_json(destination / "ood-commons-hash-review.json", hash_review)
    (destination / "OOD-UPDATE.md").write_text(
        "# Complement hors domaine\n\nCette version conserve le test public existant et ajoute des photos "
        "Commons en validation et test. Les licences et attributions figurent dans les manifestes et "
        "ood-commons-rights.json. Les images CC BY-SA conservent leurs conditions propres. "
        "Ce lot public ne constitue pas une validation terrain. Le README hérité décrit la version parente.\n",
        encoding="utf-8")
    release = load_json(parent / "release.json")
    release.update({"dataset_version": version or destination.name, "parent_version": parent.name,
                    "parent_release_sha256": file_sha256(parent / "release.json"),
                    "builder_sha256": file_sha256(Path(__file__))})
    release["files_sha256"] = {path.name: file_sha256(path) for path in destination.iterdir()
                               if path.is_file() and path.name != "release.json"}
    write_json(destination / "release.json", release)
    print(json.dumps({"added": len(added), "split_counts": report["split_counts"]}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("candidates", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    destination = args.destination.resolve()
    staging = destination.with_name('.' + destination.name + '.building')
    if destination.exists() or staging.exists():
        raise FileExistsError("Release or staging directory already exists")
    build(args.parent.resolve(), args.candidates.resolve(), staging, destination.name)
    staging.rename(destination)
