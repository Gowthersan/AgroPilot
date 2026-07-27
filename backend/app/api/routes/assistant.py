from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user, get_llm_advisor_service
from app.models.user import User
from app.schemas.assistant import AssistantChatRequest, AssistantChatResponse
from app.services.llm_advisor_service import LLMAdvisorService

router = APIRouter(prefix="/assistant", tags=["assistant"])


@router.post("/chat", response_model=AssistantChatResponse)
async def chat(
    payload: AssistantChatRequest,
    user: User = Depends(get_current_user),
    llm_advisor: LLMAdvisorService = Depends(get_llm_advisor_service),
) -> AssistantChatResponse:
    return await llm_advisor.chat(user=user, payload=payload)
