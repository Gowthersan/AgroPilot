export type DiagnosisDecisionPriority = "high" | "medium" | "low" | string;

export type DiagnosisDecision = {
  title?: string;
  action?: string;
  description?: string;
  priority?: DiagnosisDecisionPriority;
  timeframe?: string;
};

export type DiagnosisPrediction = {
  display_name_fr?: string;
  confidence?: number;
  severity?: string;
  health_score?: number;
  status?: string;
  selected_model?: string;
  model?: string;
};

export type DiagnosisAnalysis = {
  brief_diagnosis?: string;
  observed_symptoms?: string[];
  possible_causes?: string[];
};

export type DiagnosisModel = {
  selected_model: string;
  model_path: string;
  model_type: string;
  supported_crop: boolean;
  is_fallback: boolean;
  router_reason: string;
  predictions?: Array<{
    raw_label: string;
    display_name_fr?: string;
    confidence: number;
    rank: number;
  }>;
  raw_output?: Record<string, unknown>;
};

export type DiagnosisAdvisor = {
  source: "nvidia" | "local" | string;
  model?: string;
  used_fallback: boolean;
  fallback_reason?: string;
};

export type DiagnosisFeedbackInfo = {
  validation_endpoint?: string;
};

export type DiagnosisAnalyzeResponse = {
  id?: string;
  diagnosis_id?: string;
  crop?: {
    input?: string;
    normalized?: string;
    confidence?: number;
  };
  model: DiagnosisModel;
  advisor: DiagnosisAdvisor;
  prediction: DiagnosisPrediction;
  analysis: DiagnosisAnalysis;
  decisions?: DiagnosisDecision[];
  warnings?: string[];
  feedback?: DiagnosisFeedbackInfo;
};

export type LocalDiagnosisImage = {
  uri: string;
  fileName: string;
  mimeType: string;
};

export type PendingDiagnosisRequest = {
  image: LocalDiagnosisImage;
  cropId: string;
  cropName: string;
  location?: string;
  plotName?: string;
  symptoms?: string;
  notes?: string;
  selectedModel?: string;
};

export type DiagnosisAnalysisResult = DiagnosisAnalyzeResponse & {
  id: string;
  imageUri: string;
  cropId: string;
  cropName: string;
  createdAt: string;
};

export type DiagnosisFeedbackPayload = {
  validation: "confirmed" | "rejected" | "corrected";
  corrected_crop?: string;
  corrected_disease?: string;
  comment?: string;
  useful_decisions?: string[];
};
