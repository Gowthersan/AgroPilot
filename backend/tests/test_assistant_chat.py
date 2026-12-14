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
    def test_gemini_discloses_provider_and_omits_user_identity(self) -> None:
        service = LLMAdvisorService(Settings(
            _env_file=None, gemini_api_key="unit-test", enable_llm_advisor=True,
        ), RecommendationEngine())
        asyncio.run(service.load())
        with patch.object(service, "_gemini_response", return_value="Une réponse.") as generate:
            result = asyncio.run(service.chat(user=self.user, payload=self.payload))
        self.assertEqual(result.advisor.source, "gemini")
        self.assertEqual(result.advisor.model, "gemini-3.1-flash-lite")
        self.assertNotIn(self.user.full_name, generate.call_args.args[0][0]["content"])
        self.assertNotIn(self.user.location, generate.call_args.args[0][0]["content"])

    def setUp(self) -> None:
        self.settings = Settings(
            _env_file=None,
            enable_llm_advisor=True,
            gemini_api_key="test-key",
            gemini_model="gemini-3.1-flash-lite",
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

    def test_chat_returns_real_gemini_metadata(self) -> None:
        with patch.object(
            self.service,
            "_generate_chat_sync",
            return_value="Vérifiez d'abord l'arrosage et les feuilles les plus âgées.",
        ) as generate:
            response = asyncio.run(
                self.service.chat(user=self.user, payload=self.payload)
            )

        generate.assert_called_once_with(self.payload)
        self.assertEqual(response.message.role, "assistant")
        self.assertEqual(response.advisor.source, "gemini")
        self.assertEqual(response.advisor.model, self.settings.gemini_model)

    def test_chat_rejects_unconfigured_advisor(self) -> None:
        service = LLMAdvisorService(
            Settings(
                _env_file=None, enable_llm_advisor=True,
                gemini_api_key=None, gemini_model="gemini-3.1-flash-lite",
            ),
            RecommendationEngine(),
        )

        with self.assertRaises(AppException) as raised:
            asyncio.run(service.chat(user=self.user, payload=self.payload))

        self.assertEqual(raised.exception.status_code, 503)

    def test_gemini_with_key_requires_an_explicit_model(self) -> None:
        service = LLMAdvisorService(
            Settings(_env_file=None, gemini_api_key="test-key", gemini_model=""),
            RecommendationEngine(),
        )
        asyncio.run(service.load())
        self.assertFalse(service.loaded)

    def test_chat_contains_history_and_context(self) -> None:
        messages = self.service._chat_messages(self.payload)
        self.assertEqual(messages[-1]["role"], "user")
        self.assertIn("Maïs", messages[0]["content"])

    @patch("app.services.llm_advisor_service.requests.post")
    def test_chat_uses_gemini_endpoint(self, post: Mock) -> None:
        response = post.return_value.__enter__.return_value
        response.ok = True
        response.is_redirect = False
        response.json.return_value = {"choices": [{"message": {"content": "Bonjour"}}]}
        result = asyncio.run(self.service.chat(user=self.user, payload=self.payload))

        self.assertEqual(result.message.content, "Bonjour")
        self.assertEqual(post.call_args.args[0], "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions")
        self.assertEqual(post.call_args.kwargs["json"]["reasoning_effort"], "minimal")
        self.assertFalse(post.call_args.kwargs["allow_redirects"])
