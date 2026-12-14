from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class AssistantMessageInput(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class AssistantDiagnosisContext(BaseModel):
    crop: str | None = None
    label: str | None = None
    confidence: float | None = Field(default=None, ge=0, le=1)
    status: str | None = None
    summary: str | None = Field(default=None, max_length=2000)


class AssistantContext(BaseModel):
    crop_names: list[str] = Field(default_factory=list, max_length=20)
    latest_diagnosis: AssistantDiagnosisContext | None = None


class AssistantChatRequest(BaseModel):
    messages: list[AssistantMessageInput] = Field(min_length=1, max_length=12)
    context: AssistantContext = Field(default_factory=AssistantContext)


class AssistantMessageResult(BaseModel):
    id: str
    role: Literal["assistant"] = "assistant"
    content: str


class AssistantAdvisorResult(BaseModel):
    source: Literal["gemini"]
    model: str


class AssistantChatResponse(BaseModel):
    status: str = "success"
    message: AssistantMessageResult
    advisor: AssistantAdvisorResult
