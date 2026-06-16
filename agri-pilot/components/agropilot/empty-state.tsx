import { Sprout } from "lucide-react-native";
import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { colors, radii } from "@/lib/theme";

export function EmptyState({ title, description }: { title: string; description: string }) {
  return (
    <View style={styles.card}>
      <Sprout color={colors.primary} size={28} />
      <AppText tone="dark" weight="bold" style={styles.title}>
        {title}
      </AppText>
      <AppText tone="dark" style={styles.description}>
        {description}
      </AppText>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    alignItems: "center",
    backgroundColor: "rgba(248,250,245,0.92)",
    borderRadius: radii.lg,
    gap: 8,
    padding: 22,
  },
  title: {
    fontSize: 18,
  },
  description: {
    lineHeight: 20,
    opacity: 0.62,
    textAlign: "center",
  },
});
