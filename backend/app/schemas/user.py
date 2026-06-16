from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.models.user import UserRole


class UserRead(BaseModel):
    id: str
    full_name: str
    email: EmailStr
    phone: str | None = None
    role: UserRole
    location: str | None = None
    preferred_language: str
    created_at: datetime


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    phone: str | None = Field(default=None, max_length=40)
    location: str | None = Field(default=None, max_length=160)
    preferred_language: str | None = Field(default=None, min_length=2, max_length=8)


class UserStats(BaseModel):
    total_diagnoses: int
    confirmed_diagnoses: int
    sick_count: int
    warning_count: int
    healthy_count: int
    latest_diagnoses: list[dict]
    top_crops: list[dict]
    average_health_score: float
