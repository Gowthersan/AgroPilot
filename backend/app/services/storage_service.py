from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from fastapi import UploadFile, status

from app.core.config import Settings
from app.core.exceptions import AppException
from app.core.observability import instrument_service
from app.models.image_asset import ImageAsset
from app.utils.image_preprocessing import InvalidImageError, image_quality_metadata, save_rgb_jpeg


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

        destination = self.upload_root / user_id / diagnosis_id / "image.jpg"
        try:
            metadata = save_rgb_jpeg(data, destination)
        except InvalidImageError as exc:
            raise AppException(str(exc), status.HTTP_400_BAD_REQUEST) from exc
        metadata.update(image_quality_metadata(str(destination)))

        public_url = f"/uploads/{user_id}/{diagnosis_id}/image.jpg"
        if self.settings.s3_enabled:
            public_url = await self._upload_to_s3(destination, public_url)

        return StoredImage(
            public_url=public_url,
            local_path=str(destination),
            size_bytes=destination.stat().st_size,
            metadata=metadata,
        )

    async def record_asset(
        self,
        *,
        user_id: str,
        diagnosis_id: str,
        file: UploadFile,
        stored_image: StoredImage,
    ) -> ImageAsset:
        asset = ImageAsset(
            user_id=user_id,
            diagnosis_id=diagnosis_id,
            original_filename=file.filename,
            content_type=file.content_type,
            storage_backend="local",
            local_path=stored_image.local_path,
            public_url=stored_image.public_url,
            size_bytes=stored_image.size_bytes,
            metadata=stored_image.metadata,
        )
        await asset.insert()
        return asset

    async def _upload_to_s3(self, destination: Path, fallback_url: str) -> str:
        return fallback_url
