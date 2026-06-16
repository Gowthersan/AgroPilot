import { Image } from "expo-image";
import { useLocalSearchParams } from "expo-router";
import { ScrollView, StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { SectionHeader } from "@/components/agropilot/section-header";
import { GlassCard } from "@/components/cards/glass-card";
import { RecommendationCard } from "@/components/cards/recommendation-card";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { Badge } from "@/components/ui/badge";
import { diseases } from "@/lib/mock-data";
import { radii } from "@/lib/theme";

export function DiseaseDetailScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const disease = diseases.find((item) => item.id === id) ?? diseases[0];

  return (
    <AgroGradientBackground>
      <ScrollView contentInsetAdjustmentBehavior="automatic" contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <Image source={{ uri: disease.imageUrl }} style={styles.image} contentFit="cover" />
        <GlassCard>
          <Badge label={disease.risk === "critical" ? "Risque eleve" : "Surveillance"} tone={disease.risk === "critical" ? "red" : "orange"} />
          <AppText weight="extraBold" style={styles.title}>
            {disease.name}
          </AppText>
          <AppText tone="muted">{disease.scientificName}</AppText>
          <AppText tone="muted" style={styles.description}>
            {disease.description}
          </AppText>
        </GlassCard>

        <DiseaseSection title="Symptomes" items={disease.symptoms} />
        <DiseaseSection title="Causes probables" items={disease.causes} />
        <DiseaseSection title="Mesures preventives" items={disease.prevention} />
      </ScrollView>
    </AgroGradientBackground>
  );
}

function DiseaseSection({ title, items }: { title: string; items: string[] }) {
  return (
    <View style={styles.section}>
      <SectionHeader title={title} />
      {items.map((item) => (
        <RecommendationCard key={item} text={item} />
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  content: {
    gap: 18,
    padding: 22,
    paddingBottom: 90,
  },
  image: {
    borderRadius: radii.xl,
    height: 260,
    width: "100%",
  },
  title: {
    fontSize: 34,
    lineHeight: 40,
    marginTop: 10,
  },
  description: {
    lineHeight: 22,
    marginTop: 8,
  },
  section: {
    gap: 10,
  },
});
