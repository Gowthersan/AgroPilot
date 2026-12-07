"""Offline quality screening and complementary DCT perceptual fingerprints."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

import numpy as np
from PIL import Image

from unified_sources import file_sha256

DCT = np.cos(np.pi * np.arange(8)[:, None] * (2 * np.arange(32) + 1) / 64)


def perceptual_hash(image):
    pixels = np.asarray(image.convert("L").resize((32, 32), Image.Resampling.LANCZOS), dtype=float)
    coefficients = DCT @ pixels @ DCT.T
    bits = coefficients > np.median(coefficients.reshape(-1)[1:])
    return f"{int(''.join('1' if bit else '0' for bit in bits.reshape(-1)), 2):016x}"


def inspect_image(root, record):
    path = (root / record["image"]).resolve()
    if not path.is_relative_to(root.resolve()) or file_sha256(path) != record["image_sha256"]:
        raise ValueError(f"Source changed or unsafe path: {record['id']}")
    with Image.open(path) as image:
        image.load()
        width, height = record["original_width"], record["original_height"]
        scale = 256 / max(width, height)
        w, h = max(1, round(width * scale)), max(1, round(height * scale))
        crop = image.crop(((256 - w) // 2, (256 - h) // 2, (256 + w) // 2, (256 + h) // 2))
        gray = np.asarray(crop.convert("L").resize((128, 128)), dtype=float)
        laplacian = -4 * gray[1:-1, 1:-1] + gray[:-2, 1:-1] + gray[2:, 1:-1] + gray[1:-1, :-2] + gray[1:-1, 2:]
        spread = float(np.percentile(gray, 99) - np.percentile(gray, 1))
        blur = float(laplacian.var())
        flags = []
        if min(width, height) < 64:
            flags.append("small_original")
        if spread < 24:
            flags.append("low_dynamic_range")
        if blur < 8:
            flags.append("low_laplacian_variance")
        return {"id": record["id"], "phash": perceptual_hash(image),
                "laplacian_variance": round(blur, 4), "dynamic_range": round(spread, 4),
                "quality_flags": flags, "automatic_unusable": min(width, height) < 32 or float(gray.std()) < 1}


def hash_pairs(records, field="phash", distance=6):
    """Pigeonhole index: radius+1 disjoint bands; always confirm full Hamming distance."""
    buckets, hashes, pairs = {}, {}, []
    bands = distance + 1
    for record in records:
        value = int(record[field], 16)
        keys = [(band, (value >> (64 * band // bands)) & ((1 << (64 * (band + 1) // bands - 64 * band // bands)) - 1))
                for band in range(bands)]
        candidates = set()
        for key in keys:
            candidates.update(buckets.get(key, []))
        for identifier in sorted(candidates):
            delta = (value ^ hashes[identifier]).bit_count()
            if delta <= distance:
                pairs.append({"left": identifier, "right": record["id"], "distance": delta, "method": field})
        hashes[record["id"]] = value
        for key in keys:
            buckets.setdefault(key, []).append(record["id"])
    return pairs


def scan(root, output):
    if output.exists():
        raise FileExistsError("Quality scan exists; choose a new output")
    rows = [json.loads(line) for line in (root / "primary.jsonl").read_text(encoding="utf-8").splitlines()]
    results = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for number, result in enumerate(pool.map(lambda r: inspect_image(root, r), rows), 1):
            results.append(result)
            if number % 3000 == 0:
                print(f"Quality scanned {number}", flush=True)
    output.mkdir(parents=True)
    (output / "quality.jsonl").write_text("".join(json.dumps(row) + "\n" for row in results), encoding="utf-8")
    pairs = hash_pairs(results)
    (output / "phash-pairs.jsonl").write_text("".join(json.dumps(pair) + "\n" for pair in pairs), encoding="utf-8")
    print(json.dumps({"scanned": len(rows), "flagged": sum(bool(r["quality_flags"]) for r in results),
                      "automatic_unusable": sum(r["automatic_unusable"] for r in results), "phash_pairs": len(pairs)}), flush=True)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    scan(args.release.resolve(), args.output.resolve())
