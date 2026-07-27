from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field, model_validator

from app.models.crop import CropStatus


class CropCreate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    model_signal: str | None = Field(default=None, min_length=2, max_length=100)
    scientific_name: str | None = Field(default=None, max_length=160)
    local_name: str | None = Field(default=None, max_length=100)
    variety: str | None = Field(default=None, max_length=100)
    location: str | None = Field(default=None, max_length=160)
    plot_name: str | None = Field(default=None, max_length=100)

    @model_validator(mode="after")
    def require_crop_identity(self) -> CropCreate:
        if not self.name and not self.model_signal:
            raise ValueError("name or model_signal is required")
        return self


class CropUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    model_signal: str | None = Field(default=None, min_length=2, max_length=100)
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
    model_signal: str | None = None
    scientific_name: str | None = None
    local_name: str | None = None
    variety: str | None = None
    location: str | None = None
    plot_name: str | None = None
    status: CropStatus
    latest_health_score: int | None = None
    created_at: datetime
    updated_at: datetime


class CropSignalRead(BaseModel):
    model_signal: str
    display_name: str
    aliases: list[str]
    primary_model: str
    supported_models: list[str]
    diagnosis_form_value: str
