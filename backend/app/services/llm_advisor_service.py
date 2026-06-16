from __future__ import annotations

import asyncio
import base64
import json
from pathlib import Path
from typing import Any

import requests

from app.core.config import Settings
from app.core.logging import get_logger
from app.services.recommendation_engine import RecommendationEngine

logger = get_logger(__name__)

SYSTEM_PROMPT = (
    "Tu es AgroPilot, un assistant agricole francophone spécialisé dans l'aide à la décision "
    "pour producteurs africains. Tu reçois une prédiction IA issue d'un modèle de vision. "
    "Tu ne dois jamais prétendre être certain. Tu dois fournir un diagnostic court, prudent, "
    "utile et des actions concrètes. Tu dois rappeler que le diagnostic doit être confirmé "
    "si les symptômes persistent."
)

IMAGE_MIME_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}


class LLMAdvisorService:
    def __init__(self, settings: Settings, recommendation_engine: RecommendationEngine):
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
        logger.info("NVIDIA LLM advisor configured with %s", self.settings.nvidia_chat_model)

    async def generate_advice(self, context: dict[str, Any]) -> dict[str, Any]:
        if self.loaded:
            try:
                return await asyncio.to_thread(self._generate_sync, context)
            except Exception as exc:
                logger.warning("NVIDIA LLM advice failed, using local engine: %s", exc)
        return self._local_advice(context)

    def _generate_sync(self, context: dict[str, Any]) -> dict[str, Any]:
        response = requests.post(
            self.settings.nvidia_chat_invoke_url,
            headers=self._headers(),
            json=self._payload(context),
            stream=self.settings.nvidia_chat_stream,
            timeout=self.settings.nvidia_chat_timeout_seconds,
        )
        response.raise_for_status()
        decoded = self._read_stream(response) if self.settings.nvidia_chat_stream else self._read_json(response)
        parsed = self._extract_json(decoded)
        return self._validate_payload(parsed, context)

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.settings.nvidia_api_key}",
            "Accept": "text/event-stream" if self.settings.nvidia_chat_stream else "application/json",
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
            {"type": "image_url", "image_url": {"url": self._read_image_data_url(path)}},
        ]

    def _read_image_data_url(self, path: Path) -> str:
        image_b64 = base64.b64encode(path.read_bytes()).decode()
        mime_type = IMAGE_MIME_TYPES[path.suffix.lower()]
        return f"data:{mime_type};base64,{image_b64}"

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
        payload = response.json()
        choices = payload.get("choices", [])
        if not choices:
            raise ValueError("NVIDIA response did not contain choices")
        message = choices[0].get("message", {})
        return str(message.get("content", ""))

    def _content_from_chunk(self, chunk: dict[str, Any]) -> str:
        choices = chunk.get("choices", [])
        if not choices:
            return ""
        delta = choices[0].get("delta", {})
        if "content" in delta:
            return str(delta["content"])
        message = choices[0].get("message", {})
        return str(message.get("content", ""))

    def _prompt(self, context: dict[str, Any]) -> str:
        payload = {
            "crop": context.get("crop"),
            "predicted_label": context.get("raw_label"),
            "display_name_fr": context.get("display_name_fr"),
            "confidence": context.get("confidence"),
            "severity": context.get("severity"),
            "location": context.get("location"),
            "symptoms_declares": context.get("symptoms"),
            "notes_utilisateur": context.get("notes"),
        }
        return (
            "Transforme cette prédiction en JSON strict sans markdown. "
            "Ne change pas la prédiction et n'invente pas une certitude. "
            "Si une image est fournie, utilise-la uniquement comme contexte visuel secondaire. "
            "Format attendu: "
            '{"brief_diagnosis":"...","observed_symptoms":[],"possible_causes":[],'
            '"decisions":[{"priority":"high","action":"...","reason":"..."}],'
            '"farmer_message":"...","warnings":[]}. '
            f"Données: {json.dumps(payload, ensure_ascii=False)}"
        )

    def _extract_json(self, text: str) -> dict[str, Any]:
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise ValueError("LLM response did not contain JSON")
        return json.loads(text[start : end + 1])

    def _validate_payload(self, payload: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
        required = {"brief_diagnosis", "observed_symptoms", "possible_causes", "decisions", "farmer_message", "warnings"}
        if not required.issubset(payload):
            raise ValueError("LLM response missing required keys")
        if not isinstance(payload["decisions"], list):
            raise ValueError("LLM decisions must be a list")
        return payload

    def _local_advice(self, context: dict[str, Any]) -> dict[str, Any]:
        return self.recommendation_engine.build_local_advice(
            crop=context.get("crop"),
            raw_label=context["raw_label"],
            display_name_fr=context["display_name_fr"],
            confidence=context["confidence"],
            severity=context["severity"],
            location=context.get("location"),
            symptoms=context.get("symptoms", []),
            notes=context.get("notes"),
        )
