import { useQuery } from "@tanstack/react-query";
import { createModelDefaultCrops, getCrops } from "@/api/crops/crops-api";
import { ApiError } from "@/lib/api-error";
import { mapCropRead } from "@/model/crops/map-crop";
import { useAppStore } from "@/store/use-app-store";

export async function fetchAndStoreCrops(signal?: AbortSignal) {
  const crops = (await getCrops(signal)).map(mapCropRead);
  useAppStore.getState().setCrops(crops);
  return crops;
}

export async function initializeSessionCrops(signal?: AbortSignal) {
  try {
    await createModelDefaultCrops(signal);
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) {
      throw error;
    }
  }

  return fetchAndStoreCrops(signal);
}

export function useCropsQuery() {
  const storedCrops = useAppStore((state) => state.crops);

  return useQuery({
    queryKey: ["crops"],
    queryFn: ({ signal }) => fetchAndStoreCrops(signal),
    initialData: storedCrops.length ? storedCrops : undefined,
  });
}
