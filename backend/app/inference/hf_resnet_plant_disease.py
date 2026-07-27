from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from PIL import Image

from app.inference.base import BaseInferenceModel, ModelPrediction, ModelUnavailableError
from app.inference.crop_conditioning import build_conditioned_predictions


RESNET_CROP_PREFIXES = {
    "apple": ("Apple___",),
    "pomme": ("Apple___",),
    "corn": ("Corn_(maize)___",),
    "maize": ("Corn_(maize)___",),
    "mais": ("Corn_(maize)___",),
    "ma\u00efs": ("Corn_(maize)___",),
    "tomato": ("Tomato___",),
    "tomate": ("Tomato___",),
    "potato": ("Potato___",),
    "pomme de terre": ("Potato___",),
    "pepper": ("Pepper,_bell___",),
    "poivron": ("Pepper,_bell___",),
    "grape": ("Grape___",),
    "raisin": ("Grape___",),
}


class HFResNetPlantDiseaseModel(BaseInferenceModel):
    model_key = "hf_resnet_plant_disease"
    model_type = "huggingface_image_classification"
    supported_crops = [
        "apple",
        "pomme",
        "corn",
        "maize",
        "mais",
        "maïs",
        "tomato",
        "tomate",
        "potato",
        "pomme de terre",
        "pepper",
        "poivron",
        "grape",
        "raisin",
    ]

    def __init__(self, model_path: str, device: str = "cpu"):
        self.model_path = model_path
        self.device = device
        self.processor = None
        self.model = None
        self.torch = None
        self.loaded = False
        self.load_error = None

    async def load(self) -> None:
        if self.loaded:
            return
        await asyncio.to_thread(self._load_sync)

    def _load_sync(self) -> None:
        try:
            self._validate_artifacts()
            import torch
            from transformers import AutoImageProcessor, AutoModelForImageClassification

            self.processor = AutoImageProcessor.from_pretrained(
                self.model_path,
                local_files_only=True,
                use_fast=False,
            )
            self.model = AutoModelForImageClassification.from_pretrained(
                self.model_path,
                local_files_only=True,
            )
            self.model.to(self.device)
            self.model.eval()
            self.torch = torch
            self.loaded = True
            self.load_error = None
        except Exception as exc:
            self.loaded = False
            self.load_error = str(exc)
            raise ModelUnavailableError(
                f"Cannot load local model at {self.model_path}: {exc}"
            ) from exc

    async def predict(self, image_path: str, metadata: dict[str, Any]) -> ModelPrediction:
        if not self.loaded or self.processor is None or self.model is None or self.torch is None:
            raise ModelUnavailableError(f"Model {self.model_path} is not loaded")
        return await asyncio.to_thread(self._predict_sync, image_path, metadata)

    def _predict_sync(self, image_path: str, metadata: dict[str, Any]) -> ModelPrediction:
        image = Image.open(image_path).convert("RGB")
        inputs = self.processor(images=image, return_tensors="pt")
        inputs = {key: value.to(self.device) for key, value in inputs.items()}
        with self.torch.no_grad():
            outputs = self.model(**inputs)
            probabilities = self.torch.nn.functional.softmax(outputs.logits, dim=-1)[0]
        conditioned = build_conditioned_predictions(
            probabilities=probabilities.detach().cpu().tolist(),
            id2label=self.model.config.id2label,
            normalized_crop=metadata.get("normalized_crop"),
            crop_prefixes=RESNET_CROP_PREFIXES,
        )
        predictions = conditioned.predictions

        return ModelPrediction(
            selected_model=self.model_key,
            model_path=self.model_path,
            model_type=self.model_type,
            supported_crop=self.supports_crop(metadata.get("normalized_crop")),
            predictions=predictions,
            confidence=predictions[0].confidence if predictions else 0.0,
            raw_output=conditioned.raw_output,
            warnings=conditioned.warnings,
        )

    def _validate_artifacts(self) -> None:
        path = Path(self.model_path)
        required_files = (
            path / "config.json",
            path / "preprocessor_config.json",
            path / "model.safetensors",
        )
        missing_files = [str(file) for file in required_files if not file.is_file()]
        if missing_files:
            raise FileNotFoundError(
                "Incomplete Hugging Face model. Missing: " + ", ".join(missing_files)
            )
