import { Link } from "expo-router";
import { RefreshCw, Search } from "lucide-react-native";
import { useMemo, useState } from "react";
import { Pressable, ScrollView, StyleSheet, View } from "react-native";
import Animated, { FadeInDown } from "react-native-reanimated";
import { AppText } from "@/components/agropilot/app-text";
import { EmptyState } from "@/components/agropilot/empty-state";
import { FloatingActionButton } from "@/components/agropilot/floating-action-button";
import { SectionHeader } from "@/components/agropilot/section-header";
import { CropCard } from "@/components/cards/crop-card";
import { DiseaseCard } from "@/components/cards/disease-card";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { PremiumButton } from "@/components/ui/premium-button";
import { useCropsQuery } from "@/hooks/crops/use-crops";
import { getApiErrorCopy } from "@/lib/api-error";
import { colors, radii } from "@/lib/theme";
import { diseases } from "@/lib/mock-data";

const filters = ["Toutes", "A surveiller", "Saines", "Alertes"] as const;

export function CropsScreen() {
  const [filter, setFilter] = useState<(typeof filters)[number]>("Toutes");
  const { data: crops = [], error, isFetching, refetch } = useCropsQuery();
  const errorCopy = error ? getApiErrorCopy(error, "crop") : undefined;
  const filteredCrops = useMemo(() => {
    if (filter === "Saines") return crops.filter((crop) => crop.status === "healthy");
    if (filter === "Alertes") return crops.filter((crop) => crop.status === "risk" || crop.status === "critical");
    if (filter === "A surveiller") return crops.filter((crop) => crop.status === "watch");
    return crops;
  }, [crops, filter]);

  return (
    <AgroGradientBackground>
      <ScrollView contentInsetAdjustmentBehavior="automatic" contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <View style={styles.header}>
          <AppText weight="extraBold" style={styles.title}>
            Mes cultures
          </AppText>
          <AppText tone="muted" style={styles.subtitle}>
            Parcelles, alertes et historique terrain.
          </AppText>
        </View>

        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.filters}>
          {filters.map((item) => (
            <Pressable key={item} onPress={() => setFilter(item)} style={[styles.filter, filter === item && styles.filterActive]}>
              <AppText tone={filter === item ? "dark" : "light"} weight="bold" style={styles.filterText}>
                {item}
              </AppText>
            </Pressable>
          ))}
        </ScrollView>

        <SectionHeader title="Parcelles suivies" action={`${filteredCrops.length} actives`} />
        {errorCopy ? (
          <View style={styles.errorCard}>
            <AppText selectable weight="bold">
              {errorCopy.message}
            </AppText>
            <PremiumButton
              icon={<RefreshCw color={colors.black} size={18} />}
              label={errorCopy.action}
              onPress={() => refetch()}
            />
          </View>
        ) : null}
        {!errorCopy && filteredCrops.length === 0 ? (
          <EmptyState
            title={isFetching ? "Chargement des cultures" : "Aucune culture disponible"}
            description={isFetching ? "AgroPilot synchronise vos parcelles." : "Recharge la liste ou cree les cultures par defaut depuis ton compte."}
          />
        ) : null}
        {filteredCrops.map((crop, index) => (
          <Animated.View entering={FadeInDown.delay(index * 70).duration(420)} key={crop.id}>
            <CropCard crop={crop} />
          </Animated.View>
        ))}

        <SectionHeader title="Maladies & ravageurs" action="Voir tout" />
        <View style={styles.diseaseGrid}>
          {diseases.slice(0, 4).map((disease) => (
            <View key={disease.id} style={styles.diseaseCell}>
              <DiseaseCard disease={disease} />
            </View>
          ))}
        </View>

        <Link href="/diseases" asChild>
          <Pressable style={styles.libraryButton}>
            <Search color={colors.black} size={18} />
            <AppText tone="dark" weight="bold">
              Ouvrir la bibliothèque complète
            </AppText>
          </Pressable>
        </Link>
      </ScrollView>
      <FloatingActionButton onPress={() => undefined} />
    </AgroGradientBackground>
  );
}

const styles = StyleSheet.create({
  content: {
    gap: 18,
    padding: 22,
    paddingBottom: 140,
  },
  header: {
    gap: 8,
  },
  title: {
    fontSize: 38,
  },
  subtitle: {
    fontSize: 16,
  },
  filters: {
    gap: 10,
  },
  filter: {
    borderColor: "rgba(248,250,245,0.18)",
    borderRadius: radii.pill,
    borderWidth: 1,
    paddingHorizontal: 14,
    paddingVertical: 9,
  },
  filterActive: {
    backgroundColor: colors.primary,
  },
  filterText: {
    fontSize: 12,
  },
  diseaseGrid: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 12,
  },
  diseaseCell: {
    width: "48%",
  },
  libraryButton: {
    alignItems: "center",
    backgroundColor: colors.primary,
    borderRadius: radii.pill,
    flexDirection: "row",
    gap: 10,
    justifyContent: "center",
    padding: 16,
  },
  errorCard: {
    backgroundColor: "rgba(225,29,72,0.16)",
    borderColor: "rgba(225,29,72,0.36)",
    borderRadius: radii.lg,
    borderWidth: 1,
    gap: 12,
    padding: 16,
  },
});
