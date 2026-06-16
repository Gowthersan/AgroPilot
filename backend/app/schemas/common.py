from __future__ import annotations

from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class MessageResponse(BaseModel):
    status: str = "success"
    message: str


class ListResponse(BaseModel, Generic[T]):
    status: str = "success"
    items: list[T]
    total: int


class TimestampedSchema(BaseModel):
    created_at: datetime
    updated_at: datetime | None = None
