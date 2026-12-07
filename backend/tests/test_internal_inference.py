import io
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

from app.core.config import Settings, get_settings
from app.main import app


class InternalInferenceTests(unittest.TestCase):
    def test_auth_validation_and_mock_inference(self):
        settings = get_settings()
        with tempfile.TemporaryDirectory() as upload_dir, patch.multiple(
            settings, app_env="test", ml_internal_token="test-service-token", enable_real_models=False,
            enable_mock_fallback=True, enable_llm_advisor=False, upload_dir=upload_dir,
        ), TestClient(app) as client:
            denied = client.post("/internal/inference")
            self.assertEqual(denied.status_code, 401)
            self.assertIn("x-request-id", denied.headers)
            headers = {"X-Internal-Token": "test-service-token"}
            invalid = client.post("/internal/inference", headers=headers,
                data={"diagnosis_id": "dgn_test", "crop": "tomate"},
                files={"file": ("image.jpg", b"invalid", "image/jpeg")})
            self.assertEqual(invalid.status_code, 400)
            picture = io.BytesIO()
            Image.new("RGB", (64, 64), "blue").save(picture, format="JPEG")
            response = client.post("/internal/inference", headers=headers,
                data={"diagnosis_id": "dgn_test", "crop": "tomate"},
                files={"file": ("image.jpg", picture.getvalue(), "image/jpeg")})
            self.assertEqual(response.status_code, 200, response.text)
            self.assertTrue(response.json()["model"]["is_fallback"])
            self.assertEqual(response.json()["prediction"]["status"], "unknown")
            self.assertEqual(response.json()["prediction"]["health_score"], 0)
            self.assertEqual(list(Path(upload_dir).rglob("*.jpg")), [])

    def test_model_failures_and_unsupported_crops(self):
        settings = get_settings()
        with tempfile.TemporaryDirectory() as folder:
            broken = Path(folder) / "broken"
            (broken / "variables").mkdir(parents=True)
            for name in (
                "saved_model.pb", "variables/variables.index",
                "variables/variables.data-00000-of-00001",
            ):
                (broken / name).write_bytes(b"invalid model bytes")
            missing = str(Path(folder) / "missing")
            with patch.multiple(
                settings, app_env="production", ml_internal_token="test-service-token",
                enable_real_models=True, enable_mock_fallback=True, enable_llm_advisor=False,
                upload_dir=folder, cassava_model_path=str(broken),
                vit_model_path=missing, general_resnet_model_path=missing,
            ), TestClient(app) as client:
                for crop in ("patate", "patate douce", "sweet potato", "plantain", "taro", "igname"):
                    with self.subTest(crop=crop):
                        response = self._analyze(client, crop)
                        self.assertEqual(response.status_code, 422)
                        self.assertEqual(response.json()["code"], "unsupported_crop")
                for crop in ("manioc", "riz", "pomme de terre"):
                    with self.subTest(crop=crop):
                        response = self._analyze(client, crop)
                        self.assertEqual(response.status_code, 503)
                        self.assertEqual(response.json()["code"], "model_unavailable")
                models = client.get("/health").json()["models"]
                self.assertTrue(models["cropnet_cassava"]["load_error"])
                self.assertFalse(models["mock_plant_disease"]["loaded"])
                self.assertEqual(client.get("/uploads/example.jpg").status_code, 404)
                self.assertEqual(list(Path(folder).rglob("*.jpg")), [])

    def test_mock_is_explicit_and_test_only(self):
        for environment in ("development", "production", "test"):
            with self.subTest(environment=environment):
                settings = Settings(_env_file=None, app_env=environment, enable_mock_fallback=True)
                self.assertEqual(settings.allow_mock_inference, environment == "test")

    def _analyze(self, client, crop):
        picture = io.BytesIO()
        Image.new("RGB", (64, 64), "blue").save(picture, format="JPEG")
        return client.post(
            "/internal/inference",
            headers={"X-Internal-Token": "test-service-token"},
            data={"diagnosis_id": "dgn_test", "crop": crop},
            files={"file": ("image.jpg", picture.getvalue(), "image/jpeg")},
        )
