import { CheckCircle2 } from "lucide-react-native";
import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { colors } from "@/lib/theme";

export function RecommendationCard({ text }: { text: string }) {
  return (
    <View style={styles.card}>
      <CheckCircle2 color={colors.primary} size={18} />
      <AppText tone="dark" weight="medium" style={styles.text}>
        {text}
      </AppText>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    alignItems: "center",
    backgroundColor: "rgba(248,250,245,0.92)",
    borderRadius: 18,
    flexDirection: "row",
    gap: 10,
    padding: 14,
  },
  text: {
    flex: 1,
    lineHeight: 20,
  },
});
