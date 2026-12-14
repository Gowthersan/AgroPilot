from __future__ import annotations

import asyncio
import json
import logging
import unittest

from starlette.requests import Request
from starlette.responses import JSONResponse

from app.core.logging import JsonLogFormatter
from app.core.observability import RequestLoggingMiddleware, instrument_service


@instrument_service
class ExampleService:
    async def succeed(self) -> str:
        return "ok"

    def fail(self) -> None:
        raise ValueError("expected failure")


class ObservabilityTests(unittest.TestCase):
    def test_request_middleware_returns_request_id_and_logs_success(self) -> None:
        middleware = RequestLoggingMiddleware(self._unused_asgi_app)
        request = Request(
            {
                "type": "http",
                "method": "GET",
                "path": "/ok",
                "raw_path": b"/ok",
                "query_string": b"",
                "headers": [],
                "client": ("127.0.0.1", 1234),
                "server": ("testserver", 80),
                "scheme": "http",
            }
        )

        async def call_next(_: Request) -> JSONResponse:
            return JSONResponse({"status": "ok"})

        with self.assertLogs("app.core.observability", level="INFO") as logs:
            response = asyncio.run(middleware.dispatch(request, call_next))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.headers["X-Request-ID"])
        self.assertTrue(any("API request completed" in line for line in logs.output))

    def test_service_decorator_logs_async_success(self) -> None:
        service = ExampleService()

        with self.assertLogs(__name__, level="INFO") as logs:
            result = asyncio.run(service.succeed())

        self.assertEqual(result, "ok")
        self.assertTrue(
            any("Service operation completed" in line for line in logs.output)
        )

    def test_service_decorator_logs_failure(self) -> None:
        service = ExampleService()

        with self.assertLogs(__name__, level="ERROR") as logs:
            with self.assertRaises(ValueError):
                service.fail()

        self.assertTrue(any("Service operation failed" in line for line in logs.output))

    def test_json_formatter_preserves_complete_diagnosis_response(self) -> None:
        record = logging.LogRecord(
            name="app.services.diagnosis_service",
            level=logging.INFO,
            pathname=__file__,
            lineno=1,
            msg="Diagnosis response generated",
            args=(),
            exc_info=None,
        )
        record.event = "diagnosis.response"
        record.diagnosis_id = "dgn_test"
        record.crop = {"input": "mais", "normalized": "mais", "confidence": 0.92}
        record.model = {
            "selected_model": "hf_resnet_plant_disease",
            "predictions": [{"raw_label": "Corn___Healthy", "confidence": 0.8}],
            "raw_output": {"crop_probability_mass": 0.95},
        }
        record.advisor = {"source": "gemini"}
        record.prediction = {"status": "healthy", "confidence": 0.8}
        record.analysis = {"brief_diagnosis": "Test"}
        record.decisions = [{"priority": "low", "action": "Observer"}]
        record.warnings = []

        payload = json.loads(JsonLogFormatter().format(record))

        self.assertEqual(payload["event"], "diagnosis.response")
        self.assertEqual(payload["diagnosis_id"], "dgn_test")
        self.assertEqual(
            payload["model"]["raw_output"]["crop_probability_mass"],
            0.95,
        )
        self.assertEqual(payload["advisor"]["source"], "gemini")

    async def _unused_asgi_app(self, scope, receive, send) -> None:
        raise AssertionError("The wrapped ASGI app should not be called directly")


if __name__ == "__main__":
    unittest.main()
