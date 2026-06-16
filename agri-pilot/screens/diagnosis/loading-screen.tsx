import { useLocalSearchParams, router } from "expo-router";
import { CheckCircle2, ScanLine } from "lucide-react-native";
import { useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { FadeInDown } from "react-native-reanimated";
import { AppText } from "@/components/agropilot/app-text";
import { GlassCard } from "@/components/cards/glass-card";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { analyzeCropImage } from "@/lib/api";
import { colors } from "@/lib/theme";
import { useAppStore } from "@/store/use-app-store";

const steps = [
  "Détection des feuilles",
  "Analyse des taches",
  "Comparaison avec symptômes connus",
  "Génération des recommandations",
];

export function LoadingScreen() {
  const params = useLocalSearchParams<{ images?: string }>();
  const [activeStep, setActiveStep] = useState(0);
  const setLatestDiagnosis = useAppStore((state) => state.setLatestDiagnosis);

  useEffect(() => {
    const imageUris = params.images ? params.images.split("|").filter(Boolean) : [];
    const interval = setInterval(() => {
      setActiveStep((step) => Math.min(step + 1, steps.length - 1));
    }, 520);

    analyzeCropImage(imageUris.length ? imageUris : ["mock"]).then((diagnosis) => {
      setLatestDiagnosis(diagnosis);
      setTimeout(() => router.replace("/diagnosis/result"), 600);
    });

    return () => clearInterval(interval);
  }, [params.images, setLatestDiagnosis]);

  return (
    <AgroGradientBackground>
      <View style={styles.container}>
        <Animated.View entering={FadeInDown.duration(500)} style={styles.hero}>
          <View style={styles.icon}>
            <ScanLine color={colors.black} size={34} />
          </View>
          <AppText weight="extraBold" style={styles.title}>
            Analyse en cours...
          </AppText>
          <AppText tone="muted" style={styles.subtitle}>
            Cela peut prendre quelques secondes. AgroPilot compare les signes visibles aux risques agricoles connus.
          </AppText>
        </Animated.View>
        <GlassCard style={styles.card}>
          {steps.map((step, index) => (
            <View key={step} style={styles.step}>
              <CheckCircle2 color={index <= activeStep ? colors.primary : "rgba(248,250,245,0.22)"} size={22} />
              <AppText tone={index <= activeStep ? "light" : "muted"} weight="bold">
                {step}
              </AppText>
            </View>
          ))}
          <View style={styles.progressTrack}>
            <View style={[styles.progress, { width: `${((activeStep + 1) / steps.length) * 100}%` }]} />
          </View>
        </GlassCard>
      </View>
    </AgroGradientBackground>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: "center",
    gap: 30,
    padding: 22,
  },
  hero: {
    alignItems: "center",
    gap: 16,
  },
  icon: {
    alignItems: "center",
    backgroundColor: colors.primary,
    borderRadius: 42,
    height: 84,
    justifyContent: "center",
    width: 84,
  },
  title: {
    fontSize: 38,
  },
  subtitle: {
    lineHeight: 24,
    textAlign: "center",
  },
  card: {
    gap: 16,
  },
  step: {
    alignItems: "center",
    flexDirection: "row",
    gap: 12,
  },
  progressTrack: {
    backgroundColor: "rgba(248,250,245,0.16)",
    borderRadius: 999,
    height: 8,
    overflow: "hidden",
  },
  progress: {
    backgroundColor: colors.primary,
    height: "100%",
  },
});
