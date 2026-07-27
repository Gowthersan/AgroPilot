export type AssistantMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
};

export type AssistantDiagnosisContext = {
  crop?: string;
  label?: string;
  confidence?: number;
  status?: string;
  summary?: string;
};

export type AssistantChatPayload = {
  messages: Array<Pick<AssistantMessage, "role" | "content">>;
  context: {
    crop_names: string[];
    latest_diagnosis?: AssistantDiagnosisContext;
  };
};

export type AssistantChatResponse = {
  status: string;
  message: AssistantMessage;
  advisor: {
    source: "nvidia";
    model: string;
  };
};
