from __future__ import annotations

import shutil
from pathlib import Path

import kagglehub
from huggingface_hub import snapshot_download

BACKEND_ROOT = Path(__file__).resolve().parents[1]
MODEL_ROOT = BACKEND_ROOT / "app" / "models" / "models-ml"

MODEL_TARGETS = {
    "cropnet": MODEL_ROOT / "01-cropnet-cassava",
    "resnet": MODEL_ROOT / "02-agri-plant-disease-resnet50",
    "vit": MODEL_ROOT / "03-crop-leaf-diseases-vit",
}


def main() -> None:
    MODEL_ROOT.mkdir(parents=True, exist_ok=True)
    download_cropnet()
    download_hugging_face_models()
    verify_required_files()
    print(f"All model artifacts are ready in {MODEL_ROOT}")


def download_cropnet() -> None:
    source = Path(
        kagglehub.model_download(
            "google/cropnet/tensorFlow2/classifier-cassava-disease-v1"
        )
    )
    target = MODEL_TARGETS["cropnet"]
    target.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source / "saved_model.pb", target / "saved_model.pb")
    shutil.copytree(source / "variables", target / "variables", dirs_exist_ok=True)


def download_hugging_face_models() -> None:
    download_hugging_face_model(
        repository="mesabo/agri-plant-disease-resnet50",
        target=MODEL_TARGETS["resnet"],
    )
    download_hugging_face_model(
        repository="wambugu71/crop_leaf_diseases_vit",
        target=MODEL_TARGETS["vit"],
    )


def download_hugging_face_model(repository: str, target: Path) -> None:
    snapshot_download(
        repo_id=repository,
        local_dir=target,
        allow_patterns=[
            "config.json",
            "preprocessor_config.json",
            "model.safetensors",
        ],
    )


def verify_required_files() -> None:
    required_files = (
        MODEL_TARGETS["cropnet"] / "saved_model.pb",
        MODEL_TARGETS["cropnet"] / "variables" / "variables.index",
        MODEL_TARGETS["cropnet"]
        / "variables"
        / "variables.data-00000-of-00001",
        MODEL_TARGETS["resnet"] / "config.json",
        MODEL_TARGETS["resnet"] / "preprocessor_config.json",
        MODEL_TARGETS["resnet"] / "model.safetensors",
        MODEL_TARGETS["vit"] / "config.json",
        MODEL_TARGETS["vit"] / "preprocessor_config.json",
        MODEL_TARGETS["vit"] / "model.safetensors",
    )
    missing_files = [str(path) for path in required_files if not path.is_file()]
    if missing_files:
        raise RuntimeError("Model download incomplete: " + ", ".join(missing_files))


if __name__ == "__main__":
    main()
