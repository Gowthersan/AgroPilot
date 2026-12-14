from __future__ import annotations

from contextlib import asynccontextmanager
import inspect
from fastapi import Depends, FastAPI

from app.api.routes.internal import require_internal_token, router
from app.core.config import get_settings
from app.core.exceptions import add_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.core.observability import RequestLoggingMiddleware
from app.services.crop_signal_catalog import CropSignalCatalog
from app.services.diagnosis_service import DiagnosisService
from app.services.llm_advisor_service import LLMAdvisorService
from app.services.internal_clients import AdvisorClient, InferenceClient
from app.services.recommendation_engine import RecommendationEngine
from app.services.storage_service import StorageService

configure_logging()
settings = get_settings()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = RecommendationEngine()
    advisor = LLMAdvisorService(settings, engine)
    if settings.inference_service_url:
        models = InferenceClient(settings.inference_service_url, settings.ml_internal_token)
    else:
        from app.services.model_router import ModelRouter
        models = ModelRouter(settings)
        await models.load_models()
    if settings.rag_service_url:
        advisor = AdvisorClient(settings.rag_service_url, settings.ml_internal_token, advisor)
    else:
        await advisor.load()
    app.state.model_router = models
    app.state.llm_advisor_service = advisor
    app.state.diagnosis_service = DiagnosisService(
        crop_service=CropSignalCatalog(), storage_service=StorageService(settings),
        model_router=models, recommendation_engine=engine, llm_advisor=advisor,
    )
    logger.info("ML service started")
    yield


app = FastAPI(title="AgroPilot ML", version="0.2.0", lifespan=lifespan)
app.add_middleware(RequestLoggingMiddleware)
add_exception_handlers(app)
app.include_router(router)


@app.get("/health")
async def health() -> dict:
    status = app.state.model_router.status()
    return {"status": "ok", "service": "ml", "models": await status if inspect.isawaitable(status) else status}


@app.get("/health/live")
async def live() -> dict:
    return {"status": "ok"}


@app.get("/health/ready")
async def ready() -> dict:
    await app.state.model_router.check_readiness()
    return {"status": "ready"}


@app.get("/models", dependencies=[Depends(require_internal_token)])
async def models() -> dict:
    versions = app.state.model_router.model_versions()
    return {"models": await versions if inspect.isawaitable(versions) else versions}
