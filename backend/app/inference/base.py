from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field


class PredictionItem(BaseModel):
    raw_label: str
    display_name_fr: str | None = None
    confidence: float
    rank: int = 1


class ModelPrediction(BaseModel):
    selected_model: str
    model_path: str
    model_type: str
    supported_crop: bool
    is_fallback: bool = False
    predictions: list[PredictionItem]
    confidence: float
    raw_output: dict[str, Any] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
    router_reason: str = ""


class ModelUnavailableError(RuntimeError):
    pass


class BaseInferenceModel(ABC):
    model_key: str
    model_path: str
    model_type: str
    supported_crops: list[str]
    loaded: bool = False
    load_error: str | None = None

    @abstractmethod
    async def load(self) -> None:
        raise NotImplementedError

    @abstractmethod
    async def predict(self, image_path: str, metadata: dict[str, Any]) -> ModelPrediction:
        raise NotImplementedError

    def supports_crop(self, crop: str | None) -> bool:
        if not crop:
            return False
        normalized = crop.lower().strip()
        return normalized in self.supported_crops
