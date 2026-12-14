from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Any

from PIL import Image, ImageFilter, ImageStat, UnidentifiedImageError

MINIMUM_IMAGE_SIDE = 32


class InvalidImageError(ValueError):
    pass


class LowQualityImageError(ValueError):
    pass


def verify_image_bytes(data: bytes) -> None:
    try:
        with Image.open(BytesIO(data)) as image:
            image.verify()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise InvalidImageError("Uploaded file is not a valid image") from exc


def decode_rgb_upload(data: bytes) -> Image.Image:
    verify_image_bytes(data)
    try:
        with Image.open(BytesIO(data)) as image:
            if min(image.size) < MINIMUM_IMAGE_SIDE:
                raise LowQualityImageError("Image sides must be at least 32 pixels")
            return image.convert("RGB")
    except OSError as exc:
        raise InvalidImageError("Uploaded file is not a valid image") from exc


def save_rgb_jpeg(data: bytes, destination: Path) -> dict[str, Any]:
    image = decode_rgb_upload(data)
    metadata = image_quality_metadata(image)
    destination.parent.mkdir(parents=True, exist_ok=True)
    image.save(destination, format="JPEG", quality=92, optimize=True)
    return {"width": image.width, "height": image.height, "format": "JPEG", **metadata}


def prepare_pil_image(image_path: str, size: tuple[int, int] = (224, 224)) -> Image.Image:
    with Image.open(image_path) as image:
        return image.convert("RGB").resize(size)


def image_quality_metadata(image: Image.Image) -> dict[str, float]:
    if all(minimum == maximum for minimum, maximum in image.getextrema()):
        raise LowQualityImageError("Image has no visible detail")
    preview = image.convert("L")
    preview.thumbnail((256, 256))
    edges = preview.filter(ImageFilter.FIND_EDGES)
    if min(edges.size) < 3:
        return {"edge_variance": 0.0}
    interior = edges.crop((1, 1, edges.width - 1, edges.height - 1))
    return {"edge_variance": ImageStat.Stat(interior).var[0]}
