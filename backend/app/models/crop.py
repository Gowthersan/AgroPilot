from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from beanie import Document
from pydantic import Field
from pymongo import ASCENDING, IndexModel

from app.models.base import utc_now
from app.utils.id_generator import new_id


class CropStatus(StrEnum):
    healthy = "healthy"
    warning = "warning"
    sick = "sick"
    unknown = "unknown"


class Crop(Document):
    crop_id: str = Field(default_factory=lambda: new_id("crp"))
    user_id: str
    name: str
    model_signal: str | None = None
    scientific_name: str | None = None
    local_name: str | None = None
    variety: str | None = None
    location: str | None = None
    plot_name: str | None = None
    status: CropStatus = CropStatus.unknown
    latest_health_score: int | None = None
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    class Settings:
        name = "crops"
        indexes = [
            IndexModel([("crop_id", ASCENDING)], unique=True),
            IndexModel([("user_id", ASCENDING)]),
            IndexModel([("user_id", ASCENDING), ("model_signal", ASCENDING)]),
        ]
