from __future__ import annotations

import asyncio
from pathlib import Path

import requests

from app.core.exceptions import AppException
from app.core.logging import request_id_context
from app.core.observability import instrument_service
from app.inference.base import ModelPrediction
from app.schemas.assistant import AssistantChatResponse


@instrument_service
class InternalClient:
    def __init__(self, url, token):
        self.url = url.rstrip("/")
        self.token = token

    async def request(self, method, path, *, timeout=(3, 85), **kwargs):
        try:
            response = await asyncio.to_thread(
                requests.request, method, self.url + path,
                headers={"X-Internal-Token": self.token or "", "X-Request-ID": request_id_context.get()},
                timeout=timeout, **kwargs,
            )
            response.raise_for_status()
            return response.json()
        except (requests.RequestException, ValueError) as exc:
            response = exc.response if isinstance(exc, requests.HTTPError) else None
            if response is not None and response.status_code == 422:
                raise AppException("Unsupported inference input", 422, code="unsupported_crop") from exc
            raise AppException("Internal service unavailable", 503, code="model_unavailable") from exc


@instrument_service
class InferenceClient:
    def __init__(self, url, token):
        self.client = InternalClient(url, token)

    async def predict(self, image_path, metadata):
        return await self._predict(image_path, metadata.get("normalized_crop"), "/predict")

    async def predict_candidate(self, image_path, crop):
        return await self._predict(image_path, crop, "/candidate")

    async def _predict(self, image_path, crop, endpoint):
        image = await asyncio.to_thread(Path(image_path).read_bytes)
        result = await self.client.request("POST", endpoint, files={"file": ("image.jpg", image, "image/jpeg")},
                                           data={"crop": crop or ""})
        return ModelPrediction.model_validate(result)

    async def status(self):
        return (await self.client.request("GET", "/health"))["models"]

    async def check_readiness(self) -> None:
        await self.client.request("GET", "/health/ready", timeout=(1, 2))

    async def model_versions(self):
        return (await self.client.request("GET", "/models"))["models"]


@instrument_service
class AdvisorClient:
    def __init__(self, url, token, fallback):
        self.client = InternalClient(url, token)
        self.fallback = fallback

    async def generate_advice(self, context):
        if context.get("is_fallback"):
            return await self.fallback.generate_advice(context)
        try:
            payload = {key: value for key, value in context.items() if key != "image_path"}
            return await self.client.request("POST", "/advice", json=payload)
        except AppException:
            return await self.fallback.generate_advice(context)

    async def chat(self, *, user, payload):
        result = await self.client.request("POST", "/chat", json={
            "user": user.model_dump(mode="json"), "payload": payload.model_dump(mode="json"),
        })
        return AssistantChatResponse.model_validate(result)
