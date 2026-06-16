import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { colors, radii } from "@/lib/theme";
import type { AssistantMessage } from "@/types";

export function AIMessageBubble({ message }: { message: AssistantMessage }) {
  const fromUser = message.role === "user";

  return (
    <View style={[styles.row, fromUser && styles.rowRight]}>
      <View style={[styles.bubble, fromUser ? styles.userBubble : styles.assistantBubble]}>
        <AppText tone={fromUser ? "dark" : "light"} weight="medium" style={styles.text}>
          {message.content}
        </AppText>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: "row",
    marginBottom: 12,
  },
  rowRight: {
    justifyContent: "flex-end",
  },
  bubble: {
    borderRadius: radii.lg,
    maxWidth: "82%",
    padding: 14,
  },
  assistantBubble: {
    backgroundColor: "rgba(248,250,245,0.13)",
    borderWidth: 1,
    borderColor: "rgba(248,250,245,0.16)",
  },
  userBubble: {
    backgroundColor: colors.primary,
  },
  text: {
    lineHeight: 20,
  },
});
