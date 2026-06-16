from __future__ import annotations

import json
import os
from functools import lru_cache
from typing import Any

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

    mongodb_uri: str = "mongodb://mongo:27017"
    mongodb_db_name: str = "agropilot_mvp"
    mongodb_tls: bool | None = None
    mongodb_tls_ca_file: str | None = None
    mongodb_tls_disable_ocsp_endpoint_check: bool = False
    mongodb_tls_allow_invalid_certificates: bool = False
    mongodb_server_selection_timeout_ms: int = 10000
    mongodb_connect_timeout_ms: int = 10000
    mongodb_socket_timeout_ms: int = 20000
    mongodb_required: bool = False

    jwt_secret_key: str = "CHANGE_ME_32_CHARACTERS_SECRET"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 1440

    model_router_mode: str = "hybrid"
    enable_real_models: bool = False
    enable_llm_advisor: bool = True
    enable_mock_fallback: bool = True
    enable_model_download: bool = False
    model_load_mode: str = "local"

    model_base_dir: str = "app/models/models-ml"
    cassava_model_path: str = "app/models/models-ml/01-cropnet-cassava"
    general_resnet_model_path: str = "app/models/models-ml/02-agri-plant-disease-resnet50"
    vit_model_path: str = "app/models/models-ml/03-crop-leaf-diseases-vit"
    hf_hub_offline: bool = True
    transformers_offline: bool = True
    model_device: str = "cpu"
    nvidia_api_key: str | None = None
    nvidia_chat_invoke_url: str = "https://integrate.api.nvidia.com/v1/chat/completions"
    nvidia_chat_model: str = "stepfun-ai/step-3.7-flash"
    nvidia_chat_stream: bool = True
    nvidia_chat_max_tokens: int = 16384
    nvidia_chat_temperature: float = 1.0
    nvidia_chat_top_p: float = 0.95
    nvidia_chat_timeout_seconds: int = 90
    nvidia_llm_include_image: bool = False
    model_cache_dir: str = "model_cache"

    upload_dir: str = "uploads"
    max_upload_size_mb: int = 10

    s3_enabled: bool = False
    s3_endpoint: str | None = None
    s3_access_key: str | None = None
    s3_secret_key: str | None = None
    s3_bucket: str = "agropilot-diagnostics"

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
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    if settings.hf_hub_offline:
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
    if settings.transformers_offline:
        os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    return settings
