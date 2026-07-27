from __future__ import annotations

import inspect
import logging
import os
from functools import wraps
from time import perf_counter
from typing import Any, TypeVar
from uuid import uuid4

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response

from app.core.logging import (
    bind_request_context,
    get_logger,
    reset_request_context,
)

logger = get_logger(__name__)
ServiceClass = TypeVar("ServiceClass", bound=type)
BACKEND_INSTANCE_ID = os.getenv("BACKEND_INSTANCE_ID") or uuid4().hex[:12]


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        request_id = request.headers.get("X-Request-ID") or uuid4().hex
        request.state.request_id = request_id
        request.state.user_id = "-"
        context_tokens = bind_request_context(request_id)
        started_at = perf_counter()
        request_fields = self._request_fields(request)
        logger.info(
            "API request started",
            extra={"event": "api.request.started", **request_fields},
        )
        try:
            response = await call_next(request)
        except Exception as exc:
            logger.exception(
                "API request failed with an unhandled exception",
                extra={
                    "event": "api.request.failed",
                    "duration_ms": self._duration_ms(started_at),
                    "error_type": type(exc).__name__,
                    **request_fields,
                },
            )
            raise
        else:
            response.headers["X-Request-ID"] = request_id
            response.headers["X-AgroPilot-Instance"] = BACKEND_INSTANCE_ID
            status_code = response.status_code
            log_level = logging.WARNING if status_code >= 400 else logging.INFO
            logger.log(
                log_level,
                "API request completed",
                extra={
                    "event": "api.request.completed",
                    "user_id": getattr(request.state, "user_id", "-"),
                    "status_code": status_code,
                    "duration_ms": self._duration_ms(started_at),
                    "route": self._route_name(request),
                    **request_fields,
                },
            )
            return response
        finally:
            reset_request_context(context_tokens)

    def _request_fields(self, request: Request) -> dict[str, Any]:
        client_ip = request.client.host if request.client else None
        return {
            "method": request.method,
            "path": request.url.path,
            "client_ip": client_ip,
            "instance_id": BACKEND_INSTANCE_ID,
        }

    def _route_name(self, request: Request) -> str | None:
        route = request.scope.get("route")
        return getattr(route, "name", None)

    def _duration_ms(self, started_at: float) -> float:
        return round((perf_counter() - started_at) * 1000, 2)


def instrument_service(cls: ServiceClass) -> ServiceClass:
    service_logger = get_logger(cls.__module__)
    for method_name, method in vars(cls).items():
        if method_name.startswith("_") or not callable(method):
            continue
        if getattr(method, "__observability_wrapped__", False):
            continue
        wrapped = (
            _wrap_async_method(service_logger, cls.__name__, method_name, method)
            if inspect.iscoroutinefunction(method)
            else _wrap_sync_method(service_logger, cls.__name__, method_name, method)
        )
        setattr(cls, method_name, wrapped)
    return cls


def _wrap_async_method(
    service_logger: logging.Logger,
    service_name: str,
    operation_name: str,
    method: Any,
) -> Any:
    @wraps(method)
    async def wrapped(*args: Any, **kwargs: Any) -> Any:
        started_at = perf_counter()
        _log_service_started(service_logger, service_name, operation_name)
        try:
            result = await method(*args, **kwargs)
        except Exception as exc:
            _log_service_failed(
                service_logger,
                service_name,
                operation_name,
                started_at,
                exc,
            )
            raise
        _log_service_completed(service_logger, service_name, operation_name, started_at)
        return result

    wrapped.__observability_wrapped__ = True
    return wrapped


def _wrap_sync_method(
    service_logger: logging.Logger,
    service_name: str,
    operation_name: str,
    method: Any,
) -> Any:
    @wraps(method)
    def wrapped(*args: Any, **kwargs: Any) -> Any:
        started_at = perf_counter()
        _log_service_started(service_logger, service_name, operation_name)
        try:
            result = method(*args, **kwargs)
        except Exception as exc:
            _log_service_failed(
                service_logger,
                service_name,
                operation_name,
                started_at,
                exc,
            )
            raise
        _log_service_completed(service_logger, service_name, operation_name, started_at)
        return result

    wrapped.__observability_wrapped__ = True
    return wrapped


def _log_service_started(
    service_logger: logging.Logger,
    service_name: str,
    operation_name: str,
) -> None:
    service_logger.info(
        "Service operation started",
        extra={
            "event": "service.operation.started",
            "service": service_name,
            "operation": operation_name,
        },
    )


def _log_service_completed(
    service_logger: logging.Logger,
    service_name: str,
    operation_name: str,
    started_at: float,
) -> None:
    service_logger.info(
        "Service operation completed",
        extra={
            "event": "service.operation.completed",
            "service": service_name,
            "operation": operation_name,
            "duration_ms": round((perf_counter() - started_at) * 1000, 2),
        },
    )


def _log_service_failed(
    service_logger: logging.Logger,
    service_name: str,
    operation_name: str,
    started_at: float,
    exc: Exception,
) -> None:
    service_logger.exception(
        "Service operation failed",
        extra={
            "event": "service.operation.failed",
            "service": service_name,
            "operation": operation_name,
            "duration_ms": round((perf_counter() - started_at) * 1000, 2),
            "error_type": type(exc).__name__,
        },
    )
