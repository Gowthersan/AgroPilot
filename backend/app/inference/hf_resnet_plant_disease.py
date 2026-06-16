from __future__ import annotations

import asyncio
from typing import Any

from PIL import Image

from app.inference.base import BaseInferenceModel, ModelPrediction, ModelUnavailableError, PredictionItem


class HFResNetPlantDiseaseModel(BaseInferenceModel):
    model_key = "hf_resnet_plant_disease"
    model_type = "huggingface_image_classification"
    supported_crops = [
        "apple",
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

    async def load(self) -> None:
        if self.loaded:
            return
        await asyncio.to_thread(self._load_sync)

    def _load_sync(self) -> None:
        try:
            import torch
            from transformers import AutoImageProcessor, AutoModelForImageClassification

            self.processor = AutoImageProcessor.from_pretrained(
                self.model_path,
                local_files_only=True,
            )
            self.model = AutoModelForImageClassification.from_pretrained(
                self.model_path,
                local_files_only=True,
            )
            self.model.to(self.device)
            self.model.eval()
            self.torch = torch
            self.loaded = True
        except Exception as exc:
            self.loaded = False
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
            count = min(3, probabilities.shape[0])
            scores, indexes = self.torch.topk(probabilities, k=count)

        predictions = []
        for rank, (score, index) in enumerate(zip(scores.tolist(), indexes.tolist()), start=1):
            label = self.model.config.id2label.get(index, str(index))
            predictions.append(
                PredictionItem(raw_label=label, confidence=round(float(score), 4), rank=rank)
            )

        return ModelPrediction(
            selected_model=self.model_key,
            model_path=self.model_path,
            model_type=self.model_type,
            supported_crop=self.supports_crop(metadata.get("normalized_crop")),
            predictions=predictions,
            confidence=predictions[0].confidence if predictions else 0.0,
            raw_output={"top_k": [item.model_dump() for item in predictions]},
        )
