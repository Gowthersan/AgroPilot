"""Inspect candidate and served model outputs on one explicitly selected image."""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.core.config import get_settings
from app.inference.mobilenet_candidate import MobileNetCandidate
from app.services.model_router import ModelRouter


async def compare(args: argparse.Namespace) -> None:
    served = ModelRouter(get_settings()).models
    mapping = json.loads((ROOT / "scripts/comparison_classes.json").read_text(encoding="utf-8"))
    models = [MobileNetCandidate(str(args.checkpoint))]
    if args.crop == "manioc":
        models.append(served["cropnet_cassava"])
    else:
        models.extend([
            served["hf_resnet_plant_disease"], served["vit_crop_leaf_diseases"],
        ])
    results = {}
    for model in models:
        try:
            await model.load()
            result = await model.predict(str(args.image), {
                "normalized_crop": args.crop, "already_prepared": args.prepared,
            })
            value = result.model_dump()
            labels = mapping.get(model.model_key, {})
            value["comparison_labels"] = [
                {"raw_label": item.raw_label,
                 "canonical": item.raw_label if model.model_key == "mobilenet_v8_candidate"
                 else labels.get(item.raw_label)}
                for item in result.predictions
            ]
            results[model.model_key] = value
        except Exception as exc:
            results[model.model_key] = {"error": str(exc)}
    print(json.dumps(results, ensure_ascii=False, indent=2))
    if any("error" in result for result in results.values()):
        raise SystemExit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--image", type=Path, required=True)
    parser.add_argument("--crop", choices=("manioc", "maize"), required=True)
    parser.add_argument("--prepared", action="store_true", help="Image déjà préparée pour le benchmark")
    asyncio.run(compare(parser.parse_args()))


if __name__ == "__main__":
    main()
