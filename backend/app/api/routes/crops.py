from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_crop_service, get_current_user
from app.models.user import User
from app.schemas.common import ListResponse
from app.schemas.crop import CropCreate, CropRead, CropSignalRead, CropUpdate
from app.services.crop_service import CropService

router = APIRouter(prefix="/crops", tags=["crops"])


@router.get("/signals", response_model=ListResponse[CropSignalRead])
async def list_crop_signals(
    crop_service: CropService = Depends(get_crop_service),
) -> ListResponse[CropSignalRead]:
    items = crop_service.list_crop_signals()
    return ListResponse(items=items, total=len(items))


@router.get("", response_model=ListResponse[CropRead])
async def list_crops(
    user: User = Depends(get_current_user),
    crop_service: CropService = Depends(get_crop_service),
) -> ListResponse[CropRead]:
    items = await crop_service.list_crops(user)
    return ListResponse(items=items, total=len(items))


@router.post("/model-defaults", response_model=ListResponse[CropRead])
async def ensure_model_default_crops(
    user: User = Depends(get_current_user),
    crop_service: CropService = Depends(get_crop_service),
) -> ListResponse[CropRead]:
    items = await crop_service.ensure_supported_crops(user)
    return ListResponse(items=items, total=len(items))


@router.post("", response_model=CropRead, status_code=201)
async def create_crop(
    payload: CropCreate,
    user: User = Depends(get_current_user),
    crop_service: CropService = Depends(get_crop_service),
) -> CropRead:
    return await crop_service.create_crop(user, payload)


@router.patch("/{crop_id}", response_model=CropRead)
async def update_crop(
    crop_id: str,
    payload: CropUpdate,
    user: User = Depends(get_current_user),
    crop_service: CropService = Depends(get_crop_service),
) -> CropRead:
    return await crop_service.update_crop(user, crop_id, payload)
