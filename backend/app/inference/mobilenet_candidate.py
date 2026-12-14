from __future__ import annotations

import asyncio
from hashlib import file_digest
from io import BytesIO
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageOps

from app.inference.base import BaseInferenceModel, ModelPrediction, ModelUnavailableError
from app.inference.crop_conditioning import build_conditioned_predictions

EXPECTED_SHA256 = "33e13aee3c8d5ab6b86158a0017b7ddd73efaf28122e862d27e3792bce778d94"
EXPECTED_CLASSES = [
    "cassava:bacterial_blight", "cassava:brown_streak_disease", "cassava:green_mottle",
    "cassava:healthy", "cassava:mosaic_disease", "maize:gray_leaf_spot", "maize:healthy",
    "maize:leaf_blight_unspecified", "maize:rust_unspecified",
]
CROP_PREFIXES = {"manioc": ("cassava:",), "cassava": ("cassava:",),
                 "maize": ("maize:",), "mais": ("maize:",), "maïs": ("maize:",)}


def prepare_candidate_image(path: str, *, already_prepared: bool) -> Image.Image:
    with Image.open(path) as image:
        if already_prepared:
            return image.convert("RGB")
        buffer = BytesIO()
        rgb = ImageOps.exif_transpose(image).convert("RGB")
        ImageOps.pad(rgb, (256, 256), method=Image.Resampling.LANCZOS).save(
            buffer, format="JPEG", quality=95, subsampling=0
        )
    buffer.seek(0)
    with Image.open(buffer) as image:
        return image.convert("RGB")


def prepare_onnx_tensor(image: Image.Image) -> np.ndarray:
    pixels = np.asarray(image.resize((224, 224), Image.Resampling.BILINEAR), dtype=np.float32)
    pixels /= 255.0
    mean = np.array((0.485, 0.456, 0.406), dtype=np.float32)
    std = np.array((0.229, 0.224, 0.225), dtype=np.float32)
    return np.ascontiguousarray(((pixels - mean) / std).transpose(2, 0, 1)[None])


class MobileNetCandidate(BaseInferenceModel):
    """Explicit, unpromoted local candidate from the comparative study."""

    model_key = "mobilenet_v8_candidate"
    model_type = "pytorch_mobilenet_v3_small_candidate"
    supported_crops = list(CROP_PREFIXES)

    def __init__(self, model_path: str, *, runtime: str = "pytorch"):
        self.model_path = model_path
        self.runtime = runtime
        if runtime == "onnx":
            self.model_type = "onnx_mobilenet_v3_small_candidate"
        self.model = None
        self.classes: list[str] = []
        self.loaded = False
        self.load_error = None

    async def load(self) -> None:
        await asyncio.to_thread(self._load_sync)

    def _load_sync(self) -> None:
        try:
            self.model = self._load_onnx() if self.runtime == "onnx" else self._load_pytorch()
            self.classes, self.loaded = EXPECTED_CLASSES.copy(), True
            self.load_error = None
        except Exception as exc:
            self.model, self.classes, self.loaded = None, [], False
            self.load_error = str(exc)
            raise ModelUnavailableError(f"Cannot load candidate: {exc}") from exc

    def _load_pytorch(self):
        import torch
        from scripts.training.classifier import build_classifier

        with Path(self.model_path).open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != EXPECTED_SHA256:
                raise ValueError("Unexpected candidate checkpoint SHA-256")
            stream.seek(0)
            checkpoint = torch.load(stream, map_location="cpu", weights_only=True)
        if checkpoint["classes"] != EXPECTED_CLASSES:
            raise ValueError("Checkpoint classes do not match study metadata")
        model = build_classifier(len(EXPECTED_CLASSES), pretrained=False)
        model.load_state_dict(checkpoint["state"], strict=True)
        return model.eval()

    def _load_onnx(self):
        from hashlib import sha256
        import onnxruntime
        from app.inference.model_registry import load_model_registry

        manifest = load_model_registry()["mobilenet_v8_onnx"]
        artifact = Path(self.model_path).read_bytes()
        if sha256(artifact).hexdigest() != manifest.files.get(manifest.entrypoint):
            raise ValueError("Unexpected ONNX candidate SHA-256")
        if manifest.classes != EXPECTED_CLASSES:
            raise ValueError("ONNX classes do not match the study")
        options = onnxruntime.SessionOptions()
        options.intra_op_num_threads = 1
        return onnxruntime.InferenceSession(artifact, sess_options=options, providers=["CPUExecutionProvider"])

    async def predict(self, image_path: str, metadata: dict[str, Any]) -> ModelPrediction:
        if not self.loaded or self.model is None:
            raise ModelUnavailableError("Candidate is not loaded")
        return await asyncio.to_thread(self._predict_sync, image_path, metadata)

    def _predict_sync(self, image_path: str, metadata: dict[str, Any]) -> ModelPrediction:
        crop = metadata.get("normalized_crop")
        if not self.supports_crop(crop):
            raise ModelUnavailableError("Unsupported candidate crop")
        image = prepare_candidate_image(image_path, already_prepared=metadata.get("already_prepared", False))
        conditioned = build_conditioned_predictions(
            probabilities=self._probabilities(image), id2label=dict(enumerate(self.classes)),
            normalized_crop=crop, crop_prefixes=CROP_PREFIXES,
        )
        return ModelPrediction(
            selected_model=self.model_key, model_path=self.model_path, model_type=self.model_type,
            supported_crop=self.supports_crop(crop), predictions=conditioned.predictions,
            confidence=conditioned.predictions[0].confidence, raw_output=conditioned.raw_output,
            warnings=["Candidat expérimental non calibré et non promu.", *conditioned.warnings],
        )

    def _probabilities(self, image: Image.Image) -> list[float]:
        if self.runtime == "onnx":
            logits = self.model.run(["logits"], {"image": prepare_onnx_tensor(image)})[0][0]
            exp = np.exp(logits - logits.max())
            return (exp / exp.sum()).tolist()

        import torch
        from scripts.training.classifier import image_transform

        tensor = image_transform(False)(image).unsqueeze(0)
        with torch.inference_mode():
            return self.model(tensor).softmax(dim=1)[0].tolist()
