"""Create an immutable release excluding independently reviewed suspect images."""
import argparse
from collections import Counter
import json
from pathlib import Path
import shutil

from assemble_unified import write_json, write_records
from unified_sources import file_sha256
from verify_phase2 import audit_partitions, verify


def build(parent, destination, decisions):
    staging = destination.with_name(f".{destination.name}.building")
    if destination.exists() or staging.exists():
        raise FileExistsError("Release or staging directory already exists")
    verify(parent)
    review = json.loads(decisions.read_text(encoding="utf-8"))
    identifiers = {item["id"] for item in review["quarantine"]}
    rows = [json.loads(line) for line in (parent / "manifest.jsonl").read_text(encoding="utf-8").splitlines()]
    selected = [row for row in rows if row["id"] in identifiers and row["eligible_primary"]]
    if len(selected) != len(identifiers) or any(row["split"] not in {"train", "validation", "test"} for row in selected):
        raise ValueError("Expected selected train, validation or test records")
    removed_test = {row["id"] for row in selected if row["split"] == "test"}
    shutil.copytree(parent, staging)
    for row in selected:
        row["eligible_primary"] = False
        row["split"] = "excluded"
        row["family_split"] = "excluded"
        row["qc_review_status"] = "agent_visual_review"
        row["exclusion_reasons"].append(review["reason_code"])
    audit_partitions(rows)
    primary = [row for row in rows if row["eligible_primary"]]
    for name, records in (("manifest", rows), ("primary", primary)):
        for suffix in ("jsonl", "csv"):
            write_records(staging / f"{name}.{suffix}", records)
    for split in ("train", "validation", "test", "pretrain", "ood_validation", "ood_test"):
        write_records(staging / f"{split}.csv", [row for row in primary if row["split"] == split])
    freeze = json.loads((parent / "test-freeze.json").read_text(encoding="utf-8"))
    freeze["samples"] = [sample for sample in freeze["samples"] if sample["id"] not in removed_test]
    freeze["previous_test_freeze_sha256"] = file_sha256(parent / "test-freeze.json")
    freeze["removed_unusable_ids"] = sorted(removed_test)
    write_json(staging / "test-freeze.json", freeze)
    distribution = Counter((row["split"], row["class_key"], row["source"]) for row in primary)
    write_records(staging / "distribution.csv", [
        {"split": split, "class_key": key, "source": source, "count": count}
        for (split, key, source), count in sorted(distribution.items())])
    report = json.loads((parent / "report.json").read_text(encoding="utf-8"))
    report.update({"primary_records": len(primary), "excluded_records": len(rows) - len(primary),
                   "split_counts": dict(Counter(row["split"] for row in primary))})
    reason = review["reason_code"]
    report["exclusion_reasons"][reason] = report["exclusion_reasons"].get(reason, 0) + len(selected)
    write_json(staging / "report.json", report)
    write_json(staging / "visual-quarantine.json", review)
    (staging / "QUARANTINE-UPDATE.md").write_text(
        "# Quarantaine visuelle\n\nCette release retire provisoirement les images listées dans "
        "visual-quarantine.json des partitions actives. Les étiquettes source et les images sont conservées. "
        "Le test figé est révisé pour exclure les images inutilisables et le gel parent reste traçable. "
        "Les autres README décrivent les versions parentes.\n", encoding="utf-8")
    release = json.loads((parent / "release.json").read_text(encoding="utf-8"))
    release.update({"dataset_version": destination.name, "parent_version": parent.name,
                    "parent_release_sha256": file_sha256(parent / "release.json"),
                    "builder_sha256": file_sha256(Path(__file__))})
    release["files_sha256"] = {path.name: file_sha256(path) for path in staging.iterdir()
                               if path.is_file() and path.name != "release.json"}
    write_json(staging / "release.json", release)
    staging.rename(destination)
    print(json.dumps({"quarantined": len(selected), "splits": report["split_counts"]}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("decisions", type=Path)
    args = parser.parse_args()
    build(args.parent.resolve(), args.destination.resolve(), args.decisions.resolve())
