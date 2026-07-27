import { apiRequest } from "@/lib/api-client";
import type {
  AssistantChatPayload,
  AssistantChatResponse,
} from "@/types/assistant/assistant";

export function sendAssistantChat(
  payload: AssistantChatPayload,
  signal?: AbortSignal,
) {
  return apiRequest<AssistantChatResponse>("/assistant/chat", {
    method: "POST",
    body: payload,
    signal,
  });
}
