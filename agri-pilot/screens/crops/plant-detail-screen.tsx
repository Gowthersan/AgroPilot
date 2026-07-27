import { Image } from "expo-image";
import { useLocalSearchParams } from "expo-router";
import { Droplets, Leaf, MapPin, Sprout } from "lucide-react-native";
import { useState } from "react";
import { Pressable, ScrollView, StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { SectionHeader } from "@/components/agropilot/section-header";
import { TimelineItem } from "@/components/agropilot/timeline-item";
import { GlassCard } from "@/components/cards/glass-card";
import { RecommendationCard } from "@/components/cards/recommendation-card";
import { HealthScoreGauge } from "@/components/charts/health-score-gauge";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { Badge } from "@/components/ui/badge";
import { cropTimeline } from "@/lib/mock-data";
import { colors, radii } from "@/lib/theme";
import { useAppStore } from "@/store/use-app-store";

const tabs = ["Vue d'ensemble", "Diagnostic", "Soins", "Historique"] as const;

export function PlantDetailScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const crops = useAppStore((state) => state.crops);
  const crop = crops.find((item) => item.id === id) ?? crops[0];
  const [tab, setTab] = useState<(typeof tabs)[number]>("Vue d'ensemble");

  if (!crop) {
    return (
      <AgroGradientBackground>
        <View style={styles.empty}>
          <AppText weight="extraBold" style={styles.emptyTitle}>
            Culture introuvable
          </AppText>
          <AppText tone="muted" style={styles.emptyCopy}>
            Recharge la liste des cultures pour retrouver cette parcelle.
          </AppText>
        </View>
      </AgroGradientBackground>
    );
  }

  return (
    <AgroGradientBackground safe={false}>
      <ScrollView contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <View style={styles.hero}>
          <Image source={{ uri: crop.imageUrl }} style={StyleSheet.absoluteFill} contentFit="cover" />
          <View style={styles.heroOverlay} />
          <View style={styles.heroText}>
            <Badge label={crop.status === "healthy" ? "Stable" : "A surveiller"} tone={crop.status === "healthy" ? "green" : "orange"} />
            <AppText weight="extraBold" style={styles.title}>
              {crop.name}
            </AppText>
            <AppText tone="muted">{crop.variety} - {crop.plot}</AppText>
          </View>
        </View>

        <GlassCard style={styles.scoreCard}>
          <View style={styles.scoreRow}>
            <HealthScoreGauge score={crop.healthScore} />
            <View style={styles.facts}>
              <Fact icon={<MapPin color={colors.primary} size={18} />} label="Localisation" value={crop.location} />
              <Fact icon={<Sprout color={colors.primary} size={18} />} label="Sol" value={crop.soil} />
              <Fact icon={<Leaf color={colors.primary} size={18} />} label="Stade" value={crop.growthStage} />
              <Fact icon={<Droplets color={colors.primary} size={18} />} label="Derniere analyse" value={crop.lastAnalysis} />
            </View>
          </View>
        </GlassCard>

        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.tabs}>
          {tabs.map((item) => (
            <Pressable key={item} onPress={() => setTab(item)} style={[styles.tab, tab === item && styles.tabActive]}>
              <AppText tone={tab === item ? "dark" : "light"} weight="bold" style={styles.tabText}>
                {item}
              </AppText>
            </Pressable>
          ))}
        </ScrollView>

        {tab === "Historique" ? (
          <View>
            {cropTimeline.map((item, index) => (
              <TimelineItem key={item.id} item={item} last={index === cropTimeline.length - 1} />
            ))}
          </View>
        ) : (
          <View style={styles.recommendations}>
            <SectionHeader title="Recommandations actives" />
            {crop.recommendations.map((recommendation) => (
              <RecommendationCard key={recommendation} text={recommendation} />
            ))}
          </View>
        )}
      </ScrollView>
    </AgroGradientBackground>
  );
}

function Fact({ icon, label, value }: { icon: React.ReactNode; label: string; value: string }) {
  return (
    <View style={styles.fact}>
      {icon}
      <View style={styles.factText}>
        <AppText tone="muted" style={styles.factLabel}>
          {label}
        </AppText>
        <AppText weight="bold">{value}</AppText>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  content: {
    paddingBottom: 140,
  },
  hero: {
    height: 360,
    justifyContent: "flex-end",
    overflow: "hidden",
  },
  heroOverlay: {
    ...StyleSheet.absoluteFillObject,
    backgroundColor: "rgba(5,10,4,0.42)",
  },
  heroText: {
    gap: 8,
    padding: 22,
  },
  title: {
    fontSize: 42,
  },
  scoreCard: {
    margin: 22,
    marginBottom: 10,
  },
  scoreRow: {
    alignItems: "center",
    flexDirection: "row",
    gap: 12,
  },
  facts: {
    flex: 1,
    gap: 12,
  },
  fact: {
    alignItems: "center",
    flexDirection: "row",
    gap: 10,
  },
  factText: {
    flex: 1,
  },
  factLabel: {
    fontSize: 11,
  },
  tabs: {
    gap: 10,
    paddingHorizontal: 22,
    paddingVertical: 12,
  },
  tab: {
    borderColor: "rgba(248,250,245,0.18)",
    borderRadius: radii.pill,
    borderWidth: 1,
    paddingHorizontal: 16,
    paddingVertical: 10,
  },
  tabActive: {
    backgroundColor: colors.primary,
  },
  tabText: {
    fontSize: 12,
  },
  recommendations: {
    gap: 12,
    padding: 22,
  },
  empty: {
    alignItems: "center",
    flex: 1,
    gap: 10,
    justifyContent: "center",
    padding: 22,
  },
  emptyTitle: {
    fontSize: 28,
    textAlign: "center",
  },
  emptyCopy: {
    lineHeight: 22,
    textAlign: "center",
  },
});
