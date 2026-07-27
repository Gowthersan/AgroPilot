from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from app.inference.base import PredictionItem


@dataclass(frozen=True)
class ConditionedPredictionResult:
    predictions: list[PredictionItem]
    raw_output: dict[str, Any]
    warnings: list[str]


def build_conditioned_predictions(
    *,
    probabilities: Sequence[float],
    id2label: Mapping[int | str, str],
    normalized_crop: str | None,
    crop_prefixes: Mapping[str, tuple[str, ...]],
    shared_labels: tuple[str, ...] = (),
    top_k: int = 3,
    global_top_k: int = 5,
) -> ConditionedPredictionResult:
    ranked = sorted(
        (
            {
                "class_index": index,
                "raw_label": _label_for_index(id2label, index),
                "confidence": float(probability),
            }
            for index, probability in enumerate(probabilities)
        ),
        key=lambda item: item["confidence"],
        reverse=True,
    )
    for global_rank, item in enumerate(ranked, start=1):
        item["global_rank"] = global_rank

    crop_key = (normalized_crop or "").lower().strip()
    prefixes = crop_prefixes.get(crop_key, ())
    crop_ranked = [
        item
        for item in ranked
        if prefixes and str(item["raw_label"]).startswith(prefixes)
    ]
    shared_ranked = [
        item for item in ranked if str(item["raw_label"]) in shared_labels
    ]

    if crop_ranked:
        candidates = sorted(
            [*crop_ranked, *shared_ranked],
            key=lambda item: item["confidence"],
            reverse=True,
        )
        selection_strategy = "crop_conditioned_original_probabilities"
    else:
        candidates = ranked
        selection_strategy = (
            "global_top_k_no_matching_crop_classes"
            if prefixes
            else "global_top_k_no_crop_filter"
        )

    selected = candidates[: min(top_k, len(candidates))]
    predictions = [
        PredictionItem(
            raw_label=str(item["raw_label"]),
            confidence=round(float(item["confidence"]), 6),
            rank=rank,
        )
        for rank, item in enumerate(selected, start=1)
    ]

    crop_probability_mass = sum(float(item["confidence"]) for item in crop_ranked)
    shared_probability_mass = sum(float(item["confidence"]) for item in shared_ranked)
    warnings: list[str] = []
    if prefixes and crop_ranked and crop_probability_mass < 0.5:
        warnings.append(
            "La probabilite cumulee des classes de la culture cible est faible "
            f"({crop_probability_mass:.1%}). L'image est probablement hors du domaine "
            "du modele, qui attend principalement une photo de feuille."
        )
    if prefixes and not crop_ranked:
        warnings.append(
            "Le modele ne contient aucune classe correspondant a la culture cible; "
            "le classement global a ete conserve."
        )

    return ConditionedPredictionResult(
        predictions=predictions,
        raw_output={
            "selection_strategy": selection_strategy,
            "selected_crop": normalized_crop,
            "matched_label_prefixes": list(prefixes),
            "crop_probability_mass": round(crop_probability_mass, 6),
            "shared_probability_mass": round(shared_probability_mass, 6),
            "selected_top_k": _serialize_ranked(selected),
            "crop_filtered_top_k": _serialize_ranked(crop_ranked[:global_top_k]),
            "global_top_k": _serialize_ranked(ranked[:global_top_k]),
            "all_probabilities": _serialize_ranked(ranked),
        },
        warnings=warnings,
    )


def _label_for_index(id2label: Mapping[int | str, str], index: int) -> str:
    return str(id2label.get(index, id2label.get(str(index), str(index))))


def _serialize_ranked(items: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "class_index": int(item["class_index"]),
            "raw_label": str(item["raw_label"]),
            "confidence": round(float(item["confidence"]), 6),
            "global_rank": int(item["global_rank"]),
        }
        for item in items
    ]
