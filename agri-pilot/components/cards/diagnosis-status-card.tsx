import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { GlassCard } from "@/components/cards/glass-card";
import { HealthScoreGauge } from "@/components/charts/health-score-gauge";
import { Badge } from "@/components/ui/badge";
import type { DiagnosisResult } from "@/types";

export function DiagnosisStatusCard({ diagnosis }: { diagnosis: DiagnosisResult }) {
  const isSick = diagnosis.variant === "sick";

  return (
    <GlassCard style={styles.card}>
      <View style={styles.row}>
        <HealthScoreGauge score={diagnosis.score} danger={isSick} />
        <View style={styles.content}>
          <Badge label={diagnosis.badge} tone={isSick ? "red" : "green"} />
          <AppText weight="extraBold" style={styles.title}>
            {diagnosis.issue}
          </AppText>
          <AppText tone="muted" style={styles.meta}>
            Culture: {diagnosis.cropName} - Confiance IA {diagnosis.confidence}%
          </AppText>
        </View>
      </View>
    </GlassCard>
  );
}

const styles = StyleSheet.create({
  card: {
    marginBottom: 20,
  },
  row: {
    alignItems: "center",
    flexDirection: "row",
    gap: 16,
  },
  content: {
    flex: 1,
    gap: 10,
  },
  title: {
    fontSize: 22,
    lineHeight: 28,
  },
  meta: {
    fontSize: 12,
    lineHeight: 18,
  },
});
