from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_model_router
from app.core.database import ping_mongo
from app.core.observability import BACKEND_INSTANCE_ID
from app.services.model_router import ModelRouter

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
async def health(model_router: ModelRouter = Depends(get_model_router)) -> dict:
    mongo_ok = await ping_mongo()
    return {
        "status": "ok" if mongo_ok else "degraded",
        "instance_id": BACKEND_INSTANCE_ID,
        "mongodb": mongo_ok,
        "models": model_router.status(),
    }
