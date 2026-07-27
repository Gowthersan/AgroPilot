from __future__ import annotations

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer

from app.core.config import get_settings
from app.core.logging import set_user_context
from app.core.security import decode_access_token
from app.models.user import User, UserRole
from app.services.auth_service import AuthService
from app.services.crop_service import CropService
from app.services.diagnosis_service import DiagnosisService
from app.services.feedback_service import FeedbackService
from app.services.llm_advisor_service import LLMAdvisorService
from app.services.model_router import ModelRouter
from app.services.user_service import UserService

settings = get_settings()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.api_prefix}/auth/login")


async def get_current_user(
    request: Request,
    token: str = Depends(oauth2_scheme),
) -> User:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_access_token(token)
        user_id = payload.get("sub")
    except ValueError as exc:
        raise credentials_error from exc
    if not user_id:
        raise credentials_error
    user = await User.find_one(User.user_id == user_id)
    if user is None:
        raise credentials_error
    request.state.user_id = user.user_id
    set_user_context(user.user_id)
    return user


async def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != UserRole.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required")
    return user


def get_auth_service(request: Request) -> AuthService:
    return request.app.state.auth_service


def get_user_service(request: Request) -> UserService:
    return request.app.state.user_service


def get_crop_service(request: Request) -> CropService:
    return request.app.state.crop_service


def get_diagnosis_service(request: Request) -> DiagnosisService:
    return request.app.state.diagnosis_service


def get_feedback_service(request: Request) -> FeedbackService:
    return request.app.state.feedback_service


def get_model_router(request: Request) -> ModelRouter:
    return request.app.state.model_router


def get_llm_advisor_service(request: Request) -> LLMAdvisorService:
    return request.app.state.llm_advisor_service
