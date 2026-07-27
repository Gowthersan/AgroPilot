import { create } from "zustand";
import { assistantSeedMessages } from "@/lib/mock-data";
import type { AssistantMessage, Crop } from "@/types";
import type { AuthUser } from "@/types/auth/auth";
import type { DiagnosisAnalysisResult, PendingDiagnosisRequest } from "@/types/diagnosis/diagnosis";

type AppState = {
  user?: AuthUser;
  userName: string;
  crops: Crop[];
  latestDiagnosis?: DiagnosisAnalysisResult;
  pendingDiagnosis?: PendingDiagnosisRequest;
  assistantMessages: AssistantMessage[];
  setSession: (user: AuthUser) => void;
  clearSession: () => void;
  setCrops: (crops: Crop[]) => void;
  setPendingDiagnosis: (diagnosis: PendingDiagnosisRequest) => void;
  clearPendingDiagnosis: () => void;
  setLatestDiagnosis: (diagnosis: DiagnosisAnalysisResult) => void;
  addAssistantMessage: (message: AssistantMessage) => void;
  addCrop: (crop: Crop) => void;
};

export const useAppStore = create<AppState>((set) => ({
  userName: "Producteur",
  crops: [],
  assistantMessages: assistantSeedMessages,
  setSession: (user) => set({ user, userName: user.full_name || user.email }),
  clearSession: () =>
    set({
      crops: [],
      latestDiagnosis: undefined,
      pendingDiagnosis: undefined,
      user: undefined,
      userName: "Producteur",
    }),
  setCrops: (crops) => set({ crops }),
  setPendingDiagnosis: (diagnosis) => set({ pendingDiagnosis: diagnosis }),
  clearPendingDiagnosis: () => set({ pendingDiagnosis: undefined }),
  setLatestDiagnosis: (diagnosis) => set({ latestDiagnosis: diagnosis }),
  addAssistantMessage: (message) =>
    set((state) => ({ assistantMessages: [...state.assistantMessages, message] })),
  addCrop: (crop) => set((state) => ({ crops: [crop, ...state.crops] })),
}));
