from __future__ import annotations

import asyncio
import json
import unittest
from unittest.mock import patch

from app.core.config import Settings
from app.services.llm_advisor_service import LLMAdvisorService
from app.services.recommendation_engine import RecommendationEngine


class StreamResponse:
    def iter_lines(self):
        yield f"data: {json.dumps({'choices': [{'delta': {'content': None}}]})}".encode()
        yield f"data: {json.dumps({'choices': [{'delta': {'content': 'Bonjour'}}]})}".encode()
        yield b"data: [DONE]"


class LLMAdvisorServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        settings = Settings(
            enable_llm_advisor=True,
            nvidia_api_key="test-key",
        )
        self.service = LLMAdvisorService(settings, RecommendationEngine())
        asyncio.run(self.service.load())
        self.context = {
            "crop": "tomate",
            "selected_model": "hf_resnet_plant_disease",
            "raw_label": "Pepper,_bell___Bacterial_spot",
            "display_name_fr": "Image non reconnue pour un diagnostic fiable",
            "confidence": 0.19,
            "severity": "unknown",
            "status": "unknown",
            "is_reliable": False,
            "is_fallback": False,
            "symptoms": [],
        }

    def test_unreliable_real_prediction_is_still_sent_to_nvidia(self) -> None:
        generated = {
            "brief_diagnosis": "Diagnostic non fiable.",
            "observed_symptoms": [],
            "possible_causes": [],
            "decisions": [],
            "farmer_message": "Reprendre une photo.",
            "warnings": ["Confiance faible."],
        }

        with patch.object(self.service, "_generate_sync", return_value=generated) as call:
            result = asyncio.run(self.service.generate_advice(self.context))

        call.assert_called_once_with(self.context)
        self.assertEqual(result["_advisor"]["source"], "nvidia")
        self.assertFalse(result["_advisor"]["used_fallback"])

    def test_mock_prediction_never_reaches_nvidia(self) -> None:
        context = {**self.context, "is_fallback": True}

        with patch.object(self.service, "_generate_sync") as call:
            result = asyncio.run(self.service.generate_advice(context))

        call.assert_not_called()
        self.assertEqual(result["_advisor"]["source"], "local")
        self.assertEqual(result["_advisor"]["fallback_reason"], "mock_model_result")

    def test_stream_ignores_null_content_chunks(self) -> None:
        content = self.service._read_stream(StreamResponse())

        self.assertEqual(content, "Bonjour")


if __name__ == "__main__":
    unittest.main()
