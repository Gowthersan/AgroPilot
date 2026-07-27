from __future__ import annotations

from fastapi import status

from app.core.exceptions import AppException
from app.core.observability import instrument_service
from app.models.base import utc_now
from app.models.diagnosis import Diagnosis, UserValidation
from app.models.feedback import Feedback
from app.models.user import User
from app.schemas.feedback import FeedbackCreate, FeedbackRead


@instrument_service
class FeedbackService:
    async def add_feedback(
        self, user: User, diagnosis_id: str, payload: FeedbackCreate
    ) -> FeedbackRead:
        diagnosis = await Diagnosis.find_one(
            Diagnosis.diagnosis_id == diagnosis_id,
            Diagnosis.user_id == user.user_id,
        )
        if diagnosis is None:
            raise AppException("Diagnosis not found", status.HTTP_404_NOT_FOUND)

        feedback = Feedback(
            diagnosis_id=diagnosis_id,
            user_id=user.user_id,
            validation=payload.validation,
            corrected_crop=payload.corrected_crop,
            corrected_disease=payload.corrected_disease,
            comment=payload.comment,
            useful_decisions=payload.useful_decisions,
        )
        await feedback.insert()

        diagnosis.user_validation = UserValidation(payload.validation.value)
        diagnosis.user_comment = payload.comment or payload.corrected_disease
        if payload.corrected_crop:
            diagnosis.normalized_crop = payload.corrected_crop
        if payload.corrected_disease and diagnosis.top_prediction:
            diagnosis.top_prediction.display_name_fr = payload.corrected_disease
        diagnosis.updated_at = utc_now()
        await diagnosis.save()
        return self.to_read(feedback)

    async def list_user_feedback(self, user: User) -> list[FeedbackRead]:
        feedbacks = await Feedback.find(Feedback.user_id == user.user_id).sort("-created_at").to_list()
        return [self.to_read(item) for item in feedbacks]

    def to_read(self, feedback: Feedback) -> FeedbackRead:
        return FeedbackRead(
            id=feedback.feedback_id,
            diagnosis_id=feedback.diagnosis_id,
            user_id=feedback.user_id,
            validation=feedback.validation,
            corrected_crop=feedback.corrected_crop,
            corrected_disease=feedback.corrected_disease,
            comment=feedback.comment,
            useful_decisions=feedback.useful_decisions,
            created_at=feedback.created_at,
        )
