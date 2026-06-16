from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_diagnosis_service, require_admin
from app.models.user import User
from app.schemas.diagnosis import TrainingDataRow
from app.services.diagnosis_service import DiagnosisService

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/export-training-data", response_model=list[TrainingDataRow])
async def export_training_data(
    _: User = Depends(require_admin),
    diagnosis_service: DiagnosisService = Depends(get_diagnosis_service),
) -> list[TrainingDataRow]:
    return await diagnosis_service.export_training_data()
