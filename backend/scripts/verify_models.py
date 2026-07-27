from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.core.config import Settings
from app.core.logging import configure_logging
from app.services.model_router import ModelRouter
from app.services.recommendation_engine import RecommendationEngine

REAL_MODEL_KEYS = (
    "cropnet_cassava",
    "hf_resnet_plant_disease",
    "vit_crop_leaf_diseases",
)


async def main() -> None:
    arguments = parse_arguments()
    configure_logging()
    settings = Settings(enable_real_models=True, enable_mock_fallback=False)
    router = ModelRouter(settings)
    await router.load_models()
    status = router.status()
    print(json.dumps(status, ensure_ascii=False, indent=2))
    ensure_real_models_loaded(status)

    if arguments.image:
        result = await router.predict(
            str(arguments.image),
            {"normalized_crop": arguments.crop},
        )
        print(result.model_dump_json(indent=2))
        print_normalized_result(result, arguments.crop)


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Load every local model and optionally run one inference."
    )
    parser.add_argument("--image", type=Path)
    parser.add_argument("--crop", default="manioc")
    return parser.parse_args()


def ensure_real_models_loaded(status: dict) -> None:
    failed_models = [
        model_key
        for model_key in REAL_MODEL_KEYS
        if not status.get(model_key, {}).get("loaded")
    ]
    if failed_models:
        raise SystemExit("Models failed to load: " + ", ".join(failed_models))


def print_normalized_result(result, crop: str) -> None:
    top_prediction = result.predictions[0]
    engine = RecommendationEngine()
    normalized = engine.normalize_prediction(
        top_prediction.raw_label,
        top_prediction.confidence,
        is_fallback=result.is_fallback,
    )
    advice = engine.build_local_advice(
        crop=crop,
        raw_label=top_prediction.raw_label,
        display_name_fr=normalized["display_name_fr"],
        confidence=top_prediction.confidence,
        severity=normalized["severity"],
        location=None,
        symptoms=[],
        notes=None,
        unreliable=normalized["status"] == "unknown",
    )
    print(
        json.dumps(
            {"normalized_prediction": normalized, "advice": advice},
            ensure_ascii=False,
            indent=2,
            default=str,
        )
    )


if __name__ == "__main__":
    asyncio.run(main())
