import { apiRequest } from "@/lib/api-client";
import type {
  DiagnosisAnalyzeResponse,
  DiagnosisFeedbackPayload,
  PendingDiagnosisRequest,
} from "@/types/diagnosis/diagnosis";

export function analyzeDiagnosis(request: PendingDiagnosisRequest, signal?: AbortSignal) {
  const formData = new FormData();
  formData.append("file", {
    uri: request.image.uri,
    name: request.image.fileName,
    type: request.image.mimeType,
  } as unknown as Blob);
  formData.append("crop_id", request.cropId);
  appendOptional(formData, "location", request.location);
  appendOptional(formData, "plot_name", request.plotName);
  appendOptional(formData, "symptoms", request.symptoms);
  appendOptional(formData, "notes", request.notes);

  return apiRequest<DiagnosisAnalyzeResponse>("/diagnosis/analyze", {
    method: "POST",
    body: formData,
    signal,
  });
}

export function sendDiagnosisFeedback(
  diagnosisId: string,
  payload: DiagnosisFeedbackPayload,
  signal?: AbortSignal,
) {
  return apiRequest<{ status?: string; message?: string }>(`/diagnosis/${diagnosisId}/feedback`, {
    method: "POST",
    body: payload,
    signal,
  });
}

function appendOptional(formData: FormData, key: string, value?: string) {
  if (value?.trim()) {
    formData.append(key, value.trim());
  }
}
