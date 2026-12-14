"""Evaluate the private MobileNet candidate against the frozen AgroPilot V8 release."""
from __future__ import annotations

import argparse
import csv
from hashlib import file_digest
from io import BytesIO
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
from PIL import Image, ImageFilter
import torch

from app.inference.mobilenet_candidate import EXPECTED_CLASSES, EXPECTED_SHA256, MobileNetCandidate
from scripts.compare_corpus import summarize
from scripts.training.classifier import image_transform

SAMPLE_KEYS = ("id", "image_sha256", "class_key", "split", "leakage_group_id")
VARIANTS = ("clean", "blur_radius_2", "jpeg_quality_25")


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def read_split(dataset, split, hashes):
    manifest = dataset / f"{split}.csv"
    if digest(manifest) != hashes[manifest.name]:
        raise ValueError(f"Manifest hash mismatch: {split}")
    with manifest.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows or len({row["id"] for row in rows}) != len(rows):
        raise ValueError(f"Empty split or duplicate IDs: {split}")
    return rows


def validated_paths(root, rows):
    paths = [(root / row["image"]).resolve() for row in rows]
    for row, path in zip(rows, paths, strict=True):
        if not path.is_relative_to(root) or digest(path) != row["image_sha256"]:
            raise ValueError(f"Invalid image: {row['id']}")
    return paths


def verify_freeze(dataset, hashes, rows):
    freeze = dataset / "test-freeze.json"
    if digest(freeze) != hashes[freeze.name]:
        raise ValueError("Frozen index SHA-256 mismatch")
    expected = json.loads(freeze.read_text(encoding="utf-8"))["samples"]
    by_id = {row["id"]: row for row in expected}
    if len(by_id) != len(expected) or len(by_id) != len(rows):
        raise ValueError("Frozen index size mismatch")
    actual = {r["id"]: {key: r[key] or None for key in SAMPLE_KEYS} for r in rows}
    if actual != by_id:
        raise ValueError("Frozen test index differs from the release")


def image_tensor(path, variant, transform):
    with Image.open(path) as source:
        image = source.convert("RGB")
    if variant == "blur_radius_2":
        image = image.filter(ImageFilter.GaussianBlur(2))
    if variant == "jpeg_quality_25":
        with BytesIO() as encoded:
            image.save(encoded, format="JPEG", quality=25)
            encoded.seek(0)
            with Image.open(encoded) as decoded:
                image = decoded.convert("RGB")
    return transform(image)


@torch.inference_mode()
def predict_probabilities(model, paths, variant):
    transform = image_transform(False)
    batches = []
    for start in range(0, len(paths), 32):
        tensors = [image_tensor(path, variant, transform) for path in paths[start:start + 32]]
        batches.append(model(torch.stack(tensors)).softmax(dim=1).numpy())
    return np.concatenate(batches)


def rescale(probabilities, temperature):
    logits = np.log(np.maximum(probabilities.astype(np.float64), 1e-30)) / temperature
    exponentials = np.exp(logits - logits.max(axis=1, keepdims=True))
    return exponentials / exponentials.sum(axis=1, keepdims=True)


def cross_entropy(probabilities, truth):
    correct = probabilities[np.arange(len(truth)), truth]
    return float(-np.log(np.maximum(correct, 1e-30)).mean())


def crop_scores(probabilities, rows):
    masks = np.array([[label.startswith(row["crop"] + ":") for label in EXPECTED_CLASSES] for row in rows])
    if not masks.any(axis=1).all():
        raise ValueError("Unknown declared crop")
    return np.where(masks, probabilities, -1)


def report_variant(probabilities, rows, temperature, threshold):
    labels = [row["class_key"] for row in rows]
    scaled = rescale(probabilities, temperature)
    scores = crop_scores(scaled, rows)
    conditioned = [EXPECTED_CLASSES[index] for index in scores.argmax(axis=1)]
    decision = [label if score >= threshold else None
                for label, score in zip(conditioned, scores.max(axis=1), strict=True)]
    diseases = [i for i, label in enumerate(labels) if not label.endswith(":healthy")]
    return {
        "global": summarize(labels, [EXPECTED_CLASSES[i] for i in probabilities.argmax(axis=1)], EXPECTED_CLASSES),
        "crop_conditioned": summarize(labels, conditioned, EXPECTED_CLASSES),
        "with_rejection": summarize(labels, decision, EXPECTED_CLASSES),
        "retained": sum(value is not None for value in decision),
        "diseased_leaves": len(diseases),
        "diseased_predicted_healthy": sum(
            decision[i] is not None and decision[i].endswith(":healthy") for i in diseases
        ),
    }


def fit_validation(model, study, dataset, validation, ood_validation):
    index_path = study / "validation-index.csv"
    values_path = study / "MobileNet-42.npy"
    hashes = json.loads((study / "integrite.json").read_text(encoding="utf-8"))
    if hashes.get("MobileNet-42.pt") != EXPECTED_SHA256:
        raise ValueError("Kaggle probabilities do not belong to the candidate archive")
    for artifact in (index_path, values_path):
        if digest(artifact) != hashes[artifact.name]:
            raise ValueError(f"Invalid Kaggle artifact: {artifact.name}")
    with index_path.open(encoding="utf-8", newline="") as stream:
        index = list(csv.DictReader(stream))
    by_id = {row["id"]: row for row in validation}
    if {r["id"]: r["class_key"] for r in index} != {r["id"]: r["class_key"] for r in validation}:
        raise ValueError("Kaggle validation index differs from the release")
    probs = np.load(values_path, allow_pickle=False)
    truth = [EXPECTED_CLASSES.index(r["class_key"]) for r in index]
    if probs.shape != (len(truth), len(EXPECTED_CLASSES)) or len(index) != len(validation):
        raise ValueError("Invalid Kaggle probability dimensions")
    if not ((0 <= probs).all() and (probs <= 1).all() and np.allclose(probs.sum(axis=1), 1)):
        raise ValueError("Invalid Kaggle probabilities")
    grid = np.geomspace(0.25, 4.0, 129)
    temperature = float(min(grid, key=lambda t: cross_entropy(rescale(probs, t), truth)))
    ood_scores = rescale(predict_probabilities(model, validated_paths(dataset, ood_validation), "clean"), temperature)
    # Require at least 95% rejection on validation. On this small set it means every image.
    max_ood_scores = sorted(ood_scores.max(axis=1))
    threshold = float(np.nextafter(max_ood_scores[int(np.ceil(0.95 * len(ood_validation))) - 1], np.inf))
    scaled = rescale(probs, temperature)
    known = crop_scores(scaled, [by_id[r["id"]] for r in index])
    retained = known.max(axis=1) >= threshold
    healthy = np.array([label.endswith(":healthy") for label in EXPECTED_CLASSES])
    diseased = ~healthy[truth]
    detected = ~healthy[known.argmax(axis=1)]
    return {
        "temperature": temperature, "threshold": threshold,
        "nll_raw": cross_entropy(probs, truth), "nll_calibrated": cross_entropy(scaled, truth),
        "in_domain_n": len(validation), "in_domain_retained": int(retained.sum()),
        "diseased_n": int(diseased.sum()),
        "diseased_detected": int((diseased & detected & retained).sum()),
        "ood_n": len(ood_validation), "ood_rejected": int((ood_scores.max(axis=1) < threshold).sum()),
    }


def fit_release_validation(args, dataset):
    release_path = dataset / "release.json"
    metadata_path = args.study / "metadata.json"
    study_hashes = json.loads((args.study / "integrite.json").read_text(encoding="utf-8"))
    if digest(metadata_path) != study_hashes["metadata.json"]:
        raise ValueError("Invalid Kaggle metadata")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    if (metadata["classes"] != EXPECTED_CLASSES or metadata["illustration"] != "MobileNet-42"
            or metadata["smoke"] or metadata["test_read"]):
        raise ValueError("Kaggle metadata does not describe the full validation run")
    if digest(release_path) != metadata["release"]:
        raise ValueError("Release differs from the executed study")
    hashes = json.loads(release_path.read_text(encoding="utf-8"))["files_sha256"]
    validation = read_split(dataset, "validation", hashes)
    ood_validation = read_split(dataset, "ood_validation", hashes)
    candidate = MobileNetCandidate(str(args.checkpoint.resolve()))
    candidate._load_sync()
    fitted = fit_validation(candidate.model, args.study, dataset, validation, ood_validation)
    return candidate, metadata, hashes, validation, ood_validation, fitted


def evaluate(args):
    torch.set_num_threads(args.threads)
    dataset = args.dataset.resolve()
    candidate, metadata, hashes, validation, ood_validation, fitted = fit_release_validation(args, dataset)
    if args.validation_only:
        return fitted
    print(json.dumps({"validation_frozen_before_test": fitted}), file=sys.stderr, flush=True)

    test = read_split(dataset, "test", hashes)
    ood = read_split(dataset, "ood_test", hashes)
    verify_freeze(dataset, hashes, test + ood)
    development_rows = read_split(dataset, "train", hashes) + validation + ood_validation
    for key in ("id", "source_sha256", "image_sha256", "leakage_group_id"):
        development = {row[key] for row in development_rows if row[key]}
        if development.intersection(row[key] for row in test + ood):
            raise ValueError(f"Test and development splits share {key}")
    test_images = validated_paths(dataset, test)
    ood_images = validated_paths(dataset, ood)
    temperature, threshold = fitted["temperature"], fitted["threshold"]
    ood_probs = rescale(predict_probabilities(candidate.model, ood_images, "clean"), temperature)
    reports = {}
    for variant in VARIANTS:
        probs = predict_probabilities(candidate.model, test_images, variant)
        reports[variant] = report_variant(probs, test, temperature, threshold)
        print(f"completed: {variant} ({len(test)})", file=sys.stderr, flush=True)
    return {
        "release_sha256": metadata["release"], "checkpoint_sha256": digest(args.checkpoint),
        "test_freeze_sha256": hashes["test-freeze.json"], "validation": fitted, "test": reports,
        "ood_test": {"n": len(ood), "rejected_for_both_crops": int((ood_probs.max(axis=1) < threshold).sum())},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--study", type=Path, required=True)
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--validation-only", action="store_true")
    print(json.dumps(evaluate(parser.parse_args()), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
