import { useMutation } from "@tanstack/react-query";
import { sendDiagnosisFeedback } from "@/api/diagnosis/diagnosis-api";
import type { DiagnosisFeedbackPayload } from "@/types/diagnosis/diagnosis";

export function useDiagnosisFeedback(diagnosisId: string) {
  return useMutation({
    mutationFn: (payload: DiagnosisFeedbackPayload) => sendDiagnosisFeedback(diagnosisId, payload),
  });
}
