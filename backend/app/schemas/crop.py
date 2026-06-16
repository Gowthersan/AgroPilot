from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.crop import CropStatus


class CropCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    scientific_name: str | None = Field(default=None, max_length=160)
    local_name: str | None = Field(default=None, max_length=100)
    variety: str | None = Field(default=None, max_length=100)
    location: str | None = Field(default=None, max_length=160)
    plot_name: str | None = Field(default=None, max_length=100)


class CropUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    scientific_name: str | None = Field(default=None, max_length=160)
    local_name: str | None = Field(default=None, max_length=100)
    variety: str | None = Field(default=None, max_length=100)
    location: str | None = Field(default=None, max_length=160)
    plot_name: str | None = Field(default=None, max_length=100)
    status: CropStatus | None = None
    latest_health_score: int | None = Field(default=None, ge=0, le=100)


class CropRead(BaseModel):
    id: str
    user_id: str
    name: str
    scientific_name: str | None = None
    local_name: str | None = None
    variety: str | None = None
    location: str | None = None
    plot_name: str | None = None
    status: CropStatus
    latest_health_score: int | None = None
    created_at: datetime
    updated_at: datetime
