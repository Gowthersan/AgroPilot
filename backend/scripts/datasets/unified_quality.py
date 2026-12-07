"""Exact exclusions and conservative perceptual review groups, without auto-labeling."""
from collections import defaultdict
from hashlib import sha256

from PIL import Image


def difference_hash(image):
    pixels = list(image.convert("L").resize((9, 8), Image.Resampling.LANCZOS).getdata())
    value = 0
    for row in range(8):
        for column in range(8):
            value = (value << 1) | (pixels[row * 9 + column] > pixels[row * 9 + column + 1])
    return f"{value:016x}"


def exact_exclusions(records):
    parent = {r["id"]: r["id"] for r in records}

    def root(identifier):
        while parent[identifier] != identifier:
            parent[identifier] = parent[parent[identifier]]
            identifier = parent[identifier]
        return identifier

    seen = {}
    for record in records:
        for field in ("source_sha256", "image_sha256"):
            key = (field, record[field])
            if key in seen:
                parent[root(record["id"])] = root(seen[key])
            seen[key] = record["id"]
    groups = defaultdict(list)
    for record in records:
        groups[root(record["id"])].append(record)
    for group in groups.values():
        conflict = len({r["class_key"] for r in group}) > 1
        candidates = [r for r in group if r["source_eligible"]]
        primary = min(candidates, key=lambda r: r["id"]) if candidates else None
        for record in group:
            record["exact_group_id"] = min(r["id"] for r in group)
            record["label_conflict"] = conflict
            record["duplicate_of"] = primary["id"] if primary and record is not primary else None
            record["eligible_primary"] = bool(
                record is primary and not conflict and record["quality_status"] == "decoded"
            )


def perceptual_candidates(records, distance=4):
    """Five disjoint bands guarantee a shared band for any 64-bit hash at distance <=4."""
    buckets = defaultdict(list)
    hashes = {}
    pairs = []
    for record in records:
        if record["variant"] != "color" or record["quality_status"] != "decoded":
            continue
        value = int(record["dhash"], 16)
        candidates = set()
        keys = [(band, (value >> offset) & ((1 << width) - 1))
                for band, (offset, width) in enumerate(((0, 13), (13, 13), (26, 13), (39, 13), (52, 12)))]
        for key in keys:
            candidates.update(buckets[key])
        for identifier in sorted(candidates):
            delta = (value ^ hashes[identifier]).bit_count()
            if delta <= distance:
                pairs.append({"left": identifier, "right": record["id"], "distance": delta})
        hashes[record["id"]] = value
        for key in keys:
            buckets[key].append(record["id"])
    return pairs


def assign_leakage_groups(records, pairs):
    parent = {r["id"]: r["id"] for r in records}

    def root(identifier):
        while parent[identifier] != identifier:
            parent[identifier] = parent[parent[identifier]]
            identifier = parent[identifier]
        return identifier

    def join(left, right):
        a, b = root(left), root(right)
        parent[max(a, b)] = min(a, b)

    seen = {}
    for record in records:
        for field in ("exact_group_id", "derivative_group_id", "leaf_id", "plant_id", "plot_id", "session_id"):
            value = record.get(field)
            if value:
                key = (field, record["source"] if field in ("leaf_id", "plant_id", "plot_id", "session_id") else "", value)
                if key in seen:
                    join(record["id"], seen[key])
                seen[key] = record["id"]
    for pair in pairs:
        join(pair["left"], pair["right"])
    for record in records:
        record["leakage_group_id"] = sha256(root(record["id"]).encode()).hexdigest()
