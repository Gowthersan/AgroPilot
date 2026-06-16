import { CloudRain, Droplets, MapPin } from "lucide-react-native";
import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { GlassCard } from "@/components/cards/glass-card";
import { colors } from "@/lib/theme";
import type { WeatherInsight } from "@/types";

export function WeatherInsightCard({ insight }: { insight: WeatherInsight }) {
  return (
    <GlassCard>
      <View style={styles.header}>
        <View style={styles.location}>
          <MapPin color={colors.primary} size={16} />
          <AppText weight="bold">{insight.city}</AppText>
        </View>
        <AppText weight="extraBold" style={styles.temperature}>
          {insight.temperature}°C
        </AppText>
      </View>
      <View style={styles.metrics}>
        <Droplets color={colors.primary} size={16} />
        <AppText tone="muted" style={styles.metric}>
          {insight.humidity}
        </AppText>
        <CloudRain color={colors.warning} size={16} />
        <AppText tone="muted" style={styles.metric}>
          {insight.risk}
        </AppText>
      </View>
      <AppText tone="muted" style={styles.advice}>
        {insight.advice}
      </AppText>
    </GlassCard>
  );
}

const styles = StyleSheet.create({
  header: {
    alignItems: "center",
    flexDirection: "row",
    justifyContent: "space-between",
  },
  location: {
    alignItems: "center",
    flexDirection: "row",
    gap: 8,
  },
  temperature: {
    fontSize: 32,
  },
  metrics: {
    alignItems: "center",
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 8,
    marginTop: 12,
  },
  metric: {
    fontSize: 12,
  },
  advice: {
    lineHeight: 20,
    marginTop: 12,
  },
});
