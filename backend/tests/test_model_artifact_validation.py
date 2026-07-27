from __future__ import annotations

import asyncio
import tempfile
import unittest

from app.inference.cropnet_cassava import CropNetCassavaModel
from app.inference.hf_resnet_plant_disease import HFResNetPlantDiseaseModel
from app.inference.base import ModelUnavailableError


class ModelArtifactValidationTests(unittest.TestCase):
    def test_cropnet_reports_missing_saved_model_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            model = CropNetCassavaModel(directory)

            with self.assertRaisesRegex(
                ModelUnavailableError,
                "Incomplete TensorFlow SavedModel",
            ):
                asyncio.run(model.load())

    def test_hugging_face_model_reports_missing_config_files(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            model = HFResNetPlantDiseaseModel(directory)

            with self.assertRaisesRegex(
                ModelUnavailableError,
                "Incomplete Hugging Face model",
            ):
                asyncio.run(model.load())


if __name__ == "__main__":
    unittest.main()
