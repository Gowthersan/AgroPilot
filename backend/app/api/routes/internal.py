from __future__ import annotations

import secrets
from uuid import uuid4
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, Header, Request, UploadFile
from pydantic import BaseModel

from app.core.config import get_settings
from app.core.exceptions import AppException
from app.models.user import User
from app.schemas.assistant import AssistantChatRequest, AssistantChatResponse
from app.schemas.diagnosis import DiagnosisAnalyzeResponse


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


@router.post("/chat", response_model=AssistantChatResponse)
async def chat(request: Request, body: InternalChatRequest) -> AssistantChatResponse:
    return await request.app.state.llm_advisor_service.chat(user=body.user, payload=body.payload)
