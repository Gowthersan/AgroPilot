"""Verify a portable release without importing the builder or source adapters."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def verify_image(root, record):
    path = (root / record["image"]).resolve()
    if not path.is_relative_to(root.resolve()) or digest(path) != record["image_sha256"]:
        raise ValueError(f"Unsafe/corrupt image: {record['id']}")
    with Image.open(path) as image:
        image.load()
        if image.size != (256, 256) or image.mode != "RGB":
            raise ValueError(f"Invalid image format: {record['id']}")
        pixels = list(image.convert("L").resize((9, 8), Image.Resampling.LANCZOS).getdata())
        bits = "".join("1" if pixels[y * 9 + x] > pixels[y * 9 + x + 1] else "0"
                       for y in range(8) for x in range(8))
        if int(bits, 2) != int(record["dhash"], 16):
            raise ValueError(f"Perceptual hash mismatch: {record['id']}")


def verify_exact_conflicts(records):
    members = defaultdict(list)
    for record in records:
        for field in ("source_sha256", "image_sha256"):
            members[field, record[field]].append(record)
    remaining = {r["id"] for r in records}
    by_id = {r["id"]: r for r in records}
    while remaining:
        queue = [remaining.pop()]
        component = []
        while queue:
            current = by_id[queue.pop()]
            component.append(current)
            for field in ("source_sha256", "image_sha256"):
                for neighbor in members[field, current[field]]:
                    if neighbor["id"] in remaining:
                        remaining.remove(neighbor["id"])
                        queue.append(neighbor["id"])
        conflict = len({r["class_key"] for r in component}) > 1
        if any(r["label_conflict"] != conflict for r in component):
            raise ValueError("Exact conflict flags do not match source annotations")
        expected = 0 if conflict else int(any(r["source_eligible"] and r["quality_status"] == "decoded" for r in component))
        if sum(r["eligible_primary"] for r in component) != expected:
            raise ValueError("Incorrect exact component selection")


def verify_perceptual_completeness(records, pairs):
    """Independent BK-tree search, unlike the builder's five-band index."""
    expected, tree = set(), None
    for record in records:
        if record["variant"] != "color" or record["quality_status"] != "decoded":
            continue
        value = int(record["dhash"], 16)
        queue = [tree] if tree else []
        while queue:
            node = queue.pop()
            distance = (value ^ node[0]).bit_count()
            if distance <= 4:
                expected.update((identifier, record["id"], distance) for identifier in node[1])
            queue.extend(child for edge, child in node[2].items() if distance - 4 <= edge <= distance + 4)
        if tree is None:
            tree = (value, [record["id"]], {})
            continue
        node = tree
        while True:
            edge = (value ^ node[0]).bit_count()
            if edge == 0:
                node[1].append(record["id"])
                break
            if edge not in node[2]:
                node[2][edge] = (value, [record["id"]], {})
                break
            node = node[2][edge]
    actual = {(p["left"], p["right"], p["distance"]) for p in pairs}
    if actual != expected or len(actual) != len(pairs):
        raise ValueError("Missing/duplicate/unexpected perceptual candidates")


def verify(root):
    release = json.loads((root / "release.json").read_text(encoding="utf-8"))
    for name, expected in release["files_sha256"].items():
        if digest(root / name) != expected:
            raise ValueError(f"Release checksum mismatch: {name}")
    records = read_jsonl(root / "manifest.jsonl")
    primary = read_jsonl(root / "primary.jsonl")
    taxonomy = json.loads((root / "taxonomy.json").read_text(encoding="utf-8"))
    registry = {r["class_key"]: r["class_id"] for r in taxonomy["classes"]}
    by_id = {r["id"]: r for r in records}
    if len(by_id) != len(records):
        raise ValueError("Duplicate IDs")
    verify_exact_conflicts(records)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for number, _ in enumerate(pool.map(lambda r: verify_image(root, r), records), 1):
            if number % 5000 == 0:
                print(f"Verified {number} images", flush=True)
    groups = defaultdict(set)
    for record in records:
        if record["class_key"] != f"{record['crop']}:{record['label']}" or registry[record["class_key"]] != record["class_id"]:
            raise ValueError("Taxonomy mismatch")
        if record["split"] != "unassigned" or record["review_status"] != "not_reviewed":
            raise ValueError("Unexpected split/review claim")
        for field in ("source_sha256", "image_sha256", "derivative_group_id", "leaf_id", "plant_id", "plot_id", "session_id"):
            if record.get(field):
                scope = record["source"] if field.endswith("_id") and field != "derivative_group_id" else ""
                groups[field, scope, record[field]].add(record["leakage_group_id"])
    if any(len(group) != 1 for group in groups.values()):
        raise ValueError("Related images cross leakage groups")
    if primary != [r for r in records if r["eligible_primary"]]:
        raise ValueError("Primary selection mismatch")
    for field in ("source_sha256", "image_sha256"):
        if len({r[field] for r in primary}) != len(primary):
            raise ValueError(f"Exact duplicate in primary: {field}")
    if any(r["label_conflict"] or r["variant"] != "color" or not r["source_eligible"] for r in primary):
        raise ValueError("Ineligible primary record")
    pairs = read_jsonl(root / "perceptual-candidates.jsonl")
    verify_perceptual_completeness(records, pairs)
    for pair in pairs:
        left, right = by_id[pair["left"]], by_id[pair["right"]]
        distance = (int(left["dhash"], 16) ^ int(right["dhash"], 16)).bit_count()
        if distance != pair["distance"] or distance > 4 or left["leakage_group_id"] != right["leakage_group_id"]:
            raise ValueError("Invalid perceptual candidate/group")
    report = json.loads((root / "report.json").read_text(encoding="utf-8"))
    if report["records"] != len(records) or report["primary_records"] != len(primary):
        raise ValueError("Report count mismatch")
    if report["primary_by_class"] != dict(Counter(r["class_key"] for r in primary)):
        raise ValueError("Report class distribution mismatch")
    result = {"result": "passed", "records": len(records), "primary": len(primary)}
    print(json.dumps(result), flush=True)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path)
    verify(parser.parse_args().release.resolve())
