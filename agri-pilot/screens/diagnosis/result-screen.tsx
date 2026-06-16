import { Image } from "expo-image";
import { router } from "expo-router";
import { Bot, Camera, PlusCircle } from "lucide-react-native";
import { ScrollView, StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { SectionHeader } from "@/components/agropilot/section-header";
import { DiagnosisStatusCard } from "@/components/cards/diagnosis-status-card";
import { RecommendationCard } from "@/components/cards/recommendation-card";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { PremiumButton } from "@/components/ui/premium-button";
import { colors, radii } from "@/lib/theme";
import { useAppStore } from "@/store/use-app-store";

export function ResultScreen() {
  const diagnosis = useAppStore((state) => state.latestDiagnosis);

  return (
    <AgroGradientBackground>
      <ScrollView contentInsetAdjustmentBehavior="automatic" contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <Image source={{ uri: diagnosis.imageUrl }} style={styles.image} contentFit="cover" />
        <DiagnosisStatusCard diagnosis={diagnosis} />

        <SectionHeader title="Symptômes observés" />
        <View style={styles.list}>
          {diagnosis.symptoms.map((symptom) => (
            <RecommendationCard key={symptom} text={symptom} />
          ))}
        </View>

        <SectionHeader title="Recommandations terrain" />
        <View style={styles.list}>
          {diagnosis.recommendations.map((recommendation) => (
            <RecommendationCard key={recommendation} text={recommendation} />
          ))}
        </View>

        <View style={styles.actions}>
          <PremiumButton icon={<PlusCircle color={colors.black} size={18} />} label="Ajouter au suivi" onPress={() => router.push("/(tabs)/crops")} />
          <PremiumButton icon={<Bot color={colors.cream} size={18} />} label="Demander à l'assistant IA" variant="ghost" onPress={() => router.push("/(tabs)/assistant")} />
          <PremiumButton icon={<Camera color={colors.cream} size={18} />} label="Reprendre une photo" variant="ghost" onPress={() => router.replace("/(tabs)/diagnose")} />
        </View>

        <AppText tone="muted" style={styles.disclaimer}>
          Diagnostic mocke pour MVP. Une validation terrain reste recommandee avant toute action phytosanitaire.
        </AppText>
      </ScrollView>
    </AgroGradientBackground>
  );
}

const styles = StyleSheet.create({
  content: {
    gap: 18,
    padding: 22,
    paddingBottom: 130,
  },
  image: {
    borderRadius: radii.xl,
    height: 230,
    width: "100%",
  },
  list: {
    gap: 10,
  },
  actions: {
    gap: 12,
    marginTop: 10,
  },
  disclaimer: {
    lineHeight: 20,
    textAlign: "center",
  },
});
