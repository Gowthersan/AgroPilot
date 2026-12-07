from __future__ import annotations

from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.api.routes.internal import router
from app.core.config import get_settings
from app.core.exceptions import add_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.core.observability import RequestLoggingMiddleware
from app.services.crop_signal_catalog import CropSignalCatalog
from app.services.diagnosis_service import DiagnosisService
from app.services.llm_advisor_service import LLMAdvisorService
from app.services.model_router import ModelRouter
from app.services.recommendation_engine import RecommendationEngine
from app.services.storage_service import StorageService

configure_logging()
settings = get_settings()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = RecommendationEngine()
    models = ModelRouter(settings)
    advisor = LLMAdvisorService(settings, engine)
    app.state.model_router = models
    app.state.llm_advisor_service = advisor
    app.state.diagnosis_service = DiagnosisService(
        crop_service=CropSignalCatalog(), storage_service=StorageService(settings),
        model_router=models, recommendation_engine=engine, llm_advisor=advisor,
    )
    await models.load_models()
    await advisor.load()
    logger.info("ML service started")
    yield


app = FastAPI(title="AgroPilot ML", version="0.2.0", lifespan=lifespan)
app.add_middleware(RequestLoggingMiddleware)
add_exception_handlers(app)
app.include_router(router)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "service": "ml", "models": app.state.model_router.status()}
