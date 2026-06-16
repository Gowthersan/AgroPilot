from __future__ import annotations

from typing import Any

from app.core.config import Settings
from app.core.logging import get_logger
from app.inference.base import BaseInferenceModel, ModelPrediction
from app.inference.cropnet_cassava import CropNetCassavaModel
from app.inference.hf_resnet_plant_disease import HFResNetPlantDiseaseModel
from app.inference.mock_model import MockPlantDiseaseModel
from app.inference.vit_crop_leaf_diseases import VITCropLeafDiseasesModel

logger = get_logger(__name__)


class ModelRouter:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.models: dict[str, BaseInferenceModel] = {
            "cropnet_cassava": CropNetCassavaModel(settings.cassava_model_path),
            "hf_resnet_plant_disease": HFResNetPlantDiseaseModel(
                settings.general_resnet_model_path,
                settings.model_device,
            ),
            "vit_crop_leaf_diseases": VITCropLeafDiseasesModel(
                settings.vit_model_path,
                settings.model_device,
            ),
            "mock_plant_disease": MockPlantDiseaseModel(),
        }
        self.load_warnings: list[str] = []

    async def load_models(self) -> None:
        if self.settings.enable_model_download:
            self.load_warnings.append("Automatic model download is disabled at runtime.")
        if self.settings.model_load_mode != "local":
            self.load_warnings.append("Only local model loading is supported by this backend.")
        if not self.settings.enable_real_models:
            self.load_warnings.append("Real models disabled by configuration.")
        else:
            for key, model in self.models.items():
                if key == "mock_plant_disease":
                    continue
                try:
                    await model.load()
                    logger.info("Loaded inference model %s", key)
                except Exception as exc:
                    warning = f"Model {key} unavailable: {exc}"
                    self.load_warnings.append(warning)
                    logger.warning(warning)
        if self.settings.enable_mock_fallback:
            await self.models["mock_plant_disease"].load()

    async def predict(self, image_path: str, metadata: dict[str, Any]) -> ModelPrediction:
        crop = (metadata.get("normalized_crop") or "").lower().strip()
        candidates, reason, warnings = self._candidate_models(crop)
        warnings.extend(self.load_warnings)

        for key in candidates:
            model = self.models[key]
            if not model.loaded:
                warnings.append(f"Model {key} non chargé, tentative du modèle suivant.")
                continue
            try:
                result = await model.predict(image_path, metadata)
                result.router_reason = reason
                result.warnings = [*warnings, *result.warnings]
                return result
            except Exception as exc:
                warnings.append(f"Inference {key} échouée: {exc}")
                logger.warning("Inference failed for %s: %s", key, exc)

        if self.settings.enable_mock_fallback:
            result = await self.models["mock_plant_disease"].predict(image_path, metadata)
            result.warnings = [*warnings, *result.warnings]
            return result

        raise RuntimeError("No inference model available")

    def status(self) -> dict[str, Any]:
        return {
            key: {"model_path": model.model_path, "loaded": model.loaded, "type": model.model_type}
            for key, model in self.models.items()
        }

    def _candidate_models(self, crop: str) -> tuple[list[str], str, list[str]]:
        warnings: list[str] = []
        if crop in {"manioc", "cassava"}:
            return (
                ["cropnet_cassava", "hf_resnet_plant_disease", "mock_plant_disease"],
                "Culture manioc détectée: routage prioritaire vers CropNet Cassava.",
                warnings,
            )
        if crop in {"riz", "rice", "wheat", "blé", "ble"}:
            return (
                ["vit_crop_leaf_diseases", "hf_resnet_plant_disease", "mock_plant_disease"],
                "Culture céréalière détectée: routage prioritaire vers ViT crop leaf diseases.",
                warnings,
            )
        if crop in {
            "maïs",
            "mais",
            "corn",
            "maize",
            "tomate",
            "tomato",
            "pomme de terre",
            "potato",
            "poivron",
            "pepper",
            "grape",
            "raisin",
            "apple",
            "pomme",
        }:
            secondary = ["vit_crop_leaf_diseases"] if crop in {"corn", "maize", "mais", "maïs", "potato", "pomme de terre"} else []
            return (
                ["hf_resnet_plant_disease", *secondary, "mock_plant_disease"],
                "Culture supportée par le modèle général ResNet50.",
                warnings,
            )
        warnings.append("Culture inconnue ou peu supportée: diagnostic indicatif avec modèle général.")
        return (
            ["hf_resnet_plant_disease", "vit_crop_leaf_diseases", "mock_plant_disease"],
            "Culture non reconnue: routage vers modèle général avec prudence.",
            warnings,
        )
