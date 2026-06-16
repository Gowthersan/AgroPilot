from app.models.crop import Crop
from app.models.decision import Decision
from app.models.diagnosis import Diagnosis
from app.models.feedback import Feedback
from app.models.image_asset import ImageAsset
from app.models.user import User

DOCUMENT_MODELS = [User, Crop, Diagnosis, Feedback, ImageAsset, Decision]

__all__ = [
    "Crop",
    "Decision",
    "Diagnosis",
    "Feedback",
    "ImageAsset",
    "User",
    "DOCUMENT_MODELS",
]
