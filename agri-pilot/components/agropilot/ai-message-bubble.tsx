import { Bot } from "lucide-react-native";
import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { colors, radii } from "@/lib/theme";
import type { AssistantMessage } from "@/types";

export function AIMessageBubble({ message }: { message: AssistantMessage }) {
  const fromUser = message.role === "user";

  return (
    <View style={[styles.row, fromUser && styles.rowRight]}>
      {!fromUser ? (
        <View style={styles.avatar}>
          <Bot color={colors.black} size={14} />
        </View>
      ) : null}
      <View style={[styles.bubble, fromUser ? styles.userBubble : styles.assistantBubble]}>
        <AppText
          selectable
          tone={fromUser ? "dark" : "light"}
          weight="medium"
          style={styles.text}
        >
          {message.content}
        </AppText>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    alignItems: "flex-end",
    flexDirection: "row",
    gap: 8,
  },
  rowRight: {
    justifyContent: "flex-end",
  },
  bubble: {
    borderCurve: "continuous",
    borderRadius: radii.lg,
    maxWidth: "86%",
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
    fontSize: 13,
    lineHeight: 20,
  },
  avatar: {
    alignItems: "center",
    backgroundColor: colors.primary,
    borderRadius: 14,
    height: 28,
    justifyContent: "center",
    width: 28,
  },
});
