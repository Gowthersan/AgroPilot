import { AlertTriangle, CheckCircle2, Clock3 } from "lucide-react-native";
import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { colors, radii } from "@/lib/theme";
import type { DiagnosisDecision } from "@/types/diagnosis/diagnosis";

export function DiagnosisDecisionCard({ decision }: { decision: DiagnosisDecision }) {
  const priority = decision.priority ?? "medium";
  const color = getPriorityColor(priority);

  return (
    <View style={styles.card}>
      <View style={[styles.icon, { backgroundColor: color }]}>
        {priority === "high" ? <AlertTriangle color={colors.black} size={18} /> : <CheckCircle2 color={colors.black} size={18} />}
      </View>
      <View style={styles.content}>
        <View style={styles.header}>
          <AppText tone="dark" weight="extraBold" style={styles.title}>
            {decision.title ?? decision.action ?? "Action recommandee"}
          </AppText>
          <AppText tone="dark" weight="bold" style={styles.priority}>
            {priority}
          </AppText>
        </View>
        {decision.description || decision.action ? (
          <AppText tone="dark" style={styles.description}>
            {decision.description ?? decision.action}
          </AppText>
        ) : null}
        {decision.timeframe ? (
          <View style={styles.time}>
            <Clock3 color={colors.deepGreen} size={14} />
            <AppText tone="dark" style={styles.timeText}>
              {decision.timeframe}
            </AppText>
          </View>
        ) : null}
      </View>
    </View>
  );
}

function getPriorityColor(priority: string) {
  if (priority === "high") {
    return colors.danger;
  }

  if (priority === "low") {
    return colors.primary;
  }

  return colors.warning;
}

const styles = StyleSheet.create({
  card: {
    alignItems: "flex-start",
    backgroundColor: "rgba(248,250,245,0.94)",
    borderRadius: radii.lg,
    flexDirection: "row",
    gap: 12,
    padding: 14,
  },
  icon: {
    alignItems: "center",
    borderRadius: 20,
    height: 38,
    justifyContent: "center",
    width: 38,
  },
  content: {
    flex: 1,
    gap: 8,
  },
  header: {
    alignItems: "center",
    flexDirection: "row",
    gap: 8,
  },
  title: {
    flex: 1,
    fontSize: 15,
  },
  priority: {
    fontSize: 11,
    textTransform: "uppercase",
  },
  description: {
    lineHeight: 20,
    opacity: 0.74,
  },
  time: {
    alignItems: "center",
    flexDirection: "row",
    gap: 6,
  },
  timeText: {
    fontSize: 12,
    opacity: 0.72,
  },
});
