import { Bot } from "lucide-react-native";
import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { colors, radii } from "@/lib/theme";

export function AssistantTypingIndicator() {
  return (
    <View style={styles.row}>
      <View style={styles.avatar}>
        <Bot color={colors.black} size={14} />
      </View>
      <View style={styles.bubble}>
        <AppText tone="muted" weight="medium" style={styles.text}>
          AgroPilot prépare une réponse contextualisée…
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
  avatar: {
    alignItems: "center",
    backgroundColor: colors.primary,
    borderRadius: 14,
    height: 28,
    justifyContent: "center",
    width: 28,
  },
  bubble: {
    backgroundColor: "rgba(248,250,245,0.1)",
    borderColor: "rgba(248,250,245,0.15)",
    borderCurve: "continuous",
    borderRadius: radii.lg,
    borderWidth: 1,
    paddingHorizontal: 13,
    paddingVertical: 11,
  },
  text: {
    fontSize: 11,
  },
});
