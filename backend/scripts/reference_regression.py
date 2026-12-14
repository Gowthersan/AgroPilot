"""Check private V8 validation images through the candidate HTTP endpoint."""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DATASET = ROOT / "datasets/agropilot-unified/v8"
REFERENCE = ROOT / "scripts/reference_candidate_v8.json"
KEYS = ("id", "image", "image_sha256", "class_key", "crop")
RELEASE_SHA256 = "9479d7d5354d914ad4ceff6c9940607654674113e1637a89b907801cd4bd2e30"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def select_rows():
    from app.inference.mobilenet_candidate import EXPECTED_CLASSES
    release_path = DATASET / "release.json"
    if digest(release_path) != RELEASE_SHA256:
        raise ValueError("V8 release hash mismatch")
    release = json.loads(release_path.read_text(encoding="utf-8"))
    manifest = DATASET / "validation.csv"
    if digest(manifest) != release["files_sha256"]["validation.csv"]:
        raise ValueError("Validation manifest hash mismatch")
    with manifest.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    selected = []
    for label in EXPECTED_CLASSES:
        matches = sorted((r for r in rows if r["class_key"] == label), key=lambda r: r["id"])
        if len(matches) < 6:
            raise ValueError(f"Insufficient validation samples: {label}")
        selected.extend({key: row[key] for key in KEYS} for row in matches[:6])
    return selected


def run(rows):
    from fastapi.testclient import TestClient
    from app.core.config import get_settings
    from app.main import app
    results = []
    with TemporaryDirectory() as directory, patch.multiple(
        get_settings(), enable_real_models=True, enable_llm_advisor=False,
        enable_mobilenet_candidate=True, mobilenet_candidate_runtime="onnx", mobilenet_candidate_path=None,
        cassava_model_path=str(Path(directory) / "missing-cassava"),
        general_resnet_model_path=str(Path(directory) / "missing-resnet"),
        vit_model_path=str(Path(directory) / "missing-vit"), ml_internal_token="reference-test",
    ), TestClient(app) as client:
        if not app.state.model_router.models["mobilenet_v8_candidate"].loaded:
            raise ValueError("Candidate did not load during app startup")
        headers = {"X-Internal-Token": "reference-test"}
        versions = client.get("/models", headers=headers)
        versions.raise_for_status()
        active = versions.json()["models"]["mobilenet_v8_candidate"]
        if not active["hash_verified"] or active["runtime"] != "onnx":
            raise ValueError("Expected a verified ONNX candidate")
        for row in rows:
            path = (DATASET / row["image"]).resolve()
            if not path.is_relative_to(DATASET.resolve()) or digest(path) != row["image_sha256"]:
                raise ValueError(f"Image hash mismatch: {row['id']}")
            response = client.post("/internal/inference/candidate", headers=headers,
                data={"crop": row["crop"]}, files={"file": ("image.jpg", path.read_bytes(), "image/jpeg")})
            if response.status_code != 200:
                raise ValueError(f"API rejected {row['id']}: {response.status_code} {response.text}")
            payload = response.json()
            if payload["selected_model"] != "mobilenet_v8_candidate" or payload["is_fallback"]:
                raise ValueError("Unexpected model or fallback")
            trace = payload["raw_output"]["artifact"]
            if any(trace[key] != active[key] for key in ("version", "runtime", "artifact_sha256")):
                raise ValueError("Expected the ONNX artifact trace")
            results.append({"label": payload["predictions"][0]["raw_label"],
                            "confidence": payload["predictions"][0]["confidence"]})
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--initialize", action="store_true")
    args = parser.parse_args()
    if args.initialize:
        if REFERENCE.exists():
            raise FileExistsError("Reference exists; review changes before replacing it")
        rows = select_rows()
        expected = run(rows)
        reference = {"schema": 1, "split": "validation", "samples": [dict(row, expected=result)
                     for row, result in zip(rows, expected, strict=True)]}
        REFERENCE.write_text(json.dumps(reference, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    else:
        reference = json.loads(REFERENCE.read_text(encoding="utf-8"))
        rows = reference["samples"]
        if reference["schema"] != 1 or reference["split"] != "validation" or len(rows) != 54:
            raise ValueError("Invalid reference corpus")
        if [{key: row[key] for key in KEYS} for row in rows] != select_rows():
            raise ValueError("Reference differs from validation release")
        for row, actual in zip(rows, run(rows), strict=True):
            expected = row["expected"]
            if actual["label"] != expected["label"] or abs(actual["confidence"] - expected["confidence"]) > 0.0001:
                raise AssertionError(f"Inference regression: {row['id']}")
    print(f"Candidate API reference: {len(rows)} images passed")


if __name__ == "__main__":
    main()
