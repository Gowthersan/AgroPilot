from contextlib import asynccontextmanager
from typing import Any

from fastapi import Depends, FastAPI

from app.api.routes.internal import InternalChatRequest, require_internal_token
from app.core.config import get_settings
from app.core.exceptions import AppException, add_exception_handlers
from app.core.logging import configure_logging, get_logger
from app.core.observability import RequestLoggingMiddleware
from app.services.llm_advisor_service import LLMAdvisorService
from app.services.rag_repository import RagRepository
from app.services.recommendation_engine import RecommendationEngine

configure_logging()
logger = get_logger(__name__)
settings = get_settings()
repository = RagRepository(settings.rag_database_url)
advisor = LLMAdvisorService(settings, RecommendationEngine())
auth = [Depends(require_internal_token)]


@asynccontextmanager
async def lifespan(app):
    await advisor.load()
    yield


app = FastAPI(title="AgroPilot RAG", lifespan=lifespan)
app.add_middleware(RequestLoggingMiddleware)
add_exception_handlers(app)


@app.get("/health")
async def health():
    try:
        await repository.search("AgroPilot")
    except Exception as exc:
        logger.warning("RAG database unavailable", extra={"event": "rag.health.failed", "error_type": type(exc).__name__})
        raise AppException("RAG database unavailable", 503) from exc
    return {"status": "ok", "retrieval_configured": bool(settings.rag_database_url), "llm_configured": advisor.loaded}


async def references(query):
    try:
        return await repository.search(query)
    except Exception as exc:
        logger.warning("RAG retrieval unavailable", extra={"event": "rag.search.failed", "error_type": type(exc).__name__})
        return []


@app.post("/chat", dependencies=auth)
async def chat(request: InternalChatRequest):
    question = next((item.content for item in reversed(request.payload.messages) if item.role == "user"), "")
    return await advisor.chat(user=request.user, payload=request.payload, references=await references(question))


@app.post("/advice", dependencies=auth)
async def advice(context: dict[str, Any]):
    context.pop("image_path", None)
    query = " ".join(str(context.get(field) or "") for field in ("crop", "display_name_fr"))
    context["references_documentaires"] = await references(query) if context.get("is_reliable") else []
    return await advisor.generate_advice(context)
