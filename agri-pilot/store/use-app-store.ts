import { create } from "zustand";
import { assistantSeedMessages, crops, sickDiagnosis } from "@/lib/mock-data";
import type { AssistantMessage, Crop, DiagnosisResult } from "@/types";

type AppState = {
  userName: string;
  crops: Crop[];
  latestDiagnosis: DiagnosisResult;
  assistantMessages: AssistantMessage[];
  setLatestDiagnosis: (diagnosis: DiagnosisResult) => void;
  addAssistantMessage: (message: AssistantMessage) => void;
  addCrop: (crop: Crop) => void;
};

export const useAppStore = create<AppState>((set) => ({
  userName: "Morel",
  crops,
  latestDiagnosis: sickDiagnosis,
  assistantMessages: assistantSeedMessages,
  setLatestDiagnosis: (diagnosis) => set({ latestDiagnosis: diagnosis }),
  addAssistantMessage: (message) =>
    set((state) => ({ assistantMessages: [...state.assistantMessages, message] })),
  addCrop: (crop) => set((state) => ({ crops: [crop, ...state.crops] })),
}));
