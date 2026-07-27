from __future__ import annotations

import unittest

from app.models.diagnosis import DiagnosisStatus, Severity
from app.services.recommendation_engine import RecommendationEngine


class RecommendationEngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = RecommendationEngine()

    def test_invalid_label_returns_unknown_diagnosis(self) -> None:
        result = self.engine.normalize_prediction("Invalid", 0.91)

        self.assertEqual(result["status"], DiagnosisStatus.unknown)
        self.assertEqual(result["severity"], Severity.unknown)
        self.assertEqual(result["health_score"], 0)

    def test_mock_prediction_never_returns_healthy_status(self) -> None:
        result = self.engine.normalize_prediction(
            "Rice Healthy",
            0.99,
            is_fallback=True,
        )

        self.assertEqual(result["status"], DiagnosisStatus.unknown)
        self.assertEqual(result["health_score"], 0)

    def test_low_confidence_real_prediction_is_rejected(self) -> None:
        result = self.engine.normalize_prediction("Tomato___Late_blight", 0.2)

        self.assertEqual(result["status"], DiagnosisStatus.unknown)

    def test_hugging_face_maize_label_maps_to_french_name(self) -> None:
        result = self.engine.normalize_prediction(
            "Corn_(maize)___Common_rust_",
            0.91,
        )

        self.assertEqual(result["display_name_fr"], "Rouille commune du maïs")
        self.assertEqual(result["status"], DiagnosisStatus.warning)

    def test_unknown_advice_requests_a_new_photo(self) -> None:
        advice = self.engine.build_local_advice(
            crop="riz",
            raw_label="Invalid",
            display_name_fr="Image non reconnue",
            confidence=0.8,
            severity=Severity.unknown,
            location=None,
            symptoms=[],
            notes=None,
            unreliable=True,
        )

        self.assertIn("Aucun état de santé", advice["brief_diagnosis"])
        self.assertEqual(advice["decisions"][0]["priority"], "high")


if __name__ == "__main__":
    unittest.main()
