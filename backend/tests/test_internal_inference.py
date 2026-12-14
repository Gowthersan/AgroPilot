import io
import importlib.util
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

from app.core.config import Settings, get_settings
from app.main import app


class InternalInferenceTests(unittest.TestCase):
    def test_candidate_endpoint_requires_internal_auth_and_opt_in(self):
        settings = get_settings()
        with patch.multiple(
            settings, enable_real_models=False, enable_llm_advisor=False,
            enable_mobilenet_candidate=False, ml_internal_token="test-service-token",
        ), TestClient(app) as client:
            self.assertEqual(self._request_candidate(client, {}).status_code, 401)
            response = self._request_candidate(client, {"X-Internal-Token": "test-service-token"})
            self.assertEqual(response.status_code, 404)

    @unittest.skipUnless(importlib.util.find_spec("torchvision"), "torchvision is required")
    def test_enabled_but_unloaded_candidate_returns_unavailable(self):
        settings = get_settings()
        with patch.multiple(
            settings, enable_real_models=False, enable_llm_advisor=False,
            enable_mobilenet_candidate=True, ml_internal_token="test-service-token",
        ), TestClient(app) as client:
            headers = {"X-Internal-Token": "test-service-token"}
            rejected = self._request_candidate(client, headers, self._picture(uniform=True))
            self.assertEqual(rejected.status_code, 422)
            self.assertEqual(rejected.json()["code"], "low_quality_image")
            response = self._request_candidate(client, headers)
            self.assertEqual(response.status_code, 503)
            self.assertEqual(response.json()["code"], "model_unavailable")

    def _request_candidate(self, client, headers, picture=None):
        return client.post(
            "/internal/inference/candidate", headers=headers, data={"crop": "manioc"},
            files={"file": ("image.jpg", picture or self._picture(), "image/jpeg")},
        )

    def test_auth_validation_and_mock_inference(self):
        settings = get_settings()
        with tempfile.TemporaryDirectory() as upload_dir, patch.multiple(
            settings, app_env="test", ml_internal_token="test-service-token", enable_real_models=False,
            enable_mock_fallback=True, enable_llm_advisor=False, upload_dir=upload_dir,
        ), TestClient(app) as client:
            denied = client.post("/internal/inference")
            self.assertEqual(client.get("/health/live").json(), {"status": "ok"})
            self.assertEqual(client.get("/health/ready").json(), {"status": "ready"})
            self.assertEqual(denied.status_code, 401)
            self.assertIn("x-request-id", denied.headers)
            headers = {"X-Internal-Token": "test-service-token"}
            invalid = client.post("/internal/inference", headers=headers,
                data={"diagnosis_id": "dgn_test", "crop": "tomate"},
                files={"file": ("image.jpg", b"invalid", "image/jpeg")})
            self.assertEqual(invalid.status_code, 400)
            for picture in (self._picture(size=(31, 64)), self._picture(uniform=True)):
                with self.subTest(picture_size=len(picture)):
                    rejected = self._analyze(client, "manioc", picture)
                    self.assertEqual(rejected.status_code, 422)
                    self.assertEqual(rejected.json()["code"], "low_quality_image")
                    self.assertIn("x-request-id", rejected.headers)
                    self.assertEqual(list(Path(upload_dir).iterdir()), [])
            response = client.post("/internal/inference", headers=headers,
                data={"diagnosis_id": "dgn_test", "crop": "tomate"},
                files={"file": ("image.jpg", self._picture(), "image/jpeg")})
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
                self.assertEqual(client.get("/health/live").status_code, 200)
                readiness = client.get("/health/ready")
                self.assertEqual(readiness.status_code, 503)
                self.assertEqual(readiness.json()["code"], "model_unavailable")
                self.assertTrue(models["cropnet_cassava"]["load_error"])
                self.assertFalse(models["mock_plant_disease"]["loaded"])
                self.assertEqual(client.get("/uploads/example.jpg").status_code, 404)
                self.assertEqual(list(Path(folder).rglob("*.jpg")), [])

    def test_mock_is_explicit_and_test_only(self):
        for environment in ("development", "production", "test"):
            with self.subTest(environment=environment):
                settings = Settings(_env_file=None, app_env=environment, enable_mock_fallback=True)
                self.assertEqual(settings.allow_mock_inference, environment == "test")

    def _analyze(self, client, crop, picture=None):
        return client.post(
            "/internal/inference",
            headers={"X-Internal-Token": "test-service-token"},
            data={"diagnosis_id": "dgn_test", "crop": crop},
            files={"file": ("image.jpg", picture or self._picture(), "image/jpeg")},
        )

    def _picture(self, *, size=(64, 64), uniform=False):
        image = Image.new("RGB", size, "blue")
        if not uniform:
            ImageDraw.Draw(image).ellipse((4, 4, 24, 24), fill="green")
        picture = io.BytesIO()
        image.save(picture, format="JPEG")
        return picture.getvalue()
