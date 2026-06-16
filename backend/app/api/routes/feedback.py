from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user, get_feedback_service
from app.models.user import User
from app.schemas.common import ListResponse
from app.schemas.feedback import FeedbackRead
from app.services.feedback_service import FeedbackService

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.get("", response_model=ListResponse[FeedbackRead])
async def list_feedback(
    user: User = Depends(get_current_user),
    feedback_service: FeedbackService = Depends(get_feedback_service),
) -> ListResponse[FeedbackRead]:
    items = await feedback_service.list_user_feedback(user)
    return ListResponse(items=items, total=len(items))
