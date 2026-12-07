from __future__ import annotations

import unittest

from app.inference.base import ModelUnavailableError
from app.inference.crop_conditioning import build_conditioned_predictions


class CropConditioningTests(unittest.TestCase):
    def test_keeps_original_probabilities_when_filtering_by_crop(self) -> None:
        result = build_conditioned_predictions(
            probabilities=[0.45, 0.30, 0.15, 0.10],
            id2label={
                0: "Pepper,_bell___Bacterial_spot",
                1: "Tomato___Early_blight",
                2: "Apple___Black_rot",
                3: "Tomato___healthy",
            },
            normalized_crop="tomate",
            crop_prefixes={"tomate": ("Tomato___",)},
        )

        self.assertEqual(
            [item.raw_label for item in result.predictions],
            ["Tomato___Early_blight", "Tomato___healthy"],
        )
        self.assertEqual(result.predictions[0].confidence, 0.30)
        self.assertEqual(result.raw_output["crop_probability_mass"], 0.40)
        self.assertEqual(
            result.raw_output["global_top_k"][0]["raw_label"],
            "Pepper,_bell___Bacterial_spot",
        )

    def test_shared_invalid_class_can_win_for_vit(self) -> None:
        result = build_conditioned_predictions(
            probabilities=[0.20, 0.65, 0.15],
            id2label={
                0: "Rice___Healthy",
                1: "Invalid",
                2: "Corn___Healthy",
            },
            normalized_crop="riz",
            crop_prefixes={"riz": ("Rice___",)},
            shared_labels=("Invalid",),
        )

        self.assertEqual(result.predictions[0].raw_label, "Invalid")
        self.assertEqual(result.predictions[0].confidence, 0.65)
        self.assertEqual(result.raw_output["crop_probability_mass"], 0.20)
        self.assertEqual(result.raw_output["shared_probability_mass"], 0.65)

    def test_falls_back_to_global_ranking_without_crop_filter(self) -> None:
        result = build_conditioned_predictions(
            probabilities=[0.25, 0.75],
            id2label={0: "Tomato___healthy", 1: "Apple___healthy"},
            normalized_crop=None,
            crop_prefixes={"tomate": ("Tomato___",)},
        )

        self.assertEqual(result.predictions[0].raw_label, "Apple___healthy")
        self.assertEqual(
            result.raw_output["selection_strategy"],
            "global_top_k_no_crop_filter",
        )

    def test_missing_configured_crop_classes_fail_closed(self) -> None:
        with self.assertRaises(ModelUnavailableError):
            build_conditioned_predictions(
                probabilities=[1.0],
                id2label={0: "Corn___Healthy"},
                normalized_crop="riz",
                crop_prefixes={"riz": ("Rice___",)},
            )


if __name__ == "__main__":
    unittest.main()
