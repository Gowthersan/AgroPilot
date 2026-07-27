import type {
  DiagnosisAnalysisResult,
  DiagnosisAnalyzeResponse,
  PendingDiagnosisRequest,
} from "@/types/diagnosis/diagnosis";

export function mapDiagnosisResult(
  response: DiagnosisAnalyzeResponse,
  request: PendingDiagnosisRequest,
): DiagnosisAnalysisResult {
  return {
    ...response,
    id: response.diagnosis_id ?? response.id ?? Date.now().toString(),
    cropId: request.cropId,
    cropName: request.cropName,
    imageUri: request.image.uri,
    createdAt: new Date().toISOString(),
    decisions: response.decisions ?? [],
    warnings: response.warnings ?? [],
  };
}
