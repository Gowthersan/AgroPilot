from __future__ import annotations

import asyncio
import base64
import json
import time
from pathlib import Path
from typing import Any

import requests
from fastapi import status

from app.core.config import Settings
from app.core.exceptions import AppException
from app.core.logging import get_logger
from app.core.observability import instrument_service
from app.models.user import User
from app.schemas.assistant import (
    AssistantAdvisorResult,
    AssistantChatRequest,
    AssistantChatResponse,
    AssistantMessageResult,
)
from app.services.recommendation_engine import RecommendationEngine
from app.utils.id_generator import new_id

logger = get_logger(__name__)

SYSTEM_PROMPT = (
    "Tu es AgroPilot, un assistant agricole francophone spécialisé dans l'aide à la "
    "décision pour producteurs africains. Tu reçois une prédiction issue d'un modèle "
    "de vision. Tu ne dois jamais prétendre être certain ni remplacer un technicien. "
    "Tes conseils doivent rester cohérents avec la prédiction et son niveau de confiance."
)

ASSISTANT_SYSTEM_PROMPT = (
    "Tu es l'assistant agricole AgroPilot pour des producteurs africains francophones. "
    "Réponds en français clair, avec des conseils pratiques, courts et adaptés au terrain. "
    "Utilise l'historique et le contexte fournis sans inventer d'observations. "
    "Si les informations sont insuffisantes, pose une question précise. "
    "Ne présente jamais une maladie comme certaine sans diagnostic fiable. "
    "Ne prescris pas de dosage phytosanitaire et recommande un technicien local avant "
    "tout traitement chimique. Réponds en texte brut sans Markdown. Structure les réponses "
    "longues avec de courts paragraphes ou des étapes numérotées."
)

IMAGE_MIME_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}


@instrument_service
class LLMAdvisorService:
    def __init__(
        self,
        settings: Settings,
        recommendation_engine: RecommendationEngine,
    ) -> None:
        self.settings = settings
        self.recommendation_engine = recommendation_engine
        self.loaded = False

    async def load(self) -> None:
        if not self.settings.enable_llm_advisor or self.loaded:
            return
        if not self.settings.nvidia_api_key:
            logger.warning("NVIDIA_API_KEY missing, local recommendations enabled.")
            return
        self.loaded = True
        logger.info(
            "NVIDIA LLM advisor configured",
            extra={
                "event": "llm.load.completed",
                "advisor_source": "nvidia",
                "model": self.settings.nvidia_chat_model,
            },
        )

    async def generate_advice(self, context: dict[str, Any]) -> dict[str, Any]:
        if context.get("is_fallback", False):
            logger.warning(
                "LLM advice skipped because inference used the mock fallback",
                extra={
                    "event": "llm.advice.skipped",
                    "reason": "mock_model_result",
                    "confidence": context.get("confidence"),
                },
            )
            return self._local_advice(context, fallback_reason="mock_model_result")

        if not self.loaded:
            return self._local_advice(
                context,
                fallback_reason="nvidia_not_configured",
            )

        logger.info(
            "NVIDIA LLM advice started",
            extra={
                "event": "llm.advice.started",
                "advisor_source": "nvidia",
                "model": self.settings.nvidia_chat_model,
                "confidence": context.get("confidence"),
            },
        )
        try:
            advice = await asyncio.to_thread(self._generate_sync, context)
        except Exception as exc:
            logger.exception(
                "NVIDIA LLM advice failed, using local engine",
                extra={
                    "event": "llm.advice.failed",
                    "advisor_source": "nvidia",
                    "model": self.settings.nvidia_chat_model,
                    "error_type": type(exc).__name__,
                },
            )
            return self._local_advice(
                context,
                fallback_reason=f"nvidia_error:{type(exc).__name__}",
            )

        logger.info(
            "NVIDIA LLM advice completed",
            extra={
                "event": "llm.advice.completed",
                "advisor_source": "nvidia",
                "model": self.settings.nvidia_chat_model,
            },
        )
        return self._with_advisor_metadata(
            advice,
            source="nvidia",
            model=self.settings.nvidia_chat_model,
        )

    async def chat(
        self,
        *,
        user: User,
        payload: AssistantChatRequest,
    ) -> AssistantChatResponse:
        if not self.loaded:
            raise AppException(
                "L'assistant IA est temporairement indisponible.",
                status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        logger.info(
            "NVIDIA assistant chat started",
            extra={
                "event": "llm.chat.started",
                "advisor_source": "nvidia",
                "model": self.settings.nvidia_chat_model,
                "message_count": len(payload.messages),
            },
        )
        try:
            content = await asyncio.to_thread(
                self._generate_chat_sync,
                user,
                payload,
            )
        except Exception as exc:
            logger.exception(
                "NVIDIA assistant chat failed",
                extra={
                    "event": "llm.chat.failed",
                    "advisor_source": "nvidia",
                    "model": self.settings.nvidia_chat_model,
                    "message_count": len(payload.messages),
                    "error_type": type(exc).__name__,
                },
            )
            raise AppException(
                "L'assistant IA n'a pas pu répondre. Réessayez dans un instant.",
                status.HTTP_502_BAD_GATEWAY,
            ) from exc

        logger.info(
            "NVIDIA assistant chat completed",
            extra={
                "event": "llm.chat.completed",
                "advisor_source": "nvidia",
                "model": self.settings.nvidia_chat_model,
                "message_count": len(payload.messages),
            },
        )
        return AssistantChatResponse(
            message=AssistantMessageResult(
                id=new_id("msg"),
                content=content,
            ),
            advisor=AssistantAdvisorResult(
                source="nvidia",
                model=self.settings.nvidia_chat_model,
            ),
        )

    def _generate_sync(self, context: dict[str, Any]) -> dict[str, Any]:
        response = requests.post(
            self.settings.nvidia_chat_invoke_url,
            headers=self._headers(),
            json=self._payload(context),
            stream=self.settings.nvidia_chat_stream,
            timeout=self.settings.nvidia_chat_timeout_seconds,
        )
        response.raise_for_status()
        decoded = (
            self._read_stream(response)
            if self.settings.nvidia_chat_stream
            else self._read_json(response)
        )
        return self._validate_payload(self._extract_json(decoded))

    def _generate_chat_sync(
        self,
        user: User,
        payload: AssistantChatRequest,
    ) -> str:
        chat_stream = False
        response = self._post_chat_with_retry(
            self._chat_payload(user, payload),
            stream=chat_stream,
        )
        response.raise_for_status()
        content = (
            self._read_stream(response)
            if chat_stream
            else self._read_json(response)
        ).strip()
        if not content:
            raise ValueError("NVIDIA assistant response was empty")
        return content

    def _post_chat_with_retry(
        self,
        payload: dict[str, Any],
        *,
        stream: bool | None = None,
    ) -> requests.Response:
        retryable_statuses = {429, 500, 502, 503, 504}
        request_stream = self.settings.nvidia_chat_stream if stream is None else stream
        response: requests.Response | None = None
        for attempt in range(1, 4):
            response = requests.post(
                self.settings.nvidia_chat_invoke_url,
                headers=self._headers(stream=request_stream),
                json=payload,
                stream=request_stream,
                timeout=self.settings.nvidia_chat_timeout_seconds,
            )
            if response.status_code not in retryable_statuses or attempt == 3:
                return response
            logger.warning(
                "NVIDIA assistant chat transient failure, retrying",
                extra={
                    "event": "llm.chat.retrying",
                    "advisor_source": "nvidia",
                    "model": self.settings.nvidia_chat_model,
                    "status_code": response.status_code,
                    "reason": f"attempt_{attempt}",
                },
            )
            time.sleep(0.8 * attempt)
        if response is None:
            raise RuntimeError("NVIDIA assistant request was not executed")
        return response

    def _headers(self, *, stream: bool | None = None) -> dict[str, str]:
        response_stream = self.settings.nvidia_chat_stream if stream is None else stream
        return {
            "Authorization": f"Bearer {self.settings.nvidia_api_key}",
            "Accept": (
                "text/event-stream"
                if response_stream
                else "application/json"
            ),
            "Content-Type": "application/json",
        }

    def _payload(self, context: dict[str, Any]) -> dict[str, Any]:
        return {
            "model": self.settings.nvidia_chat_model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": self._message_content(context)},
            ],
            "max_tokens": self.settings.nvidia_chat_max_tokens,
            "temperature": self.settings.nvidia_chat_temperature,
            "top_p": self.settings.nvidia_chat_top_p,
            "stream": self.settings.nvidia_chat_stream,
        }

    def _chat_payload(
        self,
        user: User,
        payload: AssistantChatRequest,
    ) -> dict[str, Any]:
        context = payload.context.model_dump(mode="json", exclude_none=True)
        system_content = (
            f"{ASSISTANT_SYSTEM_PROMPT}\n"
            f"Utilisateur: {user.full_name}. Localisation: {user.location or 'non renseignée'}. "
            f"Contexte AgroPilot: {json.dumps(context, ensure_ascii=False)}"
        )
        return {
            "model": self.settings.nvidia_chat_model,
            "messages": [
                {"role": "system", "content": system_content},
                *[message.model_dump() for message in payload.messages],
            ],
            "max_tokens": min(self.settings.nvidia_chat_max_tokens, 4096),
            "temperature": min(self.settings.nvidia_chat_temperature, 0.4),
            "top_p": self.settings.nvidia_chat_top_p,
            "chat_template_kwargs": {"thinking": False},
            "include_reasoning": False,
            "stream": False,
        }

    def _message_content(self, context: dict[str, Any]) -> str | list[dict[str, Any]]:
        prompt = self._prompt(context)
        image_path = context.get("image_path")
        if not self.settings.nvidia_llm_include_image or not image_path:
            return prompt

        path = Path(image_path)
        if not path.exists() or path.suffix.lower() not in IMAGE_MIME_TYPES:
            return prompt
        return [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": self._image_data_url(path)}},
        ]

    def _prompt(self, context: dict[str, Any]) -> str:
        payload = {
            "crop": context.get("crop"),
            "vision_model": context.get("selected_model"),
            "predicted_label": context.get("raw_label"),
            "display_name_fr": context.get("display_name_fr"),
            "confidence": context.get("confidence"),
            "severity": context.get("severity"),
            "prediction_status": context.get("status"),
            "prediction_is_reliable": context.get("is_reliable"),
            "model_diagnostics": context.get("model_diagnostics"),
            "location": context.get("location"),
            "symptomes_declares": context.get("symptoms"),
            "notes_utilisateur": context.get("notes"),
        }
        return (
            "Transforme les données en JSON strict sans markdown. Ne change pas la "
            "prédiction et n'invente aucune certitude. Si prediction_is_reliable vaut "
            "false, indique qu'aucun diagnostic fiable ne peut être établi, n'affirme "
            "aucune maladie et demande une nouvelle photo de feuille. Format attendu: "
            '{"brief_diagnosis":"...","observed_symptoms":[],"possible_causes":[],'
            '"decisions":[{"priority":"high","action":"...","reason":"..."}],'
            '"farmer_message":"...","warnings":[]}. '
            f"Données: {json.dumps(payload, ensure_ascii=False)}"
        )

    def _image_data_url(self, path: Path) -> str:
        encoded = base64.b64encode(path.read_bytes()).decode()
        return f"data:{IMAGE_MIME_TYPES[path.suffix.lower()]};base64,{encoded}"

    def _read_stream(self, response: requests.Response) -> str:
        chunks: list[str] = []
        for raw_line in response.iter_lines():
            if not raw_line:
                continue
            line = raw_line.decode("utf-8").strip()
            if not line.startswith("data:"):
                continue
            data = line.removeprefix("data:").strip()
            if data == "[DONE]":
                break
            chunks.append(self._content_from_chunk(json.loads(data)))
        return "".join(chunks)

    def _read_json(self, response: requests.Response) -> str:
        choices = response.json().get("choices", [])
        if not choices:
            raise ValueError("NVIDIA response did not contain choices")
        content = choices[0].get("message", {}).get("content")
        return "" if content is None else str(content)

    def _content_from_chunk(self, chunk: dict[str, Any]) -> str:
        choices = chunk.get("choices", [])
        if not choices:
            return ""
        delta = choices[0].get("delta", {})
        delta_content = delta.get("content")
        if delta_content is not None:
            return str(delta_content)
        message_content = choices[0].get("message", {}).get("content")
        return "" if message_content is None else str(message_content)

    def _extract_json(self, text: str) -> dict[str, Any]:
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end <= start:
            raise ValueError("LLM response did not contain JSON")
        return json.loads(text[start : end + 1])

    def _validate_payload(self, payload: dict[str, Any]) -> dict[str, Any]:
        required = {
            "brief_diagnosis",
            "observed_symptoms",
            "possible_causes",
            "decisions",
            "farmer_message",
            "warnings",
        }
        if not required.issubset(payload):
            raise ValueError("LLM response missing required keys")
        if not isinstance(payload["decisions"], list):
            raise ValueError("LLM decisions must be a list")
        return payload

    def _local_advice(
        self,
        context: dict[str, Any],
        *,
        fallback_reason: str,
    ) -> dict[str, Any]:
        advice = self.recommendation_engine.build_local_advice(
            crop=context.get("crop"),
            raw_label=context["raw_label"],
            display_name_fr=context["display_name_fr"],
            confidence=context["confidence"],
            severity=context["severity"],
            location=context.get("location"),
            symptoms=context.get("symptoms", []),
            notes=context.get("notes"),
            unreliable=not context.get("is_reliable", True),
        )
        return self._with_advisor_metadata(
            advice,
            source="local",
            used_fallback=True,
            fallback_reason=fallback_reason,
        )

    def _with_advisor_metadata(
        self,
        advice: dict[str, Any],
        *,
        source: str,
        model: str | None = None,
        used_fallback: bool = False,
        fallback_reason: str | None = None,
    ) -> dict[str, Any]:
        return {
            **advice,
            "_advisor": {
                "source": source,
                "model": model,
                "used_fallback": used_fallback,
                "fallback_reason": fallback_reason,
            },
        }
