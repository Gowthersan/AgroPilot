from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from app.core.observability import instrument_service


@dataclass(frozen=True)
class CropSignal:
    model_signal: str
    display_name: str
    aliases: list[str]
    primary_model: str
    supported_models: list[str]


@instrument_service
class CropSignalCatalog:
    fallback_model = "mock_plant_disease"

    def __init__(self) -> None:
        self.aliases = self._load_json("crop_aliases.json")
        self.supported_models = self._load_json("supported_models.json")
        self._signals = self._build_signals()

    def supported_signals(self) -> list[CropSignal]:
        return list(self._signals.values())

    def get_supported(self, crop: str | None) -> CropSignal | None:
        model_signal, _ = self.normalize(crop)
        if model_signal is None:
            return None
        return self._signals.get(model_signal)

    def normalize(self, crop: str | None) -> tuple[str | None, float]:
        if not crop:
            return None, 0.0
        value = crop.lower().strip()
        if not value:
            return None, 0.0
        exact = self._exact_signal(value)
        if exact is not None:
            return exact, 0.92
        partial = self._partial_signal(value)
        if partial is not None:
            return partial, 0.82
        return value, 0.55

    def display_name(self, model_signal: str | None) -> str | None:
        if model_signal is None:
            return None
        signal = self._signals.get(model_signal)
        if signal is None:
            return None
        return signal.display_name

    def _build_signals(self) -> dict[str, CropSignal]:
        supported_by_signal = self._supported_models_by_signal()
        return {
            model_signal: CropSignal(
                model_signal=model_signal,
                display_name=self._display_name(model_signal),
                aliases=self.aliases.get(model_signal, []),
                primary_model=models[0],
                supported_models=models,
            )
            for model_signal, models in supported_by_signal.items()
        }

    def _supported_models_by_signal(self) -> dict[str, list[str]]:
        supported_by_signal: dict[str, list[str]] = {}
        for model_key, config in self.supported_models.items():
            if model_key == self.fallback_model:
                continue
            for crop in config.get("supported_crops", []):
                model_signal = self._canonical_signal(str(crop))
                models = supported_by_signal.setdefault(model_signal, [])
                if model_key not in models:
                    models.append(model_key)
        return supported_by_signal

    def _canonical_signal(self, value: str) -> str:
        lowered = value.lower().strip()
        for model_signal, aliases in self.aliases.items():
            candidates = [model_signal, *aliases]
            if lowered in [candidate.lower() for candidate in candidates]:
                return model_signal
        return lowered

    def _exact_signal(self, value: str) -> str | None:
        for model_signal, aliases in self.aliases.items():
            candidates = [model_signal, *aliases]
            if value in [candidate.lower() for candidate in candidates]:
                return model_signal
        return None

    def _partial_signal(self, value: str) -> str | None:
        for model_signal, aliases in self.aliases.items():
            candidates = [model_signal, *aliases]
            if any(candidate.lower() in value for candidate in candidates):
                return model_signal
        return None

    def _display_name(self, model_signal: str) -> str:
        return model_signal[:1].upper() + model_signal[1:]

    def _load_json(self, filename: str) -> dict[str, Any]:
        path = Path(__file__).resolve().parents[1] / "data" / filename
        return json.loads(path.read_text(encoding="utf-8"))
