from __future__ import annotations

import json
from pathlib import Path

from fastapi import status

from app.core.exceptions import AppException
from app.models.base import utc_now
from app.models.crop import Crop, CropStatus
from app.models.user import User
from app.schemas.crop import CropCreate, CropRead, CropUpdate


class CropService:
    def __init__(self) -> None:
        self.aliases = self._load_aliases()

    def _load_aliases(self) -> dict[str, list[str]]:
        path = Path(__file__).resolve().parents[1] / "data" / "crop_aliases.json"
        if not path.exists():
            return {}
        return json.loads(path.read_text(encoding="utf-8"))

    def normalize_crop(self, crop: str | None) -> tuple[str | None, float]:
        if not crop:
            return None, 0.0
        value = crop.lower().strip()
        for normalized, aliases in self.aliases.items():
            candidates = [normalized, *aliases]
            if value in [candidate.lower() for candidate in candidates]:
                return normalized, 0.92
            if any(candidate.lower() in value for candidate in candidates):
                return normalized, 0.82
        return value, 0.55

    async def list_crops(self, user: User) -> list[CropRead]:
        crops = await Crop.find(Crop.user_id == user.user_id).sort("-created_at").to_list()
        return [self.to_read(crop) for crop in crops]

    async def create_crop(self, user: User, payload: CropCreate) -> CropRead:
        crop = Crop(user_id=user.user_id, **payload.model_dump())
        await crop.insert()
        return self.to_read(crop)

    async def update_crop(self, user: User, crop_id: str, payload: CropUpdate) -> CropRead:
        crop = await Crop.find_one(Crop.crop_id == crop_id, Crop.user_id == user.user_id)
        if crop is None:
            raise AppException("Crop not found", status.HTTP_404_NOT_FOUND)
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(crop, key, value)
        crop.updated_at = utc_now()
        await crop.save()
        return self.to_read(crop)

    async def get_owned_crop(self, user: User, crop_id: str) -> Crop | None:
        return await Crop.find_one(Crop.crop_id == crop_id, Crop.user_id == user.user_id)

    async def update_crop_health(self, crop_id: str | None, status_value: str, health_score: int) -> None:
        if not crop_id:
            return
        crop = await Crop.find_one(Crop.crop_id == crop_id)
        if crop is None:
            return
        crop.status = CropStatus(status_value)
        crop.latest_health_score = health_score
        crop.updated_at = utc_now()
        await crop.save()

    def to_read(self, crop: Crop) -> CropRead:
        return CropRead(
            id=crop.crop_id,
            user_id=crop.user_id,
            name=crop.name,
            scientific_name=crop.scientific_name,
            local_name=crop.local_name,
            variety=crop.variety,
            location=crop.location,
            plot_name=crop.plot_name,
            status=crop.status,
            latest_health_score=crop.latest_health_score,
            created_at=crop.created_at,
            updated_at=crop.updated_at,
        )
