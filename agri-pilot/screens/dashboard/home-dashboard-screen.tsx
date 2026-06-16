import { router } from "expo-router";
import { BrainCircuit, Camera, Sparkles } from "lucide-react-native";
import { ScrollView, StyleSheet, View } from "react-native";
import Animated, { FadeInDown } from "react-native-reanimated";
import { AppText } from "@/components/agropilot/app-text";
import { SectionHeader } from "@/components/agropilot/section-header";
import { AlertCard } from "@/components/cards/alert-card";
import { GlassCard } from "@/components/cards/glass-card";
import { RecommendationCard } from "@/components/cards/recommendation-card";
import { WeatherInsightCard } from "@/components/cards/weather-insight-card";
import { HealthScoreGauge } from "@/components/charts/health-score-gauge";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { PremiumButton } from "@/components/ui/premium-button";
import { colors } from "@/lib/theme";
import { weatherInsight } from "@/lib/mock-data";
import { useAppStore } from "@/store/use-app-store";

const alerts = [
  ["Manioc", "Suspicion de mosaique sur la parcelle Akanda.", "danger"],
  ["Tomate", "Risque humidite eleve en serre.", "warning"],
  ["Bananier", "Suivi normal, prochain rappel dans 4 jours.", "green"],
] as const;

const advice = [
  "Adapter l'arrosage avant les pluies annoncees.",
  "Surveiller les feuilles jeunes du manioc.",
  "Eviter les traitements foliaires avant une pluie forte.",
];

export function HomeDashboardScreen() {
  const userName = useAppStore((state) => state.userName);

  return (
    <AgroGradientBackground>
      <ScrollView contentInsetAdjustmentBehavior="automatic" contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <View style={styles.header}>
          <AppText tone="muted" weight="bold">
            AgroPilot Terrain
          </AppText>
          <AppText weight="extraBold" style={styles.title}>
            Bonjour {userName}
          </AppText>
          <AppText tone="muted" style={styles.subtitle}>
            Voici l'etat de vos cultures aujourd'hui.
          </AppText>
        </View>

        <Animated.View entering={FadeInDown.delay(100).duration(500)}>
          <WeatherInsightCard insight={weatherInsight} />
        </Animated.View>

        <Animated.View entering={FadeInDown.delay(160).duration(500)}>
          <GlassCard style={styles.scoreCard}>
            <View style={styles.scoreRow}>
              <HealthScoreGauge score={82} label="global" />
              <View style={styles.scoreText}>
                <AppText weight="extraBold" style={styles.scoreTitle}>
                  Santé globale de l'exploitation
                </AppText>
                <AppText tone="muted" style={styles.scoreCopy}>
                  L'IA priorise manioc et tomate. Les autres cultures restent stables.
                </AppText>
              </View>
            </View>
          </GlassCard>
        </Animated.View>

        <PremiumButton
          icon={<Camera color={colors.black} size={18} />}
          label="Diagnostiquer une culture"
          onPress={() => router.push("/(tabs)/diagnose")}
        />

        <SectionHeader title="Alertes prioritaires" />
        {alerts.map(([title, description, tone], index) => (
          <Animated.View entering={FadeInDown.delay(220 + index * 70).duration(450)} key={title}>
            <AlertCard title={title} description={description} tone={tone} />
          </Animated.View>
        ))}

        <SectionHeader title="Conseils du jour" action="IA terrain" />
        <View style={styles.adviceList}>
          {advice.map((item) => (
            <RecommendationCard key={item} text={item} />
          ))}
        </View>

        <GlassCard style={styles.assistantCard}>
          <Sparkles color={colors.primary} size={22} />
          <View style={styles.assistantText}>
            <AppText weight="bold">Besoin d'une decision rapide ?</AppText>
            <AppText tone="muted" style={styles.assistantCopy}>
              Demandez a l'assistant IA d'expliquer un diagnostic ou de prioriser vos actions terrain.
            </AppText>
          </View>
          <BrainCircuit color={colors.neon} size={28} />
        </GlassCard>
      </ScrollView>
    </AgroGradientBackground>
  );
}

const styles = StyleSheet.create({
  content: {
    gap: 20,
    padding: 22,
    paddingBottom: 130,
  },
  header: {
    gap: 8,
    paddingTop: 8,
  },
  title: {
    fontSize: 38,
    lineHeight: 43,
  },
  subtitle: {
    fontSize: 16,
  },
  scoreCard: {
    marginTop: 4,
  },
  scoreRow: {
    alignItems: "center",
    flexDirection: "row",
    gap: 16,
  },
  scoreText: {
    flex: 1,
    gap: 8,
  },
  scoreTitle: {
    fontSize: 22,
    lineHeight: 28,
  },
  scoreCopy: {
    lineHeight: 20,
  },
  adviceList: {
    gap: 10,
  },
  assistantCard: {
    marginTop: 4,
  },
  assistantText: {
    gap: 6,
    marginVertical: 10,
  },
  assistantCopy: {
    lineHeight: 20,
  },
});
