"""Independently verify completeness and integrity of the assembled maize corpus."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from PIL import Image

BACKEND = Path(__file__).resolve().parents[2]
OUTPUT = BACKEND / "datasets/maize-unified"


def load_jsonl(name):
    return [json.loads(line) for line in (OUTPUT / name).read_text(encoding="utf-8").splitlines()]


def verify_source_completeness(records):
    clone = BACKEND / "datasets/maize-sources/plantvillage-git"
    paths = subprocess.check_output(["git", "-C", str(clone), "ls-tree", "-r", "--name-only", "HEAD"], text=True)
    expected = {path for path in paths.splitlines() if len(path.split("/")) == 4
                and path.startswith("raw/") and path.split("/")[2].startswith("Corn_(maize)___")}
    actual = {record["source_path"] for record in records if record["source"] == "plantvillage"}
    assert actual == expected and len(actual) == 11556, "Incomplete PlantVillage maize corpus"
    derivatives = defaultdict(Counter)
    for record in records:
        if record["source"] == "plantvillage":
            derivatives[record["derivative_group_id"]][record["variant"]] += 1
    for variants in derivatives.values():
        assert set(variants) == {"color", "grayscale", "segmented"}
        assert len(set(variants.values())) == 1
    counts = Counter(record["source"] for record in records)
    assert counts == {"plantdoc": 376, "plantvillage": 11556, "tari_zenodo": 53}, counts


def verify_record(record):
    source = BACKEND / record["original_file"]
    assert sha256(source.read_bytes()).hexdigest() == record["source_sha256"]
    image = OUTPUT / record["image"]
    assert sha256(image.read_bytes()).hexdigest() == record["image_sha256"]
    with Image.open(image) as picture:
        picture.load()
        assert picture.size == (256, 256) and picture.mode == "RGB"
    assert record["license"] and record["attribution"] and record["source_url"]
    assert record["split"] is None


def main():
    records = load_jsonl("manifest.jsonl")
    primary = load_jsonl("primary.jsonl")
    report = json.loads((OUTPUT / "report.json").read_text())
    verify_source_completeness(records)
    assert len({r["id"] for r in records}) == len(records)
    by_id = {r["id"]: r for r in records}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for number, _ in enumerate(pool.map(verify_record, records), start=1):
            if number % 2000 == 0:
                print(f"Verified {number} formatted images", flush=True)
    groups = defaultdict(set)
    for record in records:
        groups[record["source_sha256"]].add(record["label"])
    assert len({r["source_sha256"] for r in primary}) == len(primary)
    for record in primary:
        assert record == by_id[record["id"]]
        assert record["eligible_primary"] and record["variant"] == "color"
        assert len(groups[record["source_sha256"]]) == 1
    assert {r["id"] for r in primary} == {r["id"] for r in records if r["eligible_primary"]}
    assert report["manifest_sha256"] == sha256((OUTPUT / "manifest.jsonl").read_bytes()).hexdigest()
    assert report["primary_sha256"] == sha256((OUTPUT / "primary.jsonl").read_bytes()).hexdigest()
    print(json.dumps({"result": "passed", "all_records": len(records),
                      "primary_records": len(primary), "by_source": report["by_source"],
                      "primary_by_label": report["primary_by_label"]}, indent=2))


if __name__ == "__main__":
    main()
