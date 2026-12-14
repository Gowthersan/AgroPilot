import hashlib
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.inference.model_registry import BACKEND_ROOT, load_model_registry
from app.main import app
from app.services.model_router import ModelRouter


class ModelRegistryTests(unittest.IsolatedAsyncioTestCase):
    def test_legacy_explicit_checkpoint_stays_on_pytorch(self):
        router = ModelRouter(Settings(
            _env_file=None, enable_mobilenet_candidate=True,
            mobilenet_candidate_runtime=None, mobilenet_candidate_path="private/MobileNet-42.pt",
        ))
        self.assertEqual(router.model_versions()["mobilenet_v8_candidate"]["runtime"], "pytorch")

    def test_relative_defaults_are_independent_of_current_directory(self):
        manifest = load_model_registry()["mobilenet_v8_onnx"]
        with TemporaryDirectory() as directory:
            previous = Path.cwd()
            try:
                os.chdir(directory)
                self.assertEqual(manifest.resolve(None), BACKEND_ROOT / manifest.artifact_path)
                self.assertEqual(manifest.resolve("private/model.onnx"), BACKEND_ROOT / "private/model.onnx")
            finally:
                os.chdir(previous)

    async def test_bad_weight_never_reaches_the_runtime(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "custom-name.onnx"
            path.write_bytes(b"other contents")
            router = ModelRouter(Settings(
                _env_file=None, enable_mobilenet_candidate=True, mobilenet_candidate_path=str(path),
            ))
            key = "mobilenet_v8_candidate"
            with patch.object(router.models[key], "load", new_callable=AsyncMock) as load:
                await router._load_model(key, router.models[key])
                load.assert_not_awaited()
            self.assertFalse(router.model_versions()[key]["hash_verified"])
            self.assertIn("SHA-256", router.models[key].load_error)

    def test_matched_hash_accepts_an_explicit_filename(self):
        manifest = load_model_registry()["mobilenet_v8_onnx"]
        with TemporaryDirectory() as directory:
            path = Path(directory) / "renamed.onnx"
            content = b"example model"
            path.write_bytes(content)
            fingerprint = hashlib.sha256(content).hexdigest()
            manifest = manifest.model_copy(update={"files": {manifest.entrypoint: fingerprint}})
            manifest.verify(path)
            self.assertEqual(manifest.trace()["artifact_sha256"], fingerprint)

    def test_models_endpoint_requires_auth_and_reports_loaded_state(self):
        with patch.multiple(
            get_settings(), enable_real_models=False, enable_llm_advisor=False,
            enable_mobilenet_candidate=True, ml_internal_token="registry-test",
        ), TestClient(app) as client:
            self.assertEqual(client.get("/models").status_code, 401)
            response = client.get("/models", headers={"X-Internal-Token": "registry-test"})
            self.assertEqual(response.status_code, 200)
            candidate = response.json()["models"]["mobilenet_v8_candidate"]
            self.assertEqual(candidate["stage"], "internal_candidate")
            self.assertIsNone(candidate["thresholds"]["active_rejection"])
            self.assertFalse(candidate["loaded"])
            self.assertNotIn("model_path", candidate)
