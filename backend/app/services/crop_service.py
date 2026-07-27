from __future__ import annotations

from fastapi import status

from app.core.exceptions import AppException
from app.core.observability import instrument_service
from app.models.base import utc_now
from app.models.crop import Crop, CropStatus
from app.models.user import User
from app.schemas.crop import CropCreate, CropRead, CropSignalRead, CropUpdate
from app.services.crop_signal_catalog import CropSignal, CropSignalCatalog


@instrument_service
class CropService:
    def __init__(self) -> None:
        self.signal_catalog = CropSignalCatalog()

    def normalize_crop(self, crop: str | None) -> tuple[str | None, float]:
        return self.signal_catalog.normalize(crop)

    def list_crop_signals(self) -> list[CropSignalRead]:
        return [self._to_signal_read(signal) for signal in self.signal_catalog.supported_signals()]

    async def list_crops(self, user: User) -> list[CropRead]:
        crops = await Crop.find(Crop.user_id == user.user_id).sort("-created_at").to_list()
        return [self.to_read(crop) for crop in crops]

    async def ensure_supported_crops(self, user: User) -> list[CropRead]:
        existing_crops = await Crop.find(Crop.user_id == user.user_id).to_list()
        crops_by_signal = await self._crops_by_signal(existing_crops)
        crops = []
        for signal in self.signal_catalog.supported_signals():
            crop = crops_by_signal.get(signal.model_signal)
            if crop is None:
                crop = await self._create_supported_crop(user, signal)
            crops.append(crop)
        return [self.to_read(crop) for crop in crops]

    async def create_crop(self, user: User, payload: CropCreate) -> CropRead:
        model_signal = self._model_signal_for_create(payload)
        values = payload.model_dump(exclude={"model_signal"}, exclude_none=True)
        if "name" not in values:
            values["name"] = self.signal_catalog.display_name(model_signal)
        crop = Crop(user_id=user.user_id, model_signal=model_signal, **values)
        await crop.insert()
        return self.to_read(crop)

    async def update_crop(self, user: User, crop_id: str, payload: CropUpdate) -> CropRead:
        crop = await Crop.find_one(Crop.crop_id == crop_id, Crop.user_id == user.user_id)
        if crop is None:
            raise AppException("Crop not found", status.HTTP_404_NOT_FOUND)
        values = payload.model_dump(exclude_unset=True)
        if "model_signal" in values:
            values["model_signal"] = self._validated_model_signal(values["model_signal"])
        elif "name" in values:
            values["model_signal"] = self._optional_model_signal(values["name"])
        for key, value in values.items():
            setattr(crop, key, value)
        crop.updated_at = utc_now()
        await crop.save()
        return self.to_read(crop)

    async def get_owned_crop(self, user: User, crop_id: str) -> Crop | None:
        return await Crop.find_one(Crop.crop_id == crop_id, Crop.user_id == user.user_id)

    async def update_crop_health(self, crop_id: str | None, status_value: str, health_score: int) -> None:
        if not crop_id:
            return
        crop = await Crop.find_one(Crop.crop_id == crop_id)
        if crop is None:
            return
        crop.status = CropStatus(status_value)
        crop.latest_health_score = health_score
        crop.updated_at = utc_now()
        await crop.save()

    def to_read(self, crop: Crop) -> CropRead:
        return CropRead(
            id=crop.crop_id,
            user_id=crop.user_id,
            name=crop.name,
            model_signal=crop.model_signal,
            scientific_name=crop.scientific_name,
            local_name=crop.local_name,
            variety=crop.variety,
            location=crop.location,
            plot_name=crop.plot_name,
            status=crop.status,
            latest_health_score=crop.latest_health_score,
            created_at=crop.created_at,
            updated_at=crop.updated_at,
        )

    def _model_signal_for_create(self, payload: CropCreate) -> str | None:
        if payload.model_signal:
            return self._validated_model_signal(payload.model_signal)
        return self._optional_model_signal(payload.name)

    def _validated_model_signal(self, value: str | None) -> str | None:
        if value is None:
            return None
        signal = self.signal_catalog.get_supported(value)
        if signal is None:
            raise AppException(
                "Unsupported model_signal. Use GET /api/v1/crops/signals.",
                422,
            )
        return signal.model_signal

    def _optional_model_signal(self, value: str | None) -> str | None:
        signal = self.signal_catalog.get_supported(value)
        if signal is None:
            return None
        return signal.model_signal

    def _to_signal_read(self, signal: CropSignal) -> CropSignalRead:
        return CropSignalRead(
            model_signal=signal.model_signal,
            display_name=signal.display_name,
            aliases=signal.aliases,
            primary_model=signal.primary_model,
            supported_models=signal.supported_models,
            diagnosis_form_value=signal.model_signal,
        )

    async def _crops_by_signal(self, crops: list[Crop]) -> dict[str, Crop]:
        crops_by_signal = {}
        for crop in crops:
            model_signal = crop.model_signal or self._optional_model_signal(crop.name)
            if model_signal is None or model_signal in crops_by_signal:
                continue
            if crop.model_signal != model_signal:
                crop.model_signal = model_signal
                crop.updated_at = utc_now()
                await crop.save()
            crops_by_signal[model_signal] = crop
        return crops_by_signal

    async def _create_supported_crop(self, user: User, signal: CropSignal) -> Crop:
        crop = Crop(
            user_id=user.user_id,
            name=signal.display_name,
            model_signal=signal.model_signal,
        )
        await crop.insert()
        return crop
