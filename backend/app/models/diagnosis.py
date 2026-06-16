from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from beanie import Document
from pydantic import BaseModel, Field
from pymongo import ASCENDING, DESCENDING, IndexModel

from app.models.base import utc_now
from app.utils.id_generator import new_id


class DiagnosisStatus(StrEnum):
    healthy = "healthy"
    warning = "warning"
    sick = "sick"
    unknown = "unknown"


class Severity(StrEnum):
    none = "none"
    low = "low"
    moderate = "moderate"
    high = "high"
    critical = "critical"
    unknown = "unknown"


class UserValidation(StrEnum):
    pending = "pending"
    confirmed = "confirmed"
    rejected = "rejected"
    corrected = "corrected"


class ModelPredictionRecord(BaseModel):
    raw_label: str
    display_name_fr: str | None = None
    confidence: float
    rank: int = 1


class DecisionRecord(BaseModel):
    priority: str
    action: str
    reason: str


class Diagnosis(Document):
    diagnosis_id: str = Field(default_factory=lambda: new_id("dgn"))
    user_id: str
    crop_id: str | None = None
    crop_input: str | None = None
    normalized_crop: str | None = None
    image_urls: list[str] = Field(default_factory=list)
    selected_model: str
    model_predictions: list[ModelPredictionRecord] = Field(default_factory=list)
    top_prediction: ModelPredictionRecord | None = None
    confidence: float = 0.0
    health_score: int = 0
    severity: Severity = Severity.unknown
    status: DiagnosisStatus = DiagnosisStatus.unknown
    symptoms: list[str] = Field(default_factory=list)
    brief_diagnosis: str
    decisions: list[DecisionRecord] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    llm_summary: dict[str, Any] | None = None
    user_validation: UserValidation = UserValidation.pending
    user_comment: str | None = None
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    class Settings:
        name = "diagnoses"
        indexes = [
            IndexModel([("diagnosis_id", ASCENDING)], unique=True),
            IndexModel([("user_id", ASCENDING), ("created_at", DESCENDING)]),
            IndexModel([("crop_id", ASCENDING)]),
            IndexModel([("user_validation", ASCENDING)]),
        ]
