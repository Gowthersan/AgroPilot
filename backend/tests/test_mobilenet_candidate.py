import importlib.util
import tempfile
import unittest
from pathlib import Path

HAS_RUNTIME = all(importlib.util.find_spec(name) for name in ("torch", "torchvision"))


class CandidateConfigurationTests(unittest.TestCase):
    def test_disabled_candidate_does_not_import_torchvision(self):
        import builtins
        from unittest.mock import patch
        from app.core.config import Settings
        from app.services.model_router import ModelRouter

        original_import = builtins.__import__

        def guarded_import(name, *args, **kwargs):
            if name == "torchvision" or name.startswith("torchvision."):
                raise AssertionError("torchvision imported while candidate disabled")
            return original_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=guarded_import):
            router = ModelRouter(Settings(enable_mobilenet_candidate=False))
        self.assertNotIn("mobilenet_v8_candidate", router.models)


@unittest.skipUnless(HAS_RUNTIME, "PyTorch and torchvision are required")
class CandidateTests(unittest.TestCase):
    def test_tensor_matches_study_preparation(self):
        from io import BytesIO
        from PIL import Image, ImageOps
        from torchvision import transforms
        import torch

        from app.inference.mobilenet_candidate import prepare_candidate_image
        from scripts.training.classifier import image_transform

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "source.png"
            Image.new("RGB", (19, 13), (80, 120, 40)).save(path)
            with Image.open(path) as image:
                reference = ImageOps.pad(ImageOps.exif_transpose(image).convert("RGB"),
                                         (256, 256), method=Image.Resampling.LANCZOS)
                encoded = BytesIO()
                reference.save(encoded, format="JPEG", quality=95, subsampling=0)
            encoded.seek(0)
            with Image.open(encoded) as image:
                reference = image.convert("RGB")
            pipeline = transforms.Compose([
                transforms.Resize((224, 224), antialias=True), transforms.ToTensor(),
                transforms.Normalize((.485, .456, .406), (.229, .224, .225)),
            ])
            actual = image_transform(False)(prepare_candidate_image(str(path), already_prepared=False))
            self.assertTrue(torch.equal(actual, pipeline(reference)))

    def test_rejects_untrusted_checkpoint(self):
        from app.inference.base import ModelUnavailableError
        from app.inference.mobilenet_candidate import MobileNetCandidate

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "candidate.pt"
            path.write_bytes(b"not the study checkpoint")
            model = MobileNetCandidate(str(path))
            with self.assertRaises(ModelUnavailableError):
                model._load_sync()
            self.assertFalse(model.loaded)
