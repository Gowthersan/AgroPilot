import { images } from "@/lib/assets";
import type { Crop } from "@/types";
import type { CropRead } from "@/types/crops/crop";

export function mapCropRead(crop: CropRead): Crop {
  const healthScore = clampScore(crop.health_score ?? 82);

  return {
    id: crop.id ?? crop.crop_id ?? crop.model_signal ?? crop.name ?? "crop",
    name: crop.local_name ?? crop.name ?? crop.model_signal ?? "Culture",
    variety: crop.variety ?? crop.scientific_name ?? "Variete non precisee",
    plot: crop.plot_name ?? "Parcelle principale",
    location: crop.location ?? "Localisation non precisee",
    soil: "Profil a renseigner",
    growthStage: "Suivi actif",
    healthScore,
    status: mapCropStatus(crop.status, healthScore),
    lastAnalysis: crop.last_analysis ?? "Pret pour diagnostic",
    imageUrl: crop.image_url ?? images.healthyLeaf,
    recommendations: crop.recommendations?.length ? crop.recommendations : ["Realiser un diagnostic photo regulier."],
    modelSignal: crop.model_signal,
    scientificName: crop.scientific_name,
    localName: crop.local_name,
  };
}

function mapCropStatus(status: string | undefined, score: number) {
  if (status === "healthy" || status === "watch" || status === "risk" || status === "critical") {
    return status;
  }

  if (score >= 80) {
    return "healthy";
  }

  if (score >= 60) {
    return "watch";
  }

  return score >= 35 ? "risk" : "critical";
}

function clampScore(score: number) {
  return Math.max(0, Math.min(100, Math.round(score)));
}
