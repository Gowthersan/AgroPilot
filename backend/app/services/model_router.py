from __future__ import annotations

from asyncio import to_thread
import os
from pathlib import Path
from time import perf_counter
from typing import Any

from app.core.config import Settings
from app.core.exceptions import AppException
from app.core.logging import get_logger
from app.core.observability import instrument_service
from app.inference.base import BaseInferenceModel, ModelPrediction
from app.inference.cropnet_cassava import CropNetCassavaModel
from app.inference.hf_resnet_plant_disease import HFResNetPlantDiseaseModel
from app.inference.mock_model import MockPlantDiseaseModel
from app.inference.model_registry import ModelManifest, load_model_registry
from app.inference.vit_crop_leaf_diseases import VITCropLeafDiseasesModel
from app.services.crop_signal_catalog import CropSignalCatalog

logger = get_logger(__name__)
MOBILENET_CANDIDATE = "mobilenet_v8_candidate"


@instrument_service
class ModelRouter:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.signal_catalog = CropSignalCatalog()
        registry = load_model_registry()
        self.manifests: dict[str, ModelManifest] = {}

        def register(model_key: str, override: str | None, *, variant: str | None = None) -> str:
            manifest = registry[variant or model_key]
            self.manifests[model_key] = manifest
            return str(manifest.resolve(override))

        self.models: dict[str, BaseInferenceModel] = {
            "cropnet_cassava": CropNetCassavaModel(
                register("cropnet_cassava", settings.cassava_model_path)
            ),
            "hf_resnet_plant_disease": HFResNetPlantDiseaseModel(
                register("hf_resnet_plant_disease", settings.general_resnet_model_path),
                settings.model_device,
            ),
            "vit_crop_leaf_diseases": VITCropLeafDiseasesModel(
                register("vit_crop_leaf_diseases", settings.vit_model_path),
                settings.model_device,
            ),
            "mock_plant_disease": MockPlantDiseaseModel(),
        }
        if settings.enable_mobilenet_candidate:
            from app.inference.mobilenet_candidate import MobileNetCandidate

            runtime = settings.mobilenet_candidate_runtime
            if runtime is None:
                configured_path = settings.mobilenet_candidate_path or ""
                runtime = "pytorch" if Path(configured_path).suffix.lower() == ".pt" else "onnx"
            self.models[MOBILENET_CANDIDATE] = MobileNetCandidate(
                register(
                    MOBILENET_CANDIDATE, settings.mobilenet_candidate_path, variant=f"mobilenet_v8_{runtime}"
                ),
                runtime=runtime,
            )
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
        if self.settings.allow_mock_inference:
            await self.models["mock_plant_disease"].load()

    async def predict(self, image_path: str, metadata: dict[str, Any]) -> ModelPrediction:
        signal = self.signal_catalog.require_supported(metadata.get("normalized_crop"))
        crop = signal.model_signal
        metadata = {**metadata, "normalized_crop": crop}
        warnings = [*self.load_warnings]
        reason = f"Culture {signal.model_signal} reconnue. Modèle prioritaire : {signal.primary_model}."

        for model_key in signal.supported_models:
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

        if self.settings.allow_mock_inference:
            return await self._mock_fallback(image_path, metadata, crop, warnings)
        raise AppException("No inference model available", 503, code="model_unavailable")

    async def predict_candidate(self, image_path: str, crop: str) -> ModelPrediction:
        candidate = self.models.get(MOBILENET_CANDIDATE)
        if candidate is None:
            raise AppException("Candidate inference is disabled", 404)
        signal = self.signal_catalog.require_supported(crop).model_signal
        if not candidate.supports_crop(signal):
            raise AppException("Crop not supported by candidate", 422, code="unsupported_crop")
        result = await self._predict_with_model(
            model_key=MOBILENET_CANDIDATE, image_path=image_path,
            metadata={"normalized_crop": signal}, crop=signal,
            router_reason="Évaluation explicite du candidat MobileNet V8.", warnings=[],
        )
        if result is None:
            raise AppException("Candidate unavailable", 503, code="model_unavailable")
        return result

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

    async def check_readiness(self) -> None:
        if self.settings.enable_real_models:
            ready = all(self.models[key].loaded for key in self.manifests)
        else:
            ready = self.settings.allow_mock_inference and self.models["mock_plant_disease"].loaded
        if not ready:
            raise AppException("Configured models are unavailable", 503, code="model_unavailable")

    async def _load_real_models(self) -> None:
        os.environ["USE_TF"] = "0"
        for model_key, model in self.models.items():
            if model_key == "mock_plant_disease":
                continue
            await self._load_model(model_key, model)

    async def _load_model(self, model_key: str, model: BaseInferenceModel) -> None:
        if model.loaded:
            return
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
            await to_thread(self.manifests[model_key].verify, Path(model.model_path))
            await model.load()
        except Exception as exc:
            model.load_error = str(exc)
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
        result.raw_output["artifact"] = self.manifests[model_key].trace()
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

    def model_versions(self) -> dict[str, Any]:
        return {
            key: {
                **manifest.trace(),
                "classes": manifest.classes,
                "loaded": self.models[key].loaded,
                "hash_verified": self.models[key].loaded,
            }
            for key, manifest in self.manifests.items()
        }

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

    def _duration_ms(self, started_at: float) -> float:
        return round((perf_counter() - started_at) * 1000, 2)
