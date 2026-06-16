from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile

from app.api.deps import get_current_user, get_diagnosis_service, get_feedback_service
from app.models.user import User
from app.schemas.diagnosis import DiagnosisAnalyzeResponse, DiagnosisHistoryResponse, DiagnosisRead
from app.schemas.feedback import FeedbackCreate, FeedbackRead
from app.services.diagnosis_service import DiagnosisService
from app.services.feedback_service import FeedbackService

router = APIRouter(prefix="/diagnosis", tags=["diagnosis"])


@router.post("/analyze", response_model=DiagnosisAnalyzeResponse)
async def analyze(
    file: UploadFile = File(...),
    crop: str | None = Form(default=None),
    crop_id: str | None = Form(default=None),
    location: str | None = Form(default=None),
    plot_name: str | None = Form(default=None),
    symptoms: str | None = Form(default=None),
    notes: str | None = Form(default=None),
    user: User = Depends(get_current_user),
    diagnosis_service: DiagnosisService = Depends(get_diagnosis_service),
) -> DiagnosisAnalyzeResponse:
    return await diagnosis_service.analyze(
        user=user,
        file=file,
        crop=crop,
        crop_id=crop_id,
        location=location,
        plot_name=plot_name,
        symptoms=symptoms,
        notes=notes,
    )


@router.get("/history", response_model=DiagnosisHistoryResponse)
async def history(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    user: User = Depends(get_current_user),
    diagnosis_service: DiagnosisService = Depends(get_diagnosis_service),
) -> DiagnosisHistoryResponse:
    return await diagnosis_service.history(user, skip=skip, limit=limit)


@router.get("/{diagnosis_id}", response_model=DiagnosisRead)
async def get_diagnosis(
    diagnosis_id: str,
    user: User = Depends(get_current_user),
    diagnosis_service: DiagnosisService = Depends(get_diagnosis_service),
) -> DiagnosisRead:
    return await diagnosis_service.get_owned(user, diagnosis_id)


@router.post("/{diagnosis_id}/feedback", response_model=FeedbackRead, status_code=201)
async def add_feedback(
    diagnosis_id: str,
    payload: FeedbackCreate,
    user: User = Depends(get_current_user),
    feedback_service: FeedbackService = Depends(get_feedback_service),
) -> FeedbackRead:
    return await feedback_service.add_feedback(user, diagnosis_id, payload)
