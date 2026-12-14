from __future__ import annotations

import asyncio
from typing import Any

import numpy as np

from app.inference.base import BaseInferenceModel, ModelPrediction, ModelUnavailableError, PredictionItem
from app.utils.image_preprocessing import prepare_pil_image


class CropNetCassavaModel(BaseInferenceModel):
    model_key = "cropnet_cassava"
    model_type = "tensorflow_saved_model"
    supported_crops = ["manioc", "cassava"]
    labels = [
        "cassava_bacterial_blight",
        "cassava_brown_streak_disease",
        "cassava_green_mite",
        "cassava_mosaic_disease",
        "cassava_healthy",
        "unknown",
    ]

    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model = None
        self.tensorflow = None
        self.loaded = False
        self.load_error = None

    async def load(self) -> None:
        if self.loaded:
            return
        await asyncio.to_thread(self._load_sync)

    def _load_sync(self) -> None:
        try:
            from pathlib import Path

            path = Path(self.model_path)
            required_files = (
                path / "saved_model.pb",
                path / "variables" / "variables.index",
                path / "variables" / "variables.data-00000-of-00001",
            )
            missing_files = [str(file) for file in required_files if not file.is_file()]
            if missing_files:
                raise FileNotFoundError(
                    "Incomplete TensorFlow SavedModel. Missing: " + ", ".join(missing_files)
                )
            import tensorflow as tf

            self.model = tf.saved_model.load(str(path))
            self.tensorflow = tf
            self.loaded = True
            self.load_error = None
        except Exception as exc:
            self.loaded = False
            self.load_error = str(exc)
            raise ModelUnavailableError(
                f"Cannot load local CropNet cassava model at {self.model_path}: {exc}"
            ) from exc

    async def predict(self, image_path: str, metadata: dict[str, Any]) -> ModelPrediction:
        if not self.loaded or self.model is None or self.tensorflow is None:
            raise ModelUnavailableError("CropNet cassava model is not loaded")
        return await asyncio.to_thread(self._predict_sync, image_path, metadata)

    def _predict_sync(self, image_path: str, metadata: dict[str, Any]) -> ModelPrediction:
        image = prepare_pil_image(image_path, size=(224, 224))
        array = np.asarray(image).astype("float32") / 255.0
        batch = np.expand_dims(array, axis=0)
        tensor = self.tensorflow.convert_to_tensor(batch)
        raw_scores = self.model(tensor, training=False)
        scores = np.asarray(raw_scores)[0]
        top_indexes = scores.argsort()[-3:][::-1]

        predictions = []
        for rank, index in enumerate(top_indexes, start=1):
            label = self.labels[index] if index < len(self.labels) else str(index)
            predictions.append(
                PredictionItem(raw_label=label, confidence=round(float(scores[index]), 4), rank=rank)
            )

        return ModelPrediction(
            selected_model=self.model_key,
            model_path=self.model_path,
            model_type=self.model_type,
            supported_crop=self.supports_crop(metadata.get("normalized_crop")),
            predictions=predictions,
            confidence=predictions[0].confidence if predictions else 0.0,
            raw_output={
                "top_k": [item.model_dump() for item in predictions],
                "all_probabilities": [
                    {"class_index": index, "raw_label": label, "confidence": float(score)}
                    for index, (label, score) in enumerate(zip(self.labels, scores, strict=True))
                ],
            },
        )
