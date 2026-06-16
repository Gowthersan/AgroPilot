from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.models.diagnosis import DiagnosisStatus, Severity


class RecommendationEngine:
    def __init__(self) -> None:
        self.disease_mapping = self._load_json("disease_mapping_fr.json")
        self.recommendations = self._load_json("recommendations_fr.json")
        self.severity_rules = self._load_json("severity_rules.json")

    def normalize_prediction(self, raw_label: str, confidence: float) -> dict[str, Any]:
        key = self._mapping_key(raw_label)
        mapped = self.disease_mapping.get(key, {})
        display_name = mapped.get("display_name_fr") or self._humanize_label(raw_label)
        severity = mapped.get("severity") or self._severity_from_label(raw_label, confidence)
        health_score = self._health_score(severity, confidence, raw_label)
        status_value = self._status_from(severity, raw_label, confidence)
        return {
            "raw_label": raw_label,
            "display_name_fr": display_name,
            "severity": severity,
            "health_score": health_score,
            "status": status_value,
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
    ) -> dict[str, Any]:
        key = self._mapping_key(raw_label)
        mapped = self.disease_mapping.get(key, {})
        recommendation_key = mapped.get("recommendation_key") or self._recommendation_key(raw_label)
        decisions = self.recommendations.get(recommendation_key) or self.recommendations["generic_disease"]

        if self._is_healthy(raw_label):
            brief = (
                f"L'image ne montre pas de signe majeur évident. Le résultat suggère un état sain, "
                f"avec une confiance de {confidence:.0%}."
            )
        else:
            crop_text = crop or "la culture"
            brief = (
                f"Le modèle signale {display_name_fr.lower()} sur {crop_text}. "
                f"Le niveau de risque est {severity}, avec une confiance de {confidence:.0%}. "
                "Ce diagnostic reste indicatif et doit être confirmé sur le terrain."
            )

        observed = mapped.get("observed_symptoms") or symptoms or ["Symptômes visuels à confirmer par observation terrain"]
        causes = mapped.get("possible_causes") or ["Maladie foliaire possible", "Stress agronomique ou environnemental"]
        warnings = [
            "Diagnostic IA indicatif, à confirmer par observation terrain ou technicien agricole.",
        ]
        if confidence < 0.65:
            warnings.append("Confiance faible: reprends une photo nette de plusieurs feuilles avant décision lourde.")
        if location:
            warnings.append(f"Tenir compte des conditions locales autour de {location}.")
        if notes:
            warnings.append("Les notes utilisateur ont été prises en compte dans la synthèse.")

        return {
            "brief_diagnosis": brief,
            "observed_symptoms": observed,
            "possible_causes": causes,
            "decisions": decisions,
            "farmer_message": "Surveille la parcelle et confirme l'évolution des symptômes avant traitement.",
            "warnings": warnings,
        }

    def _load_json(self, filename: str) -> dict[str, Any]:
        path = Path(__file__).resolve().parents[1] / "data" / filename
        return json.loads(path.read_text(encoding="utf-8"))

    def _mapping_key(self, raw_label: str) -> str:
        return raw_label.lower().replace("___", "_").replace(" ", "_").replace("-", "_")

    def _recommendation_key(self, raw_label: str) -> str:
        lowered = raw_label.lower()
        if "healthy" in lowered or "sain" in lowered:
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

    def _is_healthy(self, raw_label: str) -> bool:
        return "healthy" in raw_label.lower() or "sain" in raw_label.lower()

    def _humanize_label(self, raw_label: str) -> str:
        return raw_label.replace("___", " ").replace("_", " ").replace("-", " ").strip().title()
