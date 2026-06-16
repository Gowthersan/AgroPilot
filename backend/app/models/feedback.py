from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from beanie import Document
from pydantic import Field
from pymongo import ASCENDING, IndexModel

from app.models.base import utc_now
from app.utils.id_generator import new_id


class FeedbackValidation(StrEnum):
    confirmed = "confirmed"
    rejected = "rejected"
    corrected = "corrected"


class Feedback(Document):
    feedback_id: str = Field(default_factory=lambda: new_id("fbk"))
    diagnosis_id: str
    user_id: str
    validation: FeedbackValidation
    corrected_crop: str | None = None
    corrected_disease: str | None = None
    comment: str | None = None
    useful_decisions: bool | None = None
    created_at: datetime = Field(default_factory=utc_now)

    class Settings:
        name = "feedbacks"
        indexes = [
            IndexModel([("feedback_id", ASCENDING)], unique=True),
            IndexModel([("diagnosis_id", ASCENDING)]),
            IndexModel([("user_id", ASCENDING)]),
        ]
