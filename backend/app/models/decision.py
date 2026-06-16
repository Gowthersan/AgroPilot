from __future__ import annotations

from datetime import datetime

from beanie import Document
from pydantic import Field
from pymongo import ASCENDING, IndexModel

from app.models.base import utc_now
from app.utils.id_generator import new_id


class Decision(Document):
    decision_id: str = Field(default_factory=lambda: new_id("dec"))
    diagnosis_id: str
    user_id: str
    priority: str
    action: str
    reason: str
    source: str = "agropilot"
    created_at: datetime = Field(default_factory=utc_now)

    class Settings:
        name = "decisions"
        indexes = [
            IndexModel([("decision_id", ASCENDING)], unique=True),
            IndexModel([("diagnosis_id", ASCENDING)]),
            IndexModel([("user_id", ASCENDING)]),
        ]
