from __future__ import annotations

from datetime import datetime
from typing import Any

from beanie import PydanticObjectId


def jsonable(value: Any) -> Any:
    if isinstance(value, PydanticObjectId):
        return str(value)
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, list):
        return [jsonable(item) for item in value]
    if isinstance(value, dict):
        return {key: jsonable(item) for key, item in value.items()}
    return value
