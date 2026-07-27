from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from app.inference.base import BaseInferenceModel, ModelPrediction, PredictionItem


class MockPlantDiseaseModel(BaseInferenceModel):
    model_key = "mock_plant_disease"
    model_path = "mock://agropilot/mock-plant-disease"
    model_type = "deterministic_mock"
    supported_crops = [
        "manioc",
        "cassava",
        "corn",
        "mais",
        "maïs",
        "maize",
        "tomato",
        "tomate",
        "rice",
        "riz",
        "potato",
        "pomme de terre",
        "pepper",
        "poivron",
        "grape",
        "raisin",
        "apple",
        "pomme",
        "wheat",
        "ble",
        "blé",
    ]

    labels_by_crop = {
        "manioc": ["cassava_mosaic_disease", "cassava_bacterial_blight", "cassava_healthy"],
        "cassava": ["cassava_mosaic_disease", "cassava_bacterial_blight", "cassava_healthy"],
        "corn": ["Corn___Common_rust", "Corn___Northern_Leaf_Blight", "Corn___healthy"],
        "mais": ["Corn___Common_rust", "Corn___Northern_Leaf_Blight", "Corn___healthy"],
        "maïs": ["Corn___Common_rust", "Corn___Northern_Leaf_Blight", "Corn___healthy"],
        "maize": ["Corn___Common_rust", "Corn___Northern_Leaf_Blight", "Corn___healthy"],
        "tomato": ["Tomato___Late_blight", "Tomato___Bacterial_spot", "Tomato___healthy"],
        "tomate": ["Tomato___Late_blight", "Tomato___Bacterial_spot", "Tomato___healthy"],
        "rice": ["Rice Leaf Blast", "Rice Brown Spot", "Rice Healthy"],
        "riz": ["Rice Leaf Blast", "Rice Brown Spot", "Rice Healthy"],
        "potato": ["Potato___Late_blight", "Potato___Early_blight", "Potato___healthy"],
        "pomme de terre": ["Potato___Late_blight", "Potato___Early_blight", "Potato___healthy"],
        "pepper": ["Pepper___Bacterial_spot", "Pepper___healthy", "leaf_spot_suspected"],
        "poivron": ["Pepper___Bacterial_spot", "Pepper___healthy", "leaf_spot_suspected"],
        "grape": ["Grape___Black_rot", "Grape___Leaf_blight", "Grape___healthy"],
        "raisin": ["Grape___Black_rot", "Grape___Leaf_blight", "Grape___healthy"],
        "apple": ["Apple___Apple_scab", "Apple___Black_rot", "Apple___healthy"],
        "pomme": ["Apple___Apple_scab", "Apple___Black_rot", "Apple___healthy"],
        "wheat": ["Wheat Leaf Rust", "Wheat Leaf Blight", "Wheat Healthy"],
        "ble": ["Wheat Leaf Rust", "Wheat Leaf Blight", "Wheat Healthy"],
        "blé": ["Wheat Leaf Rust", "Wheat Leaf Blight", "Wheat Healthy"],
    }

    async def load(self) -> None:
        self.loaded = True

    async def predict(self, image_path: str, metadata: dict[str, Any]) -> ModelPrediction:
        crop = (metadata.get("normalized_crop") or "unknown").lower()
        labels = self.labels_by_crop.get(crop, ["leaf_spot_suspected", "nutrient_stress_possible", "healthy"])
        digest = hashlib.sha256(Path(image_path).read_bytes()).digest()
        offset = digest[0] % len(labels)
        ordered = labels[offset:] + labels[:offset]
        base_confidence = 0.72 + (digest[1] % 15) / 100
        predictions = [
            PredictionItem(raw_label=label, confidence=round(max(base_confidence - rank * 0.12, 0.1), 4), rank=rank + 1)
            for rank, label in enumerate(ordered[:3])
        ]
        return ModelPrediction(
            selected_model=self.model_key,
            model_path=self.model_path,
            model_type=self.model_type,
            supported_crop=crop in self.supported_crops,
            is_fallback=True,
            predictions=predictions,
            confidence=predictions[0].confidence,
            raw_output={"source": "deterministic_hash_mock"},
            warnings=["Fallback mock utilisé: aucun modèle réel disponible ou inference impossible."],
            router_reason="Fallback MVP pour garder le diagnostic disponible.",
        )
