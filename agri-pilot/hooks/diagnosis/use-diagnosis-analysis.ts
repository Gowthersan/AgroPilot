import { analyzeDiagnosis } from "@/api/diagnosis/diagnosis-api";
import { logDiagnosisSummary } from "@/lib/api-logger";
import { mapDiagnosisResult } from "@/model/diagnosis/map-diagnosis";
import { useAppStore } from "@/store/use-app-store";
import type { PendingDiagnosisRequest } from "@/types/diagnosis/diagnosis";

export async function runDiagnosisAnalysis(request: PendingDiagnosisRequest, signal?: AbortSignal) {
  const response = await analyzeDiagnosis(request, signal);
  const result = mapDiagnosisResult(response, request);
  const selectedModel = response.model.selected_model;
  const severity = response.prediction.severity ?? "unknown";

  logDiagnosisSummary(
    request.cropId,
    selectedModel,
    severity,
    response.advisor.source,
  );
  useAppStore.getState().setLatestDiagnosis(result);
  useAppStore.getState().clearPendingDiagnosis();

  return result;
}
