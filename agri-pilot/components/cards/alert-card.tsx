import { AlertTriangle } from "lucide-react-native";
import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { GlassCard } from "@/components/cards/glass-card";
import { colors } from "@/lib/theme";

type AlertCardProps = {
  title: string;
  description: string;
  tone?: "warning" | "danger" | "green";
};

export function AlertCard({ title, description, tone = "warning" }: AlertCardProps) {
  const iconColor = tone === "danger" ? colors.danger : tone === "green" ? colors.primary : colors.warning;

  return (
    <GlassCard style={styles.card} intensity={18}>
      <View style={styles.row}>
        <View style={[styles.icon, { borderColor: iconColor }]}>
          <AlertTriangle color={iconColor} size={18} />
        </View>
        <View style={styles.content}>
          <AppText weight="bold">{title}</AppText>
          <AppText tone="muted" style={styles.description}>
            {description}
          </AppText>
        </View>
      </View>
    </GlassCard>
  );
}

const styles = StyleSheet.create({
  card: {
    marginBottom: 10,
  },
  row: {
    flexDirection: "row",
    gap: 12,
  },
  icon: {
    alignItems: "center",
    borderRadius: 16,
    borderWidth: 1,
    height: 36,
    justifyContent: "center",
    width: 36,
  },
  content: {
    flex: 1,
    gap: 4,
  },
  description: {
    fontSize: 12,
    lineHeight: 18,
  },
});
