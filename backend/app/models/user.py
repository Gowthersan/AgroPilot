from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from beanie import Document
from pydantic import EmailStr, Field
from pymongo import ASCENDING, IndexModel

from app.models.base import utc_now
from app.utils.id_generator import new_id


class UserRole(StrEnum):
    farmer = "farmer"
    technician = "technician"
    admin = "admin"


class User(Document):
    user_id: str = Field(default_factory=lambda: new_id("usr"))
    full_name: str
    email: EmailStr
    phone: str | None = None
    password_hash: str
    role: UserRole = UserRole.farmer
    location: str | None = None
    preferred_language: str = "fr"
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    class Settings:
        name = "users"
        indexes = [
            IndexModel([("user_id", ASCENDING)], unique=True),
            IndexModel([("email", ASCENDING)], unique=True),
        ]
