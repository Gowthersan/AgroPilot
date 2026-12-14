from contextlib import asynccontextmanager
from tempfile import TemporaryDirectory
from pathlib import Path

from fastapi import Depends, FastAPI, File, Form, UploadFile
from fastapi.concurrency import run_in_threadpool

from app.api.routes.internal import require_internal_token
from app.core.config import get_settings
from app.core.exceptions import add_exception_handlers
from app.core.logging import configure_logging
from app.core.observability import RequestLoggingMiddleware
from app.services.model_router import ModelRouter
from app.services.storage_service import StorageService

configure_logging()
settings = get_settings()
auth = [Depends(require_internal_token)]


@asynccontextmanager
async def lifespan(app):
    app.state.models = ModelRouter(settings)
    await app.state.models.load_models()
    yield


app = FastAPI(title="AgroPilot Inference", lifespan=lifespan)
app.add_middleware(RequestLoggingMiddleware)
add_exception_handlers(app)


@app.get("/health")
async def health():
    return {"status": "ok", "models": app.state.models.status()}


@app.get("/ready")
@app.get("/health/ready")
async def ready():
    await app.state.models.check_readiness()
    return {"status": "ready"}


@app.get("/health/live")
async def live():
    return {"status": "ok"}


@app.get("/models", dependencies=auth)
async def versions():
    return {"models": app.state.models.model_versions()}


async def run_prediction(file, crop, predict):
    data = await StorageService(settings).read_image_upload(file)
    with TemporaryDirectory() as directory:
        path = Path(directory) / "image.jpg"
        await run_in_threadpool(path.write_bytes, data)
        return await predict(str(path), crop)


@app.post("/predict", dependencies=auth)
async def predict(file: UploadFile = File(...), crop: str = Form(...)):
    async def classify(path, declared_crop):
        signal = app.state.models.signal_catalog.require_supported(declared_crop)
        return await app.state.models.predict(path, {"normalized_crop": signal.model_signal})
    return await run_prediction(file, crop, classify)


@app.post("/candidate", dependencies=auth)
async def candidate(file: UploadFile = File(...), crop: str = Form(...)):
    return await run_prediction(file, crop, app.state.models.predict_candidate)
