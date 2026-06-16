from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user, get_user_service
from app.models.user import User
from app.schemas.user import UserRead, UserStats, UserUpdate
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserRead)
async def get_profile(
    user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
) -> UserRead:
    return user_service.to_read(user)


@router.patch("/me", response_model=UserRead)
async def update_profile(
    payload: UserUpdate,
    user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
) -> UserRead:
    return await user_service.update_profile(user, payload)


@router.get("/me/stats", response_model=UserStats)
async def get_stats(
    user: User = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service),
) -> UserStats:
    return await user_service.stats(user)
