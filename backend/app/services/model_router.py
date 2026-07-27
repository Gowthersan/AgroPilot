from __future__ import annotations

from time import perf_counter
from typing import Any

from app.core.config import Settings
from app.core.logging import get_logger
from app.core.observability import instrument_service
from app.inference.base import BaseInferenceModel, ModelPrediction
from app.inference.cropnet_cassava import CropNetCassavaModel
from app.inference.hf_resnet_plant_disease import HFResNetPlantDiseaseModel
from app.inference.mock_model import MockPlantDiseaseModel
from app.inference.vit_crop_leaf_diseases import VITCropLeafDiseasesModel
from app.services.crop_signal_catalog import CropSignal, CropSignalCatalog

logger = get_logger(__name__)


@instrument_service
class ModelRouter:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.signal_catalog = CropSignalCatalog()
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
        self.load_warnings.clear()
        if self.settings.enable_model_download:
            self.load_warnings.append("Automatic model download is disabled at runtime.")
        if self.settings.model_load_mode != "local":
            self.load_warnings.append("Only local model loading is supported by this backend.")
        if not self.settings.enable_real_models:
            self.load_warnings.append("Real models disabled by configuration.")
        else:
            await self._load_real_models()
        if self.settings.enable_mock_fallback:
            await self.models["mock_plant_disease"].load()

    async def predict(self, image_path: str, metadata: dict[str, Any]) -> ModelPrediction:
        crop = (metadata.get("normalized_crop") or "").lower().strip()
        candidates, reason, warnings = self._candidate_models(crop)
        warnings.extend(self.load_warnings)

        for model_key in candidates:
            result = await self._predict_with_model(
                model_key=model_key,
                image_path=image_path,
                metadata=metadata,
                crop=crop,
                router_reason=reason,
                warnings=warnings,
            )
            if result is not None:
                return result

        if self.settings.enable_mock_fallback:
            return await self._mock_fallback(image_path, metadata, crop, warnings)
        raise RuntimeError("No inference model available")

    def status(self) -> dict[str, Any]:
        return {
            key: {
                "model_path": model.model_path,
                "loaded": model.loaded,
                "type": model.model_type,
                "load_error": model.load_error,
            }
            for key, model in self.models.items()
        }

    async def _load_real_models(self) -> None:
        for model_key, model in self.models.items():
            if model_key == "mock_plant_disease":
                continue
            await self._load_model(model_key, model)

    async def _load_model(self, model_key: str, model: BaseInferenceModel) -> None:
        started_at = perf_counter()
        logger.info(
            "Inference model loading started",
            extra={
                "event": "model.load.started",
                "model": model_key,
                "model_type": model.model_type,
            },
        )
        try:
            await model.load()
        except Exception as exc:
            self.load_warnings.append(
                f"Le modèle réel {model_key} est indisponible. "
                "Consulte les logs backend ou /api/v1/health."
            )
            logger.exception(
                "Inference model loading failed",
                extra={
                    "event": "model.load.failed",
                    "model": model_key,
                    "model_type": model.model_type,
                    "duration_ms": self._duration_ms(started_at),
                    "error_type": type(exc).__name__,
                },
            )
            return
        logger.info(
            "Inference model loaded",
            extra={
                "event": "model.load.completed",
                "model": model_key,
                "model_type": model.model_type,
                "duration_ms": self._duration_ms(started_at),
            },
        )

    async def _predict_with_model(
        self,
        *,
        model_key: str,
        image_path: str,
        metadata: dict[str, Any],
        crop: str,
        router_reason: str,
        warnings: list[str],
    ) -> ModelPrediction | None:
        model = self.models[model_key]
        if not model.loaded:
            warnings.append(
                f"Le modèle {model_key} n'est pas chargé; un autre modèle réel est essayé."
            )
            logger.warning(
                "Inference model skipped because it is not loaded",
                extra={
                    "event": "model.inference.skipped",
                    "model": model_key,
                    "model_type": model.model_type,
                    "crop": crop,
                    "reason": model.load_error or "model_not_loaded",
                },
            )
            return None

        started_at = perf_counter()
        logger.info(
            "Model inference started",
            extra={
                "event": "model.inference.started",
                "model": model_key,
                "model_type": model.model_type,
                "crop": crop,
            },
        )
        try:
            result = await model.predict(image_path, metadata)
        except Exception as exc:
            warnings.append(
                f"L'inférence du modèle {model_key} a échoué; un autre modèle réel est essayé."
            )
            logger.exception(
                "Model inference failed",
                extra={
                    "event": "model.inference.failed",
                    "model": model_key,
                    "model_type": model.model_type,
                    "crop": crop,
                    "duration_ms": self._duration_ms(started_at),
                    "error_type": type(exc).__name__,
                },
            )
            return None

        result.router_reason = router_reason
        result.warnings = [*warnings, *result.warnings]
        logger.info(
            "Model inference completed",
            extra={
                "event": "model.inference.completed",
                "model": model_key,
                "model_type": result.model_type,
                "crop": crop,
                "confidence": result.confidence,
                "predictions": [
                    item.model_dump() for item in result.predictions
                ],
                "model_output": result.raw_output,
                "duration_ms": self._duration_ms(started_at),
            },
        )
        return result

    async def _mock_fallback(
        self,
        image_path: str,
        metadata: dict[str, Any],
        crop: str,
        warnings: list[str],
    ) -> ModelPrediction:
        result = await self.models["mock_plant_disease"].predict(image_path, metadata)
        result.router_reason = (
            "Aucun modèle réel n'a produit de résultat; fallback simulé utilisé."
        )
        result.warnings = [
            *warnings,
            "Aucun diagnostic réel n'a été produit. Le fallback est uniquement technique.",
        ]
        logger.warning(
            "Mock inference fallback used",
            extra={
                "event": "model.inference.fallback",
                "model": result.selected_model,
                "model_type": result.model_type,
                "crop": crop,
                "confidence": result.confidence,
            },
        )
        return result

    def _candidate_models(self, crop: str) -> tuple[list[str], str, list[str]]:
        warnings: list[str] = []
        signal = self.signal_catalog.get_supported(crop)
        if signal is not None:
            return self._supported_candidates(signal, warnings)
        warnings.append(
            "Culture inconnue ou peu supportée: diagnostic indicatif avec modèle général."
        )
        return (
            ["hf_resnet_plant_disease", "vit_crop_leaf_diseases"],
            "Culture non reconnue: routage vers modèle général avec prudence.",
            warnings,
        )

    def _supported_candidates(
        self,
        signal: CropSignal,
        warnings: list[str],
    ) -> tuple[list[str], str, list[str]]:
        candidates = [*signal.supported_models]
        if "hf_resnet_plant_disease" not in candidates:
            candidates.append("hf_resnet_plant_disease")
        return (
            candidates,
            f"Culture {signal.model_signal} reconnue: routage prioritaire vers "
            f"{signal.primary_model}.",
            warnings,
        )

    def _duration_ms(self, started_at: float) -> float:
        return round((perf_counter() - started_at) * 1000, 2)
