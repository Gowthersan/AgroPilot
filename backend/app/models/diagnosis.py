from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field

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
