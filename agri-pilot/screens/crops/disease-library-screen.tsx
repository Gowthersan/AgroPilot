import { ScrollView, StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { DiseaseCard } from "@/components/cards/disease-card";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { diseases } from "@/lib/mock-data";

export function DiseaseLibraryScreen() {
  return (
    <AgroGradientBackground>
      <ScrollView contentInsetAdjustmentBehavior="automatic" contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <View style={styles.header}>
          <AppText weight="extraBold" style={styles.title}>
            Maladies & ravageurs
          </AppText>
          <AppText tone="muted" style={styles.subtitle}>
            Bibliotheque terrain pour identifier les risques frequents au Gabon.
          </AppText>
        </View>
        <View style={styles.grid}>
          {diseases.map((disease) => (
            <View key={disease.id} style={styles.cell}>
              <DiseaseCard disease={disease} />
            </View>
          ))}
        </View>
      </ScrollView>
    </AgroGradientBackground>
  );
}

const styles = StyleSheet.create({
  content: {
    gap: 22,
    padding: 22,
    paddingBottom: 80,
  },
  header: {
    gap: 8,
  },
  title: {
    fontSize: 36,
    lineHeight: 42,
  },
  subtitle: {
    lineHeight: 22,
  },
  grid: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 12,
  },
  cell: {
    width: "48%",
  },
});
