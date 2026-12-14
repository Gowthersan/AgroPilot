from __future__ import annotations

import secrets
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, Header, Request, UploadFile
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.inference.base import ModelPrediction
from app.models.user import User
from app.schemas.assistant import AssistantChatRequest, AssistantChatResponse
from app.schemas.diagnosis import DiagnosisAnalyzeResponse
from app.services.storage_service import StorageService
from app.utils.image_preprocessing import (
    InvalidImageError,
    LowQualityImageError,
    decode_rgb_upload,
    image_quality_metadata,
)


async def require_internal_token(x_internal_token: str = Header(default="")) -> None:
    expected = get_settings().ml_internal_token
    if not expected:
        raise AppException("ML internal authentication is not configured", 503)
    if not secrets.compare_digest(x_internal_token, expected):
        raise AppException("Invalid service credentials", 401)


router = APIRouter(prefix="/internal", dependencies=[Depends(require_internal_token)])


@router.post("/inference", response_model=DiagnosisAnalyzeResponse)
async def inference(
    request: Request,
    file: UploadFile = File(...),
    diagnosis_id: str = Form(..., pattern=r"^[A-Za-z0-9_-]{1,100}$"),
    user_id: str = Form(default="internal", pattern=r"^[A-Za-z0-9_-]{1,100}$"),
    crop: str | None = Form(default=None),
    location: str | None = Form(default=None),
    plot_name: str | None = Form(default=None),
    symptoms: str | None = Form(default=None),
    notes: str | None = Form(default=None),
) -> DiagnosisAnalyzeResponse:
    temporary_id = uuid4().hex
    try:
        return await request.app.state.diagnosis_service.analyze(
            user=User(user_id=temporary_id, full_name=user_id), file=file, crop=crop,
            diagnosis_id=diagnosis_id, location=location, plot_name=plot_name,
            symptoms=symptoms, notes=notes,
        )
    finally:
        image = Path(get_settings().upload_dir) / temporary_id / diagnosis_id / "image.jpg"
        image.unlink(missing_ok=True)
        if image.parent.exists():
            image.parent.rmdir()
            image.parent.parent.rmdir()


class InternalChatRequest(BaseModel):
    user: User
    payload: AssistantChatRequest


@router.post("/inference/candidate", response_model=ModelPrediction)
async def candidate_inference(
    request: Request,
    file: UploadFile = File(...),
    crop: str = Form(...),
) -> ModelPrediction:
    settings = get_settings()
    if not settings.enable_mobilenet_candidate:
        raise AppException("Candidate inference is disabled", 404)
    data = await StorageService(settings).read_image_upload(file)
    try:
        image = await run_in_threadpool(decode_rgb_upload, data)
        await run_in_threadpool(image_quality_metadata, image)
    except LowQualityImageError as exc:
        raise AppException(str(exc), 422, code="low_quality_image") from exc
    except InvalidImageError as exc:
        raise AppException(str(exc), 400) from exc
    with TemporaryDirectory(prefix="agropilot-candidate-") as directory:
        image = Path(directory) / "upload"
        await run_in_threadpool(image.write_bytes, data)
        return await request.app.state.model_router.predict_candidate(str(image), crop)


@router.post("/chat", response_model=AssistantChatResponse)
async def chat(request: Request, body: InternalChatRequest) -> AssistantChatResponse:
    return await request.app.state.llm_advisor_service.chat(user=body.user, payload=body.payload)
