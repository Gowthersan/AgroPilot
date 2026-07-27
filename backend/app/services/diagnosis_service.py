from __future__ import annotations

from fastapi import UploadFile, status

from app.core.exceptions import AppException
from app.core.logging import get_logger
from app.core.observability import instrument_service
from app.models.base import utc_now
from app.models.crop import Crop
from app.models.decision import Decision
from app.models.diagnosis import (
    DecisionRecord,
    Diagnosis,
    DiagnosisStatus,
    ModelPredictionRecord,
    UserValidation,
)
from app.models.user import User
from app.schemas.diagnosis import (
    AdvisorResult,
    AnalysisResult,
    CropResult,
    DecisionResult,
    DiagnosisAnalyzeResponse,
    DiagnosisHistoryResponse,
    DiagnosisRead,
    FeedbackHint,
    ModelResult,
    PredictionResult,
    TrainingDataRow,
)
from app.services.crop_service import CropService
from app.services.llm_advisor_service import LLMAdvisorService
from app.services.model_router import ModelRouter
from app.services.recommendation_engine import RecommendationEngine
from app.services.storage_service import StorageService
from app.utils.id_generator import new_id

logger = get_logger(__name__)


@instrument_service
class DiagnosisService:
    def __init__(
        self,
        *,
        crop_service: CropService,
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
        crop_id: str | None,
        location: str | None,
        plot_name: str | None,
        symptoms: str | None,
        notes: str | None,
    ) -> DiagnosisAnalyzeResponse:
        owned_crop = await self.crop_service.get_owned_crop(user, crop_id) if crop_id else None
        if crop_id and owned_crop is None:
            raise AppException("Crop not found", status.HTTP_404_NOT_FOUND)

        crop_input = crop or self._crop_signal_from(owned_crop)
        normalized_crop, crop_confidence = self.crop_service.normalize_crop(crop_input)
        diagnosis_id = new_id("dgn")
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
        model_predictions = [
            ModelPredictionRecord(
                raw_label=item.raw_label,
                display_name_fr=item.display_name_fr,
                confidence=item.confidence,
                rank=item.rank,
            )
            for item in model_result.predictions
        ]

        diagnosis = Diagnosis(
            diagnosis_id=diagnosis_id,
            user_id=user.user_id,
            crop_id=crop_id,
            crop_input=crop_input,
            normalized_crop=normalized_crop,
            image_urls=[stored_image.public_url],
            selected_model=model_result.selected_model,
            model_predictions=model_predictions,
            top_prediction=model_predictions[0],
            confidence=top.confidence,
            health_score=normalized_prediction["health_score"],
            severity=normalized_prediction["severity"],
            status=normalized_prediction["status"],
            symptoms=symptom_list,
            brief_diagnosis=advice["brief_diagnosis"],
            decisions=decisions,
            warnings=warnings,
            llm_summary=advice,
        )
        await diagnosis.insert()
        await self.storage_service.record_asset(
            user_id=user.user_id,
            diagnosis_id=diagnosis_id,
            file=file,
            stored_image=stored_image,
        )
        await self._record_decisions(user.user_id, diagnosis_id, decisions)
        await self.crop_service.update_crop_health(
            crop_id, normalized_prediction["status"], normalized_prediction["health_score"]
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

    async def history(self, user: User, skip: int = 0, limit: int = 20) -> DiagnosisHistoryResponse:
        total = await Diagnosis.find(Diagnosis.user_id == user.user_id).count()
        diagnoses = (
            await Diagnosis.find(Diagnosis.user_id == user.user_id)
            .sort("-created_at")
            .skip(skip)
            .limit(limit)
            .to_list()
        )
        return DiagnosisHistoryResponse(items=[self.to_read(item) for item in diagnoses], total=total)

    async def get_owned(self, user: User, diagnosis_id: str) -> DiagnosisRead:
        diagnosis = await Diagnosis.find_one(
            Diagnosis.diagnosis_id == diagnosis_id,
            Diagnosis.user_id == user.user_id,
        )
        if diagnosis is None:
            raise AppException("Diagnosis not found", status.HTTP_404_NOT_FOUND)
        return self.to_read(diagnosis)

    async def export_training_data(self) -> list[TrainingDataRow]:
        diagnoses = await Diagnosis.find_all().sort("-created_at").to_list()
        rows: list[TrainingDataRow] = []
        for diagnosis in diagnoses:
            if diagnosis.user_validation == UserValidation.pending:
                continue
            top_prediction = diagnosis.top_prediction
            corrected_label = (
                diagnosis.top_prediction.display_name_fr
                if diagnosis.user_validation == UserValidation.corrected and diagnosis.top_prediction
                else None
            )
            rows.append(
                TrainingDataRow(
                    image_path=diagnosis.image_urls[0] if diagnosis.image_urls else "",
                    crop=diagnosis.normalized_crop or diagnosis.crop_input,
                    predicted_label=top_prediction.raw_label if top_prediction else None,
                    corrected_label=corrected_label,
                    confidence=diagnosis.confidence,
                    user_comment=diagnosis.user_comment,
                    validation=diagnosis.user_validation,
                    created_at=diagnosis.created_at,
                )
            )
        return rows

    def to_read(self, diagnosis: Diagnosis) -> DiagnosisRead:
        return DiagnosisRead(
            id=diagnosis.diagnosis_id,
            user_id=diagnosis.user_id,
            crop_id=diagnosis.crop_id,
            crop_input=diagnosis.crop_input,
            normalized_crop=diagnosis.normalized_crop,
            image_urls=diagnosis.image_urls,
            selected_model=diagnosis.selected_model,
            model_predictions=[item.model_dump() for item in diagnosis.model_predictions],
            top_prediction=diagnosis.top_prediction.model_dump() if diagnosis.top_prediction else None,
            confidence=diagnosis.confidence,
            health_score=diagnosis.health_score,
            severity=diagnosis.severity,
            status=diagnosis.status,
            symptoms=diagnosis.symptoms,
            brief_diagnosis=diagnosis.brief_diagnosis,
            decisions=[DecisionResult(**item.model_dump()) for item in diagnosis.decisions],
            warnings=diagnosis.warnings,
            llm_summary=diagnosis.llm_summary,
            user_validation=diagnosis.user_validation,
            user_comment=diagnosis.user_comment,
            created_at=diagnosis.created_at,
            updated_at=diagnosis.updated_at,
        )

    async def _record_decisions(
        self, user_id: str, diagnosis_id: str, decisions: list[DecisionRecord]
    ) -> None:
        if not decisions:
            return
        await Decision.insert_many(
            [
                Decision(
                    user_id=user_id,
                    diagnosis_id=diagnosis_id,
                    priority=decision.priority,
                    action=decision.action,
                    reason=decision.reason,
                )
                for decision in decisions
            ]
        )

    def _parse_symptoms(self, symptoms: str | None) -> list[str]:
        if not symptoms:
            return []
        separators = [",", ";", "\n"]
        values = [symptoms]
        for separator in separators:
            values = [part for value in values for part in value.split(separator)]
        return [value.strip() for value in values if value.strip()]

    def _crop_signal_from(self, crop: Crop | None) -> str | None:
        if crop is None:
            return None
        return crop.model_signal or crop.name
