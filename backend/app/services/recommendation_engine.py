from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from app.core.observability import instrument_service
from app.models.diagnosis import DiagnosisStatus, Severity

MINIMUM_RELIABLE_CONFIDENCE = 0.45
UNKNOWN_LABEL_PARTS = ("invalid", "unknown", "unrecognized", "not_a_leaf")


@instrument_service
class RecommendationEngine:
    def __init__(self) -> None:
        self.disease_mapping = self._load_json("disease_mapping_fr.json")
        self.recommendations = self._load_json("recommendations_fr.json")
        self.severity_rules = self._load_json("severity_rules.json")

    def normalize_prediction(
        self,
        raw_label: str,
        confidence: float,
        *,
        is_fallback: bool = False,
    ) -> dict[str, Any]:
        if self._is_unreliable(raw_label, confidence, is_fallback):
            return self._unknown_prediction(raw_label)

        key = self._mapping_key(raw_label)
        mapped = self.disease_mapping.get(key, {})
        severity = mapped.get("severity") or self._severity_from_label(raw_label, confidence)
        return {
            "raw_label": raw_label,
            "display_name_fr": (
                mapped.get("display_name_fr") or self._humanize_label(raw_label)
            ),
            "severity": severity,
            "health_score": self._health_score(severity, confidence, raw_label),
            "status": self._status_from(severity, raw_label, confidence),
            "possible_causes": mapped.get("possible_causes", []),
            "observed_symptoms": mapped.get("observed_symptoms", []),
        }

    def build_local_advice(
        self,
        *,
        crop: str | None,
        raw_label: str,
        display_name_fr: str,
        confidence: float,
        severity: str,
        location: str | None,
        symptoms: list[str],
        notes: str | None,
        unreliable: bool = False,
    ) -> dict[str, Any]:
        if unreliable:
            return self._unknown_advice()

        key = self._mapping_key(raw_label)
        mapped = self.disease_mapping.get(key, {})
        recommendation_key = (
            mapped.get("recommendation_key") or self._recommendation_key(raw_label)
        )
        decisions = (
            self.recommendations.get(recommendation_key)
            or self.recommendations["generic_disease"]
        )
        return {
            "brief_diagnosis": self._brief_diagnosis(
                crop,
                raw_label,
                display_name_fr,
                confidence,
                severity,
            ),
            "observed_symptoms": (
                mapped.get("observed_symptoms")
                or symptoms
                or ["Symptômes visuels à confirmer par observation terrain"]
            ),
            "possible_causes": (
                mapped.get("possible_causes")
                or ["Maladie foliaire possible", "Stress agronomique ou environnemental"]
            ),
            "decisions": decisions,
            "farmer_message": (
                "Surveille la parcelle et confirme l'évolution des symptômes avant traitement."
            ),
            "warnings": self._advice_warnings(confidence, location, notes),
        }

    def _unknown_prediction(self, raw_label: str) -> dict[str, Any]:
        return {
            "raw_label": raw_label,
            "display_name_fr": "Image non reconnue pour un diagnostic fiable",
            "severity": Severity.unknown,
            "health_score": 0,
            "status": DiagnosisStatus.unknown,
            "possible_causes": [],
            "observed_symptoms": [],
        }

    def _unknown_advice(self) -> dict[str, Any]:
        return {
            "brief_diagnosis": (
                "Le modèle n'a pas reconnu une feuille exploitable avec assez de fiabilité. "
                "Aucun état de santé ne peut être conclu à partir de cette image."
            ),
            "observed_symptoms": [],
            "possible_causes": [
                "L'image ne montre peut-être pas une feuille de la culture sélectionnée",
                "La feuille est trop éloignée, floue, sombre ou partiellement visible",
            ],
            "decisions": [
                {
                    "priority": "high",
                    "action": (
                        "Reprendre une photo nette d'une feuille, en lumière naturelle, "
                        "avec la feuille au centre"
                    ),
                    "reason": "Une image végétale exploitable est nécessaire avant tout diagnostic.",
                }
            ],
            "farmer_message": "Aucun traitement ne doit être décidé sur cette analyse.",
            "warnings": [
                "Diagnostic non établi: image hors domaine ou confiance insuffisante.",
            ],
        }

    def _brief_diagnosis(
        self,
        crop: str | None,
        raw_label: str,
        display_name_fr: str,
        confidence: float,
        severity: str,
    ) -> str:
        if self._is_healthy(raw_label):
            return (
                "L'image ne montre pas de signe majeur évident. "
                f"Le résultat suggère un état sain, avec une confiance de {confidence:.0%}."
            )
        crop_text = crop or "la culture"
        return (
            f"Le modèle signale {display_name_fr.lower()} sur {crop_text}. "
            f"Le niveau de risque est {severity}, avec une confiance de {confidence:.0%}. "
            "Ce diagnostic reste indicatif et doit être confirmé sur le terrain."
        )

    def _advice_warnings(
        self,
        confidence: float,
        location: str | None,
        notes: str | None,
    ) -> list[str]:
        warnings = [
            "Diagnostic IA indicatif, à confirmer par observation terrain ou technicien agricole."
        ]
        if confidence < 0.65:
            warnings.append(
                "Confiance faible: reprends une photo nette de plusieurs feuilles "
                "avant une décision lourde."
            )
        if location:
            warnings.append(f"Tenir compte des conditions locales autour de {location}.")
        if notes:
            warnings.append("Les notes utilisateur ont été prises en compte dans la synthèse.")
        return warnings

    def _load_json(self, filename: str) -> dict[str, Any]:
        path = Path(__file__).resolve().parents[1] / "data" / filename
        return json.loads(path.read_text(encoding="utf-8"))

    def _mapping_key(self, raw_label: str) -> str:
        lowered = raw_label.lower().replace("(maize)", "")
        return re.sub(r"[^a-z0-9à-ÿ]+", "_", lowered).strip("_")

    def _recommendation_key(self, raw_label: str) -> str:
        lowered = raw_label.lower()
        if self._is_healthy(raw_label):
            return "healthy"
        if "cassava" in lowered or "manioc" in lowered:
            return "cassava_disease"
        if "rust" in lowered or "rouille" in lowered:
            return "rust"
        if "blight" in lowered or "mildiou" in lowered:
            return "blight"
        return "generic_disease"

    def _severity_from_label(self, raw_label: str, confidence: float) -> str:
        if self._is_healthy(raw_label):
            return Severity.none
        if confidence >= 0.85:
            return Severity.high
        if confidence >= 0.65:
            return Severity.moderate
        return Severity.low

    def _health_score(self, severity: str, confidence: float, raw_label: str) -> int:
        if self._is_healthy(raw_label):
            return max(82, int(92 * confidence))
        base = self.severity_rules.get(severity, 55)
        return max(5, min(100, int(base + (1 - confidence) * 12)))

    def _status_from(self, severity: str, raw_label: str, confidence: float) -> str:
        if self._is_healthy(raw_label):
            return DiagnosisStatus.healthy
        if severity in {Severity.high, Severity.critical} and confidence >= 0.7:
            return DiagnosisStatus.sick
        return DiagnosisStatus.warning

    def _is_unreliable(
        self,
        raw_label: str,
        confidence: float,
        is_fallback: bool,
    ) -> bool:
        lowered = raw_label.lower()
        return (
            is_fallback
            or confidence < MINIMUM_RELIABLE_CONFIDENCE
            or any(part in lowered for part in UNKNOWN_LABEL_PARTS)
        )

    def _is_healthy(self, raw_label: str) -> bool:
        lowered = raw_label.lower()
        return "healthy" in lowered or "sain" in lowered

    def _humanize_label(self, raw_label: str) -> str:
        return (
            raw_label.replace("___", " ")
            .replace("_", " ")
            .replace("-", " ")
            .strip()
            .title()
        )
