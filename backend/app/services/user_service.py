from __future__ import annotations

from collections import Counter

from app.core.observability import instrument_service
from app.models.base import utc_now
from app.models.diagnosis import Diagnosis, DiagnosisStatus, UserValidation
from app.models.user import User
from app.schemas.user import UserRead, UserStats, UserUpdate
from app.utils.response_builder import jsonable


@instrument_service
class UserService:
    def to_read(self, user: User) -> UserRead:
        return UserRead(
            id=user.user_id,
            full_name=user.full_name,
            email=user.email,
            phone=user.phone,
            role=user.role,
            location=user.location,
            preferred_language=user.preferred_language,
            created_at=user.created_at,
        )

    async def update_profile(self, user: User, payload: UserUpdate) -> UserRead:
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(user, key, value)
        user.updated_at = utc_now()
        await user.save()
        return self.to_read(user)

    async def stats(self, user: User) -> UserStats:
        diagnoses = await Diagnosis.find(Diagnosis.user_id == user.user_id).sort("-created_at").to_list()
        total = len(diagnoses)
        confirmed = sum(1 for item in diagnoses if item.user_validation == UserValidation.confirmed)
        sick = sum(1 for item in diagnoses if item.status == DiagnosisStatus.sick)
        warning = sum(1 for item in diagnoses if item.status == DiagnosisStatus.warning)
        healthy = sum(1 for item in diagnoses if item.status == DiagnosisStatus.healthy)
        health_scores = [item.health_score for item in diagnoses if item.health_score is not None]
        crop_counts = Counter(item.normalized_crop or item.crop_input or "unknown" for item in diagnoses)

        latest = [
            {
                "id": item.diagnosis_id,
                "crop": item.normalized_crop,
                "status": item.status,
                "health_score": item.health_score,
                "created_at": jsonable(item.created_at),
            }
            for item in diagnoses[:5]
        ]

        return UserStats(
            total_diagnoses=total,
            confirmed_diagnoses=confirmed,
            sick_count=sick,
            warning_count=warning,
            healthy_count=healthy,
            latest_diagnoses=latest,
            top_crops=[{"crop": crop, "count": count} for crop, count in crop_counts.most_common(5)],
            average_health_score=round(sum(health_scores) / len(health_scores), 2) if health_scores else 0.0,
        )
