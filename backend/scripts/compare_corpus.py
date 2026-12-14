"""Prepare a strict comparison on an explicitly supplied, already prepared corpus.

CSV columns: id,image,class_key. Image paths are relative to --image-root.
Only classes explicitly mapped for every model are included in the shared cohort.
"""
from __future__ import annotations

import argparse
import asyncio
from collections import Counter
import csv
from hashlib import file_digest
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.core.config import get_settings
from app.inference.mobilenet_candidate import EXPECTED_CLASSES, MobileNetCandidate
from app.services.model_router import ModelRouter


def load_rows(manifest: Path, image_root: Path, common: set[str], crop_prefix: str):
    root = image_root.resolve()
    rows, excluded, identifiers = [], Counter(), set()
    with manifest.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not {"id", "image", "class_key"}.issubset(reader.fieldnames or []):
            raise ValueError("CSV must contain id,image,class_key")
        for row in reader:
            identifier, label = row["id"].strip(), row["class_key"].strip()
            if not identifier or identifier in identifiers:
                raise ValueError("Missing or duplicated sample id")
            identifiers.add(identifier)
            if label not in EXPECTED_CLASSES:
                raise ValueError(f"Unknown class for sample {identifier}: {label}")
            if not label.startswith(crop_prefix):
                continue
            if label not in common:
                excluded[label] += 1
                continue
            path = (root / row["image"]).resolve()
            if not path.is_relative_to(root) or not path.is_file():
                raise ValueError(f"Invalid image for sample {identifier}")
            expected_hash = row.get("image_sha256")
            if expected_hash:
                with path.open("rb") as image:
                    actual_hash = file_digest(image, "sha256").hexdigest()
                if actual_hash != expected_hash:
                    raise ValueError(f"Image SHA-256 mismatch for sample {identifier}")
            rows.append((identifier, path, label))
    if not rows:
        raise ValueError("No samples in the strictly comparable classes")
    return rows, dict(excluded)


def summarize(truth: list[str], predicted: list[str | None], classes: list[str]):
    matrix = {label: Counter() for label in classes}
    for expected, actual in zip(truth, predicted, strict=True):
        matrix[expected][actual if actual in classes else "unmapped"] += 1
    per_class = {}
    for label in classes:
        tp = matrix[label][label]
        support = sum(matrix[label].values())
        predicted_count = sum(matrix[other][label] for other in classes)
        precision = tp / predicted_count if predicted_count else 0.0
        recall = tp / support if support else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        per_class[label] = {"support": support, "precision": precision, "recall": recall, "f1": f1}
    present = [v["f1"] for v in per_class.values() if v["support"]]
    return {"count": len(truth), "accuracy": sum(a == b for a, b in zip(truth, predicted)) / len(truth),
            "macro_f1_present_classes": sum(present) / len(present), "per_class": per_class,
            "confusion_matrix": {label: dict(counts) for label, counts in matrix.items()}}


async def compare(args):
    served = ModelRouter(get_settings()).models
    maps = json.loads((ROOT / "scripts/comparison_classes.json").read_text(encoding="utf-8"))
    models = [MobileNetCandidate(str(args.checkpoint))]
    if args.crop == "manioc":
        models.append(served["cropnet_cassava"])
        prefix = "cassava:"
    else:
        models.extend([served["hf_resnet_plant_disease"], served["vit_crop_leaf_diseases"]])
        prefix = "maize:"
    common = set(EXPECTED_CLASSES).intersection(*(set(maps[model.model_key].values()) for model in models[1:]))
    classes = sorted(label for label in common if label.startswith(prefix))
    rows, excluded = load_rows(args.manifest, args.image_root, set(classes), prefix)
    for model in models:
        await model.load()
    predictions = {model.model_key: [] for model in models}
    truth = []
    for number, (_, path, label) in enumerate(rows, start=1):
        truth.append(label)
        for model in models:
            result = await model.predict(str(path), {"normalized_crop": args.crop, "already_prepared": True})
            raw = result.predictions[0].raw_label
            canonical = raw if model.model_key == "mobilenet_v8_candidate" else maps[model.model_key].get(raw)
            predictions[model.model_key].append(canonical if canonical in classes else None)
        if number % 250 == 0 or number == len(rows):
            print(f"{args.crop}: {number}/{len(rows)} images evaluated", file=sys.stderr, flush=True)
    output = {"mapping_version": maps["version"], "classes": classes,
              "sample_ids": [row[0] for row in rows], "excluded_truth_classes": excluded,
              "samples": [{"id": row[0], "truth": truth[index],
                           "predictions": {key: value[index] for key, value in predictions.items()}}
                          for index, row in enumerate(rows)],
              "models": {key: summarize(truth, values, classes) for key, values in predictions.items()}}
    with args.manifest.open("rb") as stream:
        output["manifest_sha256"] = file_digest(stream, "sha256").hexdigest()
    print(json.dumps(output, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--image-root", required=True, type=Path)
    parser.add_argument("--crop", required=True, choices=("manioc", "maize"))
    asyncio.run(compare(parser.parse_args()))


if __name__ == "__main__":
    main()
