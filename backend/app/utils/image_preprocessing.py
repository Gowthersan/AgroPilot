from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Any

from PIL import Image, UnidentifiedImageError


class InvalidImageError(ValueError):
    pass


def verify_image_bytes(data: bytes) -> None:
    try:
        with Image.open(BytesIO(data)) as image:
            image.verify()
    except (UnidentifiedImageError, OSError) as exc:
        raise InvalidImageError("Uploaded file is not a valid image") from exc


def save_rgb_jpeg(data: bytes, destination: Path) -> dict[str, Any]:
    verify_image_bytes(data)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(BytesIO(data)) as image:
        rgb_image = image.convert("RGB")
        rgb_image.save(destination, format="JPEG", quality=92, optimize=True)
        width, height = rgb_image.size
    return {"width": width, "height": height, "format": "JPEG"}


def prepare_pil_image(image_path: str, size: tuple[int, int] = (224, 224)) -> Image.Image:
    image = Image.open(image_path).convert("RGB")
    return image.resize(size)


def image_quality_metadata(image_path: str) -> dict[str, Any]:
    return {}
