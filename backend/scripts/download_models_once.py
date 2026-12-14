from __future__ import annotations

import json
import shutil
from hashlib import file_digest
from pathlib import Path
from tempfile import TemporaryDirectory

import kagglehub
from huggingface_hub import snapshot_download

BACKEND_ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = BACKEND_ROOT / "app" / "data" / "model_registry.json"
SERVED_MODELS = ("cropnet_cassava", "hf_resnet_plant_disease", "vit_crop_leaf_diseases")


def verify_artifact(directory: Path, files: dict[str, str]) -> None:
    for name, expected in files.items():
        with (directory / name).open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"Unexpected SHA-256 for {directory.name}/{name}")


def source_directory(manifest: dict, cache: Path) -> Path:
    source = manifest["provenance"]
    if manifest["runtime"] == "tensorflow_saved_model":
        return Path(kagglehub.model_download(source["repository"]))
    return Path(snapshot_download(
        repo_id=source["repository"], revision=source["revision"],
        allow_patterns=list(manifest["files"]), cache_dir=cache,
    ))


def install(manifest: dict) -> None:
    target = BACKEND_ROOT / manifest["artifact_path"]
    if target.exists():
        verify_artifact(target, manifest["files"])
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as temp:
        staging = Path(temp) / target.name
        source = source_directory(manifest, Path(temp) / "cache")
        for name in manifest["files"]:
            destination = staging / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / name, destination)
        verify_artifact(staging, manifest["files"])
        staging.rename(target)


def main() -> None:
    registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    for key in SERVED_MODELS:
        install(registry[key])
    print("Verified local served artifacts.")


if __name__ == "__main__":
    main()
