from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.models.diagnosis import DiagnosisStatus, Severity, UserValidation


class CropResult(BaseModel):
    input: str | None
    normalized: str | None
    confidence: float


class ModelResult(BaseModel):
    selected_model: str
    model_path: str
    model_type: str
    supported_crop: bool
    is_fallback: bool
    router_reason: str
    predictions: list[dict[str, Any]]
    raw_output: dict[str, Any] = Field(default_factory=dict)


class AdvisorResult(BaseModel):
    source: str
    model: str | None = None
    used_fallback: bool = False
    fallback_reason: str | None = None


class PredictionResult(BaseModel):
    raw_label: str
    display_name_fr: str
    confidence: float
    severity: Severity
    health_score: int
    status: DiagnosisStatus


class AnalysisResult(BaseModel):
    brief_diagnosis: str
    observed_symptoms: list[str]
    possible_causes: list[str]


class DecisionResult(BaseModel):
    priority: str
    action: str
    reason: str


class FeedbackHint(BaseModel):
    can_validate: bool = True
    validation_endpoint: str


class DiagnosisAnalyzeResponse(BaseModel):
    status: str = "success"
    diagnosis_id: str
    crop: CropResult
    model: ModelResult
    advisor: AdvisorResult
    prediction: PredictionResult
    analysis: AnalysisResult
    decisions: list[DecisionResult]
    warnings: list[str]
    feedback: FeedbackHint


class DiagnosisRead(BaseModel):
    id: str
    user_id: str
    crop_id: str | None = None
    crop_input: str | None = None
    normalized_crop: str | None = None
    image_urls: list[str]
    selected_model: str
    model_predictions: list[dict[str, Any]]
    top_prediction: dict[str, Any] | None
    confidence: float
    health_score: int
    severity: Severity
    status: DiagnosisStatus
    symptoms: list[str]
    brief_diagnosis: str
    decisions: list[DecisionResult]
    warnings: list[str]
    llm_summary: dict[str, Any] | None = None
    user_validation: UserValidation
    user_comment: str | None = None
    created_at: datetime
    updated_at: datetime


class DiagnosisHistoryResponse(BaseModel):
    status: str = "success"
    items: list[DiagnosisRead]
    total: int


class TrainingDataRow(BaseModel):
    image_path: str
    crop: str | None
    predicted_label: str | None
    corrected_label: str | None
    confidence: float
    user_comment: str | None
    validation: UserValidation
    created_at: datetime
