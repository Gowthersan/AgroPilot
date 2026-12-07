from __future__ import annotations

from fastapi import UploadFile, status

from app.core.exceptions import AppException
from app.core.logging import get_logger
from app.core.observability import instrument_service
from app.models.diagnosis import (
    DecisionRecord,
    DiagnosisStatus,
)
from app.models.user import User
from app.schemas.diagnosis import (
    AdvisorResult,
    AnalysisResult,
    CropResult,
    DecisionResult,
    DiagnosisAnalyzeResponse,
    FeedbackHint,
    ModelResult,
    PredictionResult,
)
from app.services.crop_signal_catalog import CropSignalCatalog
from app.services.llm_advisor_service import LLMAdvisorService
from app.services.model_router import ModelRouter
from app.services.recommendation_engine import RecommendationEngine
from app.services.storage_service import StorageService

logger = get_logger(__name__)


@instrument_service
class DiagnosisService:
    def __init__(
        self,
        *,
        crop_service: CropSignalCatalog,
        storage_service: StorageService,
        model_router: ModelRouter,
        recommendation_engine: RecommendationEngine,
        llm_advisor: LLMAdvisorService,
    ) -> None:
        self.crop_service = crop_service
        self.storage_service = storage_service
        self.model_router = model_router
        self.recommendation_engine = recommendation_engine
        self.llm_advisor = llm_advisor

    async def analyze(
        self,
        *,
        user: User,
        file: UploadFile,
        crop: str | None,
        diagnosis_id: str,
        location: str | None,
        plot_name: str | None,
        symptoms: str | None,
        notes: str | None,
    ) -> DiagnosisAnalyzeResponse:
        crop_input = crop
        self.crop_service.require_supported(crop_input)
        normalized_crop, crop_confidence = self.crop_service.normalize(crop_input)
        symptom_list = self._parse_symptoms(symptoms)
        stored_image = await self.storage_service.save_diagnosis_image(file, user.user_id, diagnosis_id)

        model_result = await self.model_router.predict(
            stored_image.local_path,
            {
                "user_id": user.user_id,
                "crop_input": crop_input,
                "normalized_crop": normalized_crop,
                "location": location,
                "plot_name": plot_name,
                "symptoms": symptom_list,
                "notes": notes,
            },
        )
        if not model_result.predictions:
            raise AppException("No prediction returned by inference model", status.HTTP_502_BAD_GATEWAY)

        top = model_result.predictions[0]
        normalized_prediction = self.recommendation_engine.normalize_prediction(
            top.raw_label,
            top.confidence,
            is_fallback=model_result.is_fallback,
        )
        top.display_name_fr = normalized_prediction["display_name_fr"]
        for item in model_result.predictions[1:]:
            item.display_name_fr = self.recommendation_engine.normalize_prediction(
                item.raw_label,
                item.confidence,
                is_fallback=model_result.is_fallback,
            )["display_name_fr"]

        advice = await self.llm_advisor.generate_advice(
            {
                "crop": normalized_crop or crop_input,
                "raw_label": top.raw_label,
                "display_name_fr": normalized_prediction["display_name_fr"],
                "confidence": top.confidence,
                "severity": normalized_prediction["severity"],
                "location": location,
                "symptoms": symptom_list,
                "notes": notes,
                "image_path": stored_image.local_path,
                "selected_model": model_result.selected_model,
                "status": normalized_prediction["status"],
                "is_fallback": model_result.is_fallback,
                "is_reliable": (
                    normalized_prediction["status"] != DiagnosisStatus.unknown
                ),
                "model_diagnostics": model_result.raw_output,
            }
        )

        decisions = [
            DecisionRecord(
                priority=str(item.get("priority", "medium")),
                action=str(item.get("action", "")),
                reason=str(item.get("reason", "")),
            )
            for item in advice.get("decisions", [])
            if item.get("action")
        ]
        warnings = [*model_result.warnings, *advice.get("warnings", [])]
        advisor_metadata = advice.get(
            "_advisor",
            {
                "source": "local",
                "model": None,
                "used_fallback": True,
                "fallback_reason": "missing_advisor_metadata",
            },
        )
        response = DiagnosisAnalyzeResponse(
            diagnosis_id=diagnosis_id,
            crop=CropResult(input=crop_input, normalized=normalized_crop, confidence=crop_confidence),
            model=ModelResult(
                selected_model=model_result.selected_model,
                model_path=model_result.model_path,
                model_type=model_result.model_type,
                supported_crop=model_result.supported_crop,
                is_fallback=model_result.is_fallback,
                router_reason=model_result.router_reason,
                predictions=[item.model_dump() for item in model_result.predictions],
                raw_output=model_result.raw_output,
            ),
            advisor=AdvisorResult(**advisor_metadata),
            prediction=PredictionResult(
                raw_label=top.raw_label,
                display_name_fr=normalized_prediction["display_name_fr"],
                confidence=top.confidence,
                severity=normalized_prediction["severity"],
                health_score=normalized_prediction["health_score"],
                status=normalized_prediction["status"],
            ),
            analysis=AnalysisResult(
                brief_diagnosis=advice["brief_diagnosis"],
                observed_symptoms=advice.get("observed_symptoms", []),
                possible_causes=advice.get("possible_causes", []),
            ),
            decisions=[DecisionResult(**item.model_dump()) for item in decisions],
            warnings=warnings,
            feedback=FeedbackHint(
                validation_endpoint=f"/api/v1/diagnosis/{diagnosis_id}/feedback"
            ),
        )
        response_payload = response.model_dump(mode="json")
        logger.info(
            "Diagnosis response generated",
            extra={
                "event": "diagnosis.response",
                "diagnosis_id": response_payload["diagnosis_id"],
                "crop": response_payload["crop"],
                "model": response_payload["model"],
                "advisor": response_payload["advisor"],
                "prediction": response_payload["prediction"],
                "analysis": response_payload["analysis"],
                "decisions": response_payload["decisions"],
                "warnings": response_payload["warnings"],
            },
        )
        return response

    def _parse_symptoms(self, symptoms: str | None) -> list[str]:
        if not symptoms:
            return []
        separators = [",", ";", "\n"]
        values = [symptoms]
        for separator in separators:
            values = [part for value in values for part in value.split(separator)]
        return [value.strip() for value in values if value.strip()]
