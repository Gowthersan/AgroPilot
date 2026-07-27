from __future__ import annotations

import json
import logging
import os
from contextvars import ContextVar, Token
from datetime import datetime, timezone
from logging.config import dictConfig
from typing import Any

request_id_context: ContextVar[str] = ContextVar("request_id", default="-")
user_id_context: ContextVar[str] = ContextVar("user_id", default="-")

LOG_RECORD_FIELDS = (
    "event",
    "method",
    "path",
    "route",
    "status_code",
    "duration_ms",
    "client_ip",
    "service",
    "operation",
    "model",
    "model_type",
    "crop",
    "confidence",
    "reason",
    "error_type",
    "instance_id",
    "advisor_source",
    "predictions",
    "model_output",
    "diagnosis_id",
    "advisor",
    "prediction",
    "analysis",
    "decisions",
    "warnings",
    "message_count",
)


class RequestContextFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        if not hasattr(record, "request_id"):
            record.request_id = request_id_context.get()
        if not hasattr(record, "user_id"):
            record.user_id = user_id_context.get()
        return True


class JsonLogFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created, timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": getattr(record, "request_id", "-"),
            "user_id": getattr(record, "user_id", "-"),
        }
        for field in LOG_RECORD_FIELDS:
            value = getattr(record, field, None)
            if value is not None:
                payload[field] = value
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False, default=str)


def configure_logging() -> None:
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    log_json = os.getenv("LOG_JSON", "true").lower() in {"1", "true", "yes", "on"}
    formatter = {"()": JsonLogFormatter} if log_json else {
        "format": (
            "%(asctime)s %(levelname)s [%(name)s] "
            "[request_id=%(request_id)s user_id=%(user_id)s] %(message)s"
        )
    }
    dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "filters": {"request_context": {"()": RequestContextFilter}},
            "formatters": {"default": formatter},
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "default",
                    "filters": ["request_context"],
                }
            },
            "root": {"handlers": ["console"], "level": log_level},
            "loggers": {
                "uvicorn.error": {"level": log_level},
                "uvicorn.access": {"handlers": [], "propagate": False},
                "app": {
                    "level": log_level,
                    "propagate": False,
                    "handlers": ["console"],
                },
            },
        }
    )


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)


def bind_request_context(request_id: str) -> tuple[Token[str], Token[str]]:
    return request_id_context.set(request_id), user_id_context.set("-")


def reset_request_context(tokens: tuple[Token[str], Token[str]]) -> None:
    request_id_context.reset(tokens[0])
    user_id_context.reset(tokens[1])


def set_user_context(user_id: str) -> None:
    user_id_context.set(user_id)
