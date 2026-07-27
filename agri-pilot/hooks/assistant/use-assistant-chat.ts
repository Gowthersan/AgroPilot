import { useMutation } from "@tanstack/react-query";
import { sendAssistantChat } from "@/api/assistant/assistant-api";
import { useAppStore } from "@/store/use-app-store";
import type { AssistantMessage } from "@/types/assistant/assistant";

export function useAssistantChat() {
  const crops = useAppStore((state) => state.crops);
  const latestDiagnosis = useAppStore((state) => state.latestDiagnosis);

  return useMutation({
    mutationFn: (messages: AssistantMessage[]) =>
      sendAssistantChat({
        messages: messages.slice(-10).map(({ role, content }) => ({ role, content })),
        context: {
          crop_names: crops.map((crop) => crop.name),
          latest_diagnosis: latestDiagnosis
            ? {
                crop: latestDiagnosis.cropName,
                label: latestDiagnosis.prediction.display_name_fr,
                confidence: latestDiagnosis.prediction.confidence,
                status: latestDiagnosis.prediction.status,
                summary: latestDiagnosis.analysis.brief_diagnosis,
              }
            : undefined,
        },
      }),
  });
}
