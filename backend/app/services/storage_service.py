from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from fastapi import UploadFile, status
from fastapi.concurrency import run_in_threadpool

from app.core.config import Settings
from app.core.exceptions import AppException
from app.core.observability import instrument_service
from app.utils.image_preprocessing import InvalidImageError, LowQualityImageError, save_rgb_jpeg


@dataclass(frozen=True)
class StoredImage:
    public_url: str
    local_path: str
    size_bytes: int
    metadata: dict


@instrument_service
class StorageService:
    allowed_content_types = {"image/jpeg", "image/png", "image/webp", "image/jpg"}

    def __init__(self, settings: Settings):
        self.settings = settings
        self.upload_root = Path(settings.upload_dir)

    async def save_diagnosis_image(
        self, file: UploadFile, user_id: str, diagnosis_id: str
    ) -> StoredImage:
        data = await self.read_image_upload(file)
        destination = self.upload_root / user_id / diagnosis_id / "image.jpg"
        try:
            metadata = await run_in_threadpool(save_rgb_jpeg, data, destination)
        except LowQualityImageError as exc:
            raise AppException(str(exc), 422, code="low_quality_image") from exc
        except InvalidImageError as exc:
            raise AppException(str(exc), status.HTTP_400_BAD_REQUEST) from exc
        return StoredImage(
            public_url="",
            local_path=str(destination),
            size_bytes=destination.stat().st_size,
            metadata=metadata,
        )

    async def read_image_upload(self, file: UploadFile) -> bytes:
        content_type = (file.content_type or "").lower()
        if content_type and content_type not in self.allowed_content_types:
            raise AppException("Only JPEG, PNG and WEBP images are supported", status.HTTP_415_UNSUPPORTED_MEDIA_TYPE)

        data = await file.read(self.settings.max_upload_size_bytes + 1)
        if not data:
            raise AppException("Uploaded image is empty", status.HTTP_400_BAD_REQUEST)
        if len(data) > self.settings.max_upload_size_bytes:
            raise AppException(
                f"Image exceeds {self.settings.max_upload_size_mb} MB limit",
                status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            )

        return data
