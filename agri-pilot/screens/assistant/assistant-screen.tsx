import { useCallback, useRef, useState } from "react";
import {
  KeyboardAvoidingView,
  ScrollView,
  StyleSheet,
  useWindowDimensions,
  View,
} from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { AIMessageBubble } from "@/components/agropilot/ai-message-bubble";
import { AssistantComposer } from "@/components/assistant/assistant-composer";
import { AssistantHeader } from "@/components/assistant/assistant-header";
import { AssistantQuickPrompts } from "@/components/assistant/assistant-quick-prompts";
import { AssistantTypingIndicator } from "@/components/assistant/assistant-typing-indicator";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { useAssistantChat } from "@/hooks/assistant/use-assistant-chat";
import { useKeyboardVisible } from "@/hooks/assistant/use-keyboard-visible";
import { getApiErrorCopy } from "@/lib/api-error";
import { useAppStore } from "@/store/use-app-store";
import type { AssistantMessage } from "@/types/assistant/assistant";

export function AssistantScreen() {
  const { width } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const keyboardVisible = useKeyboardVisible();
  const scrollRef = useRef<ScrollView>(null);
  const [input, setInput] = useState("");
  const messages = useAppStore((state) => state.assistantMessages);
  const addMessage = useAppStore((state) => state.addAssistantMessage);
  const chat = useAssistantChat();
  const contentWidth = Math.min(width - 32, 760);
  const composerBottom = keyboardVisible ? Math.max(insets.bottom, 8) : 104;

  const submitMessage = useCallback(
    async (content: string) => {
      const prompt = content.trim();
      if (!prompt || chat.isPending) return;

      const userMessage: AssistantMessage = {
        id: `user-${Date.now()}`,
        role: "user",
        content: prompt,
      };
      addMessage(userMessage);
      setInput("");

      try {
        const response = await chat.mutateAsync([...messages, userMessage]);
        addMessage(response.message);
      } catch {
        setInput(prompt);
      }
    },
    [addMessage, chat, messages],
  );

  const errorCopy = chat.error ? getApiErrorCopy(chat.error, "assistant") : undefined;

  return (
    <AgroGradientBackground safe={false}>
      <KeyboardAvoidingView
        behavior={process.env.EXPO_OS === "ios" ? "padding" : "height"}
        style={styles.keyboardView}
      >
        <View style={[styles.container, { paddingTop: insets.top + 12 }]}>
          <View style={[styles.centered, { width: contentWidth }]}>
            <AssistantHeader connected={!chat.error} />
          </View>

          <ScrollView
            ref={scrollRef}
            contentContainerStyle={[styles.messages, { width: contentWidth }]}
            contentInsetAdjustmentBehavior="automatic"
            keyboardDismissMode={process.env.EXPO_OS === "ios" ? "interactive" : "on-drag"}
            keyboardShouldPersistTaps="handled"
            onContentSizeChange={() => scrollRef.current?.scrollToEnd({ animated: true })}
            showsVerticalScrollIndicator={false}
            style={styles.scroll}
          >
            <AssistantQuickPrompts disabled={chat.isPending} onSelect={submitMessage} />
            <View style={styles.conversation}>
              {messages.map((message) => (
                <AIMessageBubble key={message.id} message={message} />
              ))}
              {chat.isPending ? <AssistantTypingIndicator /> : null}
              {errorCopy ? (
                <AIMessageBubble
                  message={{
                    id: "assistant-error",
                    role: "assistant",
                    content: `${errorCopy.message} Touchez une question rapide ou renvoyez votre message.`,
                  }}
                />
              ) : null}
            </View>
          </ScrollView>

          <View
            style={[
              styles.composerContainer,
              { marginBottom: composerBottom, width: contentWidth },
            ]}
          >
            <AssistantComposer
              disabled={chat.isPending}
              onChangeText={setInput}
              onSend={() => submitMessage(input)}
              value={input}
            />
          </View>
        </View>
      </KeyboardAvoidingView>
    </AgroGradientBackground>
  );
}

const styles = StyleSheet.create({
  keyboardView: {
    flex: 1,
  },
  container: {
    flex: 1,
    gap: 12,
  },
  centered: {
    alignSelf: "center",
  },
  scroll: {
    flex: 1,
  },
  messages: {
    alignSelf: "center",
    flexGrow: 1,
    gap: 16,
    paddingBottom: 14,
  },
  conversation: {
    gap: 12,
  },
  composerContainer: {
    alignSelf: "center",
    gap: 8,
    paddingTop: 4,
  },
});
