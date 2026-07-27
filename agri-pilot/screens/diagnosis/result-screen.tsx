import { Image } from "expo-image";
import { router } from "expo-router";
import { AlertTriangle, Camera, Leaf } from "lucide-react-native";
import { ScrollView, StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { SectionHeader } from "@/components/agropilot/section-header";
import { DiagnosisDecisionCard } from "@/components/diagnosis/diagnosis-decision-card";
import { DiagnosisFeedbackPanel } from "@/components/diagnosis/diagnosis-feedback-panel";
import { DiagnosisSummaryCard } from "@/components/diagnosis/diagnosis-summary-card";
import { RecommendationCard } from "@/components/cards/recommendation-card";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { PremiumButton } from "@/components/ui/premium-button";
import { colors, radii } from "@/lib/theme";
import { useAppStore } from "@/store/use-app-store";

export function ResultScreen() {
  const diagnosis = useAppStore((state) => state.latestDiagnosis);

  if (!diagnosis) {
    return (
      <AgroGradientBackground>
        <View style={styles.empty}>
          <Leaf color={colors.primary} size={38} />
          <AppText weight="extraBold" style={styles.emptyTitle}>
            Aucun diagnostic a afficher
          </AppText>
          <AppText tone="muted" style={styles.emptyCopy}>
            Lance une analyse avec une photo et une culture pour afficher le resultat.
          </AppText>
          <PremiumButton label="Diagnostiquer une culture" onPress={() => router.replace("/(tabs)/diagnose")} />
        </View>
      </AgroGradientBackground>
    );
  }

  return (
    <AgroGradientBackground>
      <ScrollView contentInsetAdjustmentBehavior="automatic" contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <Image source={{ uri: diagnosis.imageUri }} style={styles.image} contentFit="cover" />
        <DiagnosisSummaryCard diagnosis={diagnosis} />

        <View style={styles.briefCard}>
          <AppText weight="extraBold" style={styles.briefTitle}>
            Diagnostic court
          </AppText>
          <AppText selectable tone="dark" style={styles.briefText}>
            {diagnosis.analysis.brief_diagnosis ?? "Le diagnostic n'a pas fourni de synthese courte."}
          </AppText>
        </View>

        <SectionHeader title="Symptomes observes" />
        <View style={styles.list}>
          {renderTextList(diagnosis.analysis.observed_symptoms, "Aucun symptome detaille fourni.")}
        </View>

        <SectionHeader title="Causes possibles" />
        <View style={styles.list}>
          {renderTextList(diagnosis.analysis.possible_causes, "Aucune cause detaillee fournie.")}
        </View>

        <SectionHeader title="Actions prioritaires" />
        <View style={styles.list}>
          {diagnosis.decisions?.length ? (
            diagnosis.decisions.map((decision, index) => (
              <DiagnosisDecisionCard key={`${decision.title ?? decision.action ?? "decision"}-${index}`} decision={decision} />
            ))
          ) : (
            <RecommendationCard text="Aucune action prioritaire fournie par l'analyse." />
          )}
        </View>

        {diagnosis.warnings?.length ? (
          <View style={styles.warningCard}>
            <View style={styles.warningHeader}>
              <AlertTriangle color={colors.warning} size={20} />
              <AppText weight="extraBold">Avertissements</AppText>
            </View>
            {diagnosis.warnings.map((warning) => (
              <AppText selectable key={warning} tone="muted" style={styles.warningText}>
                {warning}
              </AppText>
            ))}
          </View>
        ) : null}

        <DiagnosisFeedbackPanel diagnosis={diagnosis} />

        <View style={styles.endpointCard}>
          <AppText tone="muted" style={styles.endpointLabel}>
            Validation
          </AppText>
          <AppText selectable tone="muted" style={styles.endpointValue}>
            {diagnosis.feedback?.validation_endpoint ?? `/diagnosis/${diagnosis.id}/feedback`}
          </AppText>
        </View>

        <View style={styles.actions}>
          <PremiumButton icon={<Camera color={colors.cream} size={18} />} label="Reprendre une photo" variant="ghost" onPress={() => router.replace("/(tabs)/diagnose")} />
        </View>
      </ScrollView>
    </AgroGradientBackground>
  );
}

function renderTextList(items: string[] | undefined, fallback: string) {
  if (!items?.length) {
    return <RecommendationCard text={fallback} />;
  }

  return items.map((item) => <RecommendationCard key={item} text={item} />);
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
  briefCard: {
    backgroundColor: "rgba(248,250,245,0.94)",
    borderRadius: radii.lg,
    gap: 8,
    padding: 16,
  },
  briefTitle: {
    color: colors.black,
    fontSize: 18,
  },
  briefText: {
    lineHeight: 22,
    opacity: 0.78,
  },
  list: {
    gap: 10,
  },
  warningCard: {
    backgroundColor: "rgba(237,122,59,0.14)",
    borderColor: "rgba(237,122,59,0.34)",
    borderRadius: radii.lg,
    borderWidth: 1,
    gap: 10,
    padding: 16,
  },
  warningHeader: {
    alignItems: "center",
    flexDirection: "row",
    gap: 8,
  },
  warningText: {
    lineHeight: 20,
  },
  endpointCard: {
    borderColor: "rgba(248,250,245,0.14)",
    borderRadius: radii.md,
    borderWidth: 1,
    gap: 4,
    padding: 12,
  },
  endpointLabel: {
    fontSize: 11,
    textTransform: "uppercase",
  },
  endpointValue: {
    fontSize: 11,
    lineHeight: 16,
  },
  actions: {
    gap: 12,
    marginTop: 4,
  },
  empty: {
    alignItems: "center",
    flex: 1,
    gap: 14,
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
