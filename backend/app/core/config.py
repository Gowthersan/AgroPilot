from __future__ import annotations

import json
import os
from functools import lru_cache
from typing import Any, Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "AgroPilot Backend"
    app_env: str = "development"
    api_prefix: str = "/api/v1"
    backend_cors_origins: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:8081",
            "http://localhost:19006",
            "http://localhost:3000",
        ]
    )

    model_router_mode: str = "hybrid"
    enable_real_models: bool = True
    enable_llm_advisor: bool = True
    enable_mock_fallback: bool = False
    enable_model_download: bool = False
    model_load_mode: str = "local"
    enable_mobilenet_candidate: bool = False
    mobilenet_candidate_runtime: Literal["onnx", "pytorch"] | None = None
    mobilenet_candidate_path: str | None = None

    model_base_dir: str = "app/models/models-ml"
    cassava_model_path: str | None = None
    general_resnet_model_path: str | None = None
    vit_model_path: str | None = None
    hf_hub_offline: bool = True
    transformers_offline: bool = True
    model_device: str = "cpu"

    gemini_api_key: str | None = None
    gemini_model: str = "gemini-3.1-flash-lite"
    gemini_timeout_seconds: float = Field(default=20, gt=0, le=60)

    model_cache_dir: str = "model_cache"

    upload_dir: str = "uploads"
    max_upload_size_mb: int = 10

    ml_internal_token: str | None = None
    inference_service_url: str | None = None
    rag_service_url: str | None = None
    rag_database_url: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @field_validator("backend_cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: Any) -> list[str]:
        if isinstance(value, list):
            return value
        if isinstance(value, str):
            text = value.strip()
            if not text:
                return []
            if text.startswith("["):
                try:
                    parsed = json.loads(text)
                    if isinstance(parsed, list):
                        return [str(item).strip() for item in parsed if str(item).strip()]
                except json.JSONDecodeError:
                    text = text.strip("[]")
            return [item.strip().strip('"').strip("'") for item in text.split(",") if item.strip()]
        return []

    @property
    def allow_mock_inference(self) -> bool:
        return self.app_env.strip().lower() == "test" and self.enable_mock_fallback

    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    os.environ["USE_TF"] = "0"
    if settings.hf_hub_offline:
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
    if settings.transformers_offline:
        os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    return settings
