from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.feedback import FeedbackValidation


class FeedbackCreate(BaseModel):
    validation: FeedbackValidation
    corrected_crop: str | None = Field(default=None, max_length=100)
    corrected_disease: str | None = Field(default=None, max_length=160)
    comment: str | None = Field(default=None, max_length=1000)
    useful_decisions: bool | None = None


class FeedbackRead(BaseModel):
    id: str
    diagnosis_id: str
    user_id: str
    validation: FeedbackValidation
    corrected_crop: str | None = None
    corrected_disease: str | None = None
    comment: str | None = None
    useful_decisions: bool | None = None
    created_at: datetime
