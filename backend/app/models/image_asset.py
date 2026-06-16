from __future__ import annotations

from datetime import datetime
from typing import Any

from beanie import Document
from pydantic import Field
from pymongo import ASCENDING, IndexModel

from app.models.base import utc_now
from app.utils.id_generator import new_id


class ImageAsset(Document):
    asset_id: str = Field(default_factory=lambda: new_id("img"))
    user_id: str
    diagnosis_id: str
    original_filename: str | None = None
    content_type: str | None = None
    storage_backend: str = "local"
    local_path: str
    public_url: str
    size_bytes: int
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=utc_now)

    class Settings:
        name = "image_assets"
        indexes = [
            IndexModel([("asset_id", ASCENDING)], unique=True),
            IndexModel([("diagnosis_id", ASCENDING)]),
            IndexModel([("user_id", ASCENDING)]),
        ]
