from __future__ import annotations

import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from app.core.config import Settings
from app.core.exceptions import AppException
from app.schemas.assistant import AssistantChatRequest
from app.services.llm_advisor_service import LLMAdvisorService
from app.services.recommendation_engine import RecommendationEngine


class AssistantChatTests(unittest.TestCase):
    def setUp(self) -> None:
        self.settings = Settings(
            enable_llm_advisor=True,
            nvidia_api_key="test-key",
        )
        self.service = LLMAdvisorService(self.settings, RecommendationEngine())
        asyncio.run(self.service.load())
        self.user = SimpleNamespace(
            full_name="Morel Test",
            location="Lagos",
        )
        self.payload = AssistantChatRequest(
            messages=[
                {"role": "user", "content": "Pourquoi mes feuilles jaunissent ?"}
            ],
            context={"crop_names": ["Maïs", "Tomate"]},
        )

    def test_chat_returns_real_nvidia_metadata(self) -> None:
        with patch.object(
            self.service,
            "_generate_chat_sync",
            return_value="Vérifiez d'abord l'arrosage et les feuilles les plus âgées.",
        ) as generate:
            response = asyncio.run(
                self.service.chat(user=self.user, payload=self.payload)
            )

        generate.assert_called_once_with(self.user, self.payload)
        self.assertEqual(response.message.role, "assistant")
        self.assertEqual(response.advisor.source, "nvidia")
        self.assertEqual(response.advisor.model, self.settings.nvidia_chat_model)

    def test_chat_rejects_unconfigured_advisor(self) -> None:
        service = LLMAdvisorService(
            Settings(enable_llm_advisor=True, nvidia_api_key=None),
            RecommendationEngine(),
        )

        with self.assertRaises(AppException) as raised:
            asyncio.run(service.chat(user=self.user, payload=self.payload))

        self.assertEqual(raised.exception.status_code, 503)

    def test_chat_payload_contains_history_and_context(self) -> None:
        request_payload = self.service._chat_payload(self.user, self.payload)

        self.assertEqual(request_payload["messages"][-1]["role"], "user")
        self.assertIn("Maïs", request_payload["messages"][0]["content"])
        self.assertLessEqual(request_payload["max_tokens"], 4096)
        self.assertFalse(request_payload["chat_template_kwargs"]["thinking"])
        self.assertFalse(request_payload["include_reasoning"])
        self.assertFalse(request_payload["stream"])

    @patch("app.services.llm_advisor_service.time.sleep")
    @patch("app.services.llm_advisor_service.requests.post")
    def test_chat_retries_transient_provider_failure(
        self,
        post: Mock,
        sleep: Mock,
    ) -> None:
        failed = Mock(status_code=502)
        succeeded = Mock(status_code=200)
        post.side_effect = [failed, succeeded]

        response = self.service._post_chat_with_retry({"messages": []}, stream=False)

        self.assertIs(response, succeeded)
        self.assertEqual(post.call_count, 2)
        self.assertFalse(post.call_args.kwargs["stream"])
        sleep.assert_called_once()


if __name__ == "__main__":
    unittest.main()
