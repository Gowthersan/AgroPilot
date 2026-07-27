import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { GlassCard } from "@/components/cards/glass-card";
import { HealthScoreGauge } from "@/components/charts/health-score-gauge";
import { Badge } from "@/components/ui/badge";
import type { DiagnosisAnalysisResult } from "@/types/diagnosis/diagnosis";

export function DiagnosisSummaryCard({ diagnosis }: { diagnosis: DiagnosisAnalysisResult }) {
  const healthScore = diagnosis.prediction.health_score ?? 0;
  const status = getStatusPresentation(
    diagnosis.prediction.status,
    diagnosis.prediction.severity,
    healthScore,
  );

  return (
    <GlassCard style={styles.card}>
      <View style={styles.row}>
        <HealthScoreGauge
          score={Math.round(healthScore)}
          danger={status.danger}
          label={status.unknown ? "Non évalué" : "Santé"}
          unavailable={status.unknown}
        />
        <View style={styles.content}>
          <Badge label={status.label} tone={status.tone} />
          <AppText weight="extraBold" style={styles.title}>
            {diagnosis.prediction.display_name_fr ?? "Diagnostic AgroPilot"}
          </AppText>
          <AppText tone="muted" style={styles.meta}>
            Culture: {diagnosis.cropName} - Confiance {formatConfidence(diagnosis.prediction.confidence)}
          </AppText>
          <AppText tone="muted" style={styles.meta}>
            Statut: {diagnosis.prediction.status ?? status.label} - Severite:{" "}
            {diagnosis.prediction.severity ?? "non precisee"}
          </AppText>
        </View>
      </View>
    </GlassCard>
  );
}

function getStatusPresentation(
  status: string | undefined,
  severity: string | undefined,
  score: number,
) {
  const normalizedStatus = status?.toLowerCase();
  const normalizedSeverity = severity?.toLowerCase();

  if (normalizedStatus === "unknown" || normalizedSeverity === "unknown") {
    return { label: "Non déterminé", tone: "neutral" as const, danger: false, unknown: true };
  }

  if (normalizedStatus?.includes("healthy") || normalizedStatus?.includes("sain") || score >= 80) {
    return { label: "Sain", tone: "green" as const, danger: false, unknown: false };
  }

  if (
    normalizedStatus === "sick" ||
    normalizedSeverity === "high" ||
    normalizedSeverity === "critical" ||
    (score > 0 && score < 60)
  ) {
    return { label: "Malade", tone: "red" as const, danger: true, unknown: false };
  }

  return { label: "À surveiller", tone: "orange" as const, danger: false, unknown: false };
}

function formatConfidence(confidence?: number) {
  if (confidence === undefined) {
    return "non precisee";
  }

  const percentage = confidence <= 1 ? confidence * 100 : confidence;
  return `${Math.round(percentage)}%`;
}

const styles = StyleSheet.create({
  card: {
    marginBottom: 4,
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
