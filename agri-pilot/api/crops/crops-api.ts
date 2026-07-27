import { apiRequest } from "@/lib/api-client";
import type { CropPayload, CropRead, CropSignalResponse, ListResponse } from "@/types/crops/crop";

export async function getCropSignals(signal?: AbortSignal) {
  return apiRequest<CropSignalResponse>("/crops/signals", { auth: false, signal });
}

export async function createModelDefaultCrops(signal?: AbortSignal) {
  const response = await apiRequest<ListResponse<CropRead> | CropRead[]>("/crops/model-defaults", {
    method: "POST",
    signal,
  });

  return normalizeList(response);
}

export async function getCrops(signal?: AbortSignal) {
  const response = await apiRequest<ListResponse<CropRead> | CropRead[]>("/crops", { signal });
  return normalizeList(response);
}

export function createCrop(payload: CropPayload, signal?: AbortSignal) {
  return apiRequest<CropRead>("/crops", {
    method: "POST",
    body: payload,
    signal,
  });
}

export function updateCrop(cropId: string, payload: CropPayload, signal?: AbortSignal) {
  return apiRequest<CropRead>(`/crops/${cropId}`, {
    method: "PATCH",
    body: payload,
    signal,
  });
}

function normalizeList<T>(response: ListResponse<T> | T[]) {
  return Array.isArray(response) ? response : response.items;
}
