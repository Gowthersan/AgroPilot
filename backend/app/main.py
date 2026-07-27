from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes import admin, assistant, auth, crops, diagnosis, feedback, health, users
from app.core.config import get_settings
from app.core.database import close_mongo_connection, connect_to_mongo
from app.core.exceptions import add_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.core.observability import RequestLoggingMiddleware
from app.services.auth_service import AuthService
from app.services.crop_service import CropService
from app.services.diagnosis_service import DiagnosisService
from app.services.feedback_service import FeedbackService
from app.services.llm_advisor_service import LLMAdvisorService
from app.services.model_router import ModelRouter
from app.services.recommendation_engine import RecommendationEngine
from app.services.storage_service import StorageService
from app.services.user_service import UserService

configure_logging()
settings = get_settings()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)

    crop_service = CropService()
    recommendation_engine = RecommendationEngine()
    model_router = ModelRouter(settings)
    storage_service = StorageService(settings)
    llm_advisor = LLMAdvisorService(settings, recommendation_engine)

    app.state.auth_service = AuthService()
    app.state.user_service = UserService()
    app.state.crop_service = crop_service
    app.state.feedback_service = FeedbackService()
    app.state.model_router = model_router
    app.state.llm_advisor_service = llm_advisor
    app.state.diagnosis_service = DiagnosisService(
        crop_service=crop_service,
        storage_service=storage_service,
        model_router=model_router,
        recommendation_engine=recommendation_engine,
        llm_advisor=llm_advisor,
    )

    app.state.mongodb_connected = False
    try:
        await connect_to_mongo(settings)
        app.state.mongodb_connected = True
    except Exception as exc:
        logger.error("MongoDB connection failed: %s", exc)
        if settings.mongodb_required:
            raise
    await model_router.load_models()
    await llm_advisor.load()
    logger.info("%s started in %s mode", settings.app_name, settings.app_env)
    try:
        yield
    finally:
        await close_mongo_connection()


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Backend MVP AgroPilot pour diagnostic agricole, décisions et collecte feedback.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.backend_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID", "X-AgroPilot-Instance"],
)
app.add_middleware(RequestLoggingMiddleware)
add_exception_handlers(app)

app.mount("/uploads", StaticFiles(directory=settings.upload_dir, check_dir=False), name="uploads")

app.include_router(health.router, prefix=settings.api_prefix)
app.include_router(auth.router, prefix=settings.api_prefix)
app.include_router(users.router, prefix=settings.api_prefix)
app.include_router(crops.router, prefix=settings.api_prefix)
app.include_router(assistant.router, prefix=settings.api_prefix)
app.include_router(diagnosis.router, prefix=settings.api_prefix)
app.include_router(feedback.router, prefix=settings.api_prefix)
app.include_router(admin.router, prefix=settings.api_prefix)


@app.get("/")
async def root() -> dict[str, str]:
    return {"status": "success", "message": "AgroPilot Backend is running"}
