import { Bot, Mic, Paperclip, Send } from "lucide-react-native";
import { useState } from "react";
import { Pressable, ScrollView, StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { AIMessageBubble } from "@/components/agropilot/ai-message-bubble";
import { GlassCard } from "@/components/cards/glass-card";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { TextField } from "@/components/ui/text-field";
import { sendAssistantMessage } from "@/lib/api";
import { colors, radii } from "@/lib/theme";
import { useAppStore } from "@/store/use-app-store";

const suggestions = [
  "Pourquoi mes feuilles jaunissent ?",
  "Que faire avant une forte pluie ?",
  "Comment suivre une parcelle de manioc ?",
  "Explique ce diagnostic simplement.",
];

export function AssistantScreen() {
  const [input, setInput] = useState("");
  const messages = useAppStore((state) => state.assistantMessages);
  const addAssistantMessage = useAppStore((state) => state.addAssistantMessage);

  async function submitMessage(content: string) {
    if (!content.trim()) return;
    addAssistantMessage({ id: `user-${Date.now()}`, role: "user", content });
    setInput("");
    const reply = await sendAssistantMessage(content);
    addAssistantMessage(reply);
  }

  return (
    <AgroGradientBackground>
      <View style={styles.container}>
        <View style={styles.header}>
          <View style={styles.botIcon}>
            <Bot color={colors.black} size={26} />
          </View>
          <View style={styles.headerText}>
            <AppText weight="extraBold" style={styles.title}>
              Assistant IA AgroPilot
            </AppText>
            <AppText tone="muted" style={styles.subtitle}>
              Conseils simples, terrain et prets a brancher a une API IA.
            </AppText>
          </View>
        </View>

        <ScrollView contentContainerStyle={styles.messages} showsVerticalScrollIndicator={false}>
          <GlassCard style={styles.suggestions}>
            <AppText weight="bold">Questions rapides</AppText>
            <View style={styles.suggestionList}>
              {suggestions.map((suggestion) => (
                <Pressable key={suggestion} onPress={() => submitMessage(suggestion)} style={styles.suggestion}>
                  <AppText weight="bold" style={styles.suggestionText}>
                    {suggestion}
                  </AppText>
                </Pressable>
              ))}
            </View>
          </GlassCard>
          {messages.map((message) => (
            <AIMessageBubble key={message.id} message={message} />
          ))}
        </ScrollView>

        <View style={styles.inputBar}>
          <Pressable accessibilityRole="button" accessibilityLabel="Joindre une photo" style={styles.iconButton}>
            <Paperclip color={colors.cream} size={20} />
          </Pressable>
          <TextField value={input} onChangeText={setInput} placeholder="Votre question terrain..." style={styles.input} />
          <Pressable accessibilityRole="button" accessibilityLabel="Micro" style={styles.iconButton}>
            <Mic color={colors.cream} size={20} />
          </Pressable>
          <Pressable accessibilityRole="button" accessibilityLabel="Envoyer" onPress={() => submitMessage(input)} style={styles.sendButton}>
            <Send color={colors.black} size={20} />
          </Pressable>
        </View>
      </View>
    </AgroGradientBackground>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    padding: 18,
    paddingBottom: 110,
  },
  header: {
    alignItems: "center",
    flexDirection: "row",
    gap: 12,
    marginBottom: 18,
  },
  botIcon: {
    alignItems: "center",
    backgroundColor: colors.primary,
    borderRadius: 24,
    height: 52,
    justifyContent: "center",
    width: 52,
  },
  headerText: {
    flex: 1,
    gap: 4,
  },
  title: {
    fontSize: 26,
  },
  subtitle: {
    lineHeight: 20,
  },
  messages: {
    paddingBottom: 18,
  },
  suggestions: {
    marginBottom: 16,
  },
  suggestionList: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 8,
    marginTop: 12,
  },
  suggestion: {
    backgroundColor: "rgba(152,204,107,0.16)",
    borderRadius: radii.pill,
    paddingHorizontal: 12,
    paddingVertical: 9,
  },
  suggestionText: {
    fontSize: 12,
  },
  inputBar: {
    alignItems: "center",
    bottom: 22,
    flexDirection: "row",
    gap: 8,
    left: 14,
    position: "absolute",
    right: 14,
  },
  input: {
    minWidth: 0,
  },
  iconButton: {
    alignItems: "center",
    backgroundColor: "rgba(248,250,245,0.12)",
    borderRadius: 22,
    height: 44,
    justifyContent: "center",
    width: 44,
  },
  sendButton: {
    alignItems: "center",
    backgroundColor: colors.primary,
    borderRadius: 22,
    height: 44,
    justifyContent: "center",
    width: 44,
  },
});
