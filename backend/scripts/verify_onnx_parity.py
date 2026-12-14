"""Compare every MobileNet class score with the original verified checkpoint."""
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import torch

from app.inference.mobilenet_candidate import (
    MobileNetCandidate,
    prepare_candidate_image,
    prepare_onnx_tensor,
)
from app.inference.model_registry import load_model_registry
from scripts.reference_regression import DATASET, digest, select_rows
from scripts.training.classifier import image_transform

PROBABILITY_TOLERANCE = 1e-5


def ood_validation_rows() -> list[dict[str, str]]:
    release = json.loads((DATASET / "release.json").read_text(encoding="utf-8"))
    manifest = DATASET / "ood_validation.csv"
    if digest(manifest) != release["files_sha256"][manifest.name]:
        raise ValueError("OOD validation manifest hash mismatch")
    with manifest.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def candidate(runtime: str) -> MobileNetCandidate:
    manifest = load_model_registry()[f"mobilenet_v8_{runtime}"]
    path = manifest.resolve(None)
    manifest.verify(path)
    model = MobileNetCandidate(str(path), runtime=runtime)
    model._load_sync()
    return model


def main() -> None:
    torch.set_num_threads(1)
    original = candidate("pytorch")
    converted = candidate("onnx")
    leaves, ood = select_rows(), ood_validation_rows()
    biggest_delta = 0.0
    for row in leaves + ood:
        path = (DATASET / row["image"]).resolve()
        if not path.is_relative_to(DATASET.resolve()) or digest(path) != row["image_sha256"]:
            raise ValueError(f"Invalid image: {row['id']}")
        image = prepare_candidate_image(str(path), already_prepared=False)
        np.testing.assert_array_equal(prepare_onnx_tensor(image), image_transform(False)(image)[None].numpy())
        expected = np.asarray(original._probabilities(image))
        actual = np.asarray(converted._probabilities(image))
        np.testing.assert_allclose(actual, expected, rtol=0, atol=PROBABILITY_TOLERANCE)
        biggest_delta = max(biggest_delta, float(np.max(np.abs(actual - expected))))
        for indexes in (slice(None), slice(0, 5), slice(5, None)):
            if expected[indexes].argmax() != actual[indexes].argmax():
                raise ValueError(f"Top class differs on {row['id']}")
    print(json.dumps({
        "leaves": len(leaves), "ood": len(ood), "max_absolute_probability_delta": biggest_delta,
        "tolerance": PROBABILITY_TOLERANCE, "top_class_matches_global_and_both_crops": True,
        "providers": converted.model.get_providers(),
    }))


if __name__ == "__main__":
    main()
