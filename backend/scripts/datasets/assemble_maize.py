"""Build a provenance-preserving maize corpus from verified local inventories."""
import csv
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image, ImageOps

BACKEND = Path(__file__).resolve().parents[2]
OUTPUT = BACKEND / "datasets/maize-unified"
LABELS = {
    "Corn Gray leaf spot": "gray_leaf_spot",
    "Corn leaf blight": "leaf_blight_unspecified",
    "Corn rust leaf": "rust_unspecified",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": "gray_leaf_spot",
    "Corn_(maize)___Common_rust_": "common_rust",
    "Corn_(maize)___Northern_Leaf_Blight": "northern_leaf_blight",
    "Corn_(maize)___healthy": "healthy",
    "healthy": "healthy",
}
ATTRIBUTIONS = {
    "plantdoc": "Davinder Singh, Naman Jain, Pranjali Jain, Pratik Kayal, Sudhakar Kumawat, Nipun Batra (2020)",
    "plantvillage": "Sharada P. Mohanty, David P. Hughes, Marcel Salathé (2016)",
    "tari_zenodo": "Tanzania Agricultural Research Institution (2025)",
}


def source_records():
    for source in ("plantdoc", "plantvillage"):
        folder = BACKEND / "datasets/maize-sources" / source
        records = json.loads((folder / "inventory.json").read_text(encoding="utf-8"))
        if isinstance(records, dict):
            if records.get("failures"):
                raise ValueError(f"Incomplete source inventory: {source}")
            expected = records["expected_images"]
            records = records["records"]
            if len(records) != expected:
                raise ValueError(f"Missing image records: {source}")
        for record in records:
            yield source, folder / record["path"], record
    folder = BACKEND / "datasets/public-phase1"
    records = json.loads((folder / "maize-manifest.json").read_text(encoding="utf-8"))
    for record in records:
        yield "tari_zenodo", BACKEND.parent / record["path"], record


def normalize_image(path, destination):
    with Image.open(path) as picture:
        picture = ImageOps.exif_transpose(picture).convert("RGB")
        original_size = picture.size
        thumbnail = ImageOps.pad(picture, (256, 256), method=Image.Resampling.LANCZOS)
        temporary = destination.with_suffix(".tmp")
        thumbnail.save(temporary, format="JPEG", quality=95, subsampling=0)
        temporary.replace(destination)
    return original_size


def normalize_record(source, path, record):
    content = path.read_bytes()
    digest = sha256(content).hexdigest()
    if digest != record["sha256"]:
        raise ValueError(f"Source checksum mismatch: {path.name}")
    original_path = record.get("source_path", record["path"])
    identifier = sha256(f"{source}/{original_path}".encode()).hexdigest()
    relative = Path("images") / f"{identifier}.jpg"
    size = normalize_image(path, OUTPUT / relative)
    source_label = record["source_label"]
    label = LABELS[source_label]
    variant = record.get("variant", "color")
    return {
        "id": identifier, "image": relative.as_posix(), "crop": "maize",
        "label": label, "source": source, "source_label": source_label,
        "source_path": original_path, "original_file": path.relative_to(BACKEND).as_posix(),
        "source_url": record.get("source_url"),
        "source_revision": record.get("source_revision", record.get("source_version")),
        "license": record["license"], "variant": variant,
        "attribution": ATTRIBUTIONS[source], "modified": True,
        "license_url": "https://creativecommons.org/licenses/by-sa/3.0/" if source == "plantvillage"
        else "https://creativecommons.org/licenses/by/4.0/",
        "leaf_id": record.get("leaf_id"), "plot_id": record.get("plot_id"),
        "derivative_group_id": derivative_group(original_path, source_label)
        if source == "plantvillage" else None,
        "duplicate_group_id": digest,
        "original_split": record.get("source_split"), "split": None,
        "source_sha256": digest,
        "image_sha256": sha256((OUTPUT / relative).read_bytes()).hexdigest(),
        "original_width": size[0], "original_height": size[1],
        "width": 256, "height": 256,
        "annotation_status": "source_annotation",
        "recommended_use": "pretraining" if source == "plantvillage" else "development",
        "eligible_primary": variant == "color", "duplicate_of": None,
    }


def derivative_group(source_path, source_label):
    filename = Path(source_path).name.split("___")[-1].replace("_final_masked", "")
    identifier = Path(filename).stem.lower().strip()
    return f"plantvillage:{source_label}:{identifier}"


def mark_duplicates(records):
    groups = defaultdict(list)
    for record in records:
        groups[record["source_sha256"]].append(record)
    conflicts = []
    for digest, group in groups.items():
        primary = group[0]
        for record in group[1:]:
            record["duplicate_of"] = primary["id"]
            record["eligible_primary"] = False
        if len({record["label"] for record in group}) > 1:
            conflicts.append({"source_sha256": digest, "ids": [r["id"] for r in group]})
            for record in group:
                record["eligible_primary"] = False
    return conflicts


def write_jsonl(name, records):
    temporary = OUTPUT / f"{name}.tmp"
    with temporary.open("w", encoding="utf-8", newline="\n") as stream:
        for record in records:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")
    temporary.replace(OUTPUT / name)


def main():
    (OUTPUT / "images").mkdir(parents=True, exist_ok=True)
    records = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for record in pool.map(lambda entry: normalize_record(*entry), source_records()):
            records.append(record)
            if len(records) % 1000 == 0:
                print(f"Formatted {len(records)} images", flush=True)
    publish_records(records)


def publish_records(records):
    conflicts = mark_duplicates(records)
    write_jsonl("manifest.jsonl", records)
    primary = [record for record in records if record["eligible_primary"]]
    write_jsonl("primary.jsonl", primary)
    with (OUTPUT / "manifest.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    report = {
        "schema_version": 1, "records": len(records), "primary_records": len(primary),
        "by_source": dict(Counter(r["source"] for r in records)),
        "by_variant": dict(Counter(r["variant"] for r in records)),
        "by_label": dict(Counter(r["label"] for r in records)),
        "primary_by_label": dict(Counter(r["label"] for r in primary)),
        "exact_duplicates": sum(r["duplicate_of"] is not None for r in records),
        "label_conflicts": conflicts,
        "transformation": "EXIF orientation, RGB, proportional fit with padding to 256x256, JPEG quality 95",
        "split_status": "unassigned; preserve leaf grouping before splitting",
        "manifest_sha256": sha256((OUTPUT / "manifest.jsonl").read_bytes()).hexdigest(),
        "primary_sha256": sha256((OUTPUT / "primary.jsonl").read_bytes()).hexdigest(),
    }
    (OUTPUT / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items() if key != "label_conflicts"}), flush=True)


if __name__ == "__main__":
    main()
