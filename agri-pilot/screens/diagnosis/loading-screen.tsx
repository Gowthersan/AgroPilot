import * as Haptics from "expo-haptics";
import { router } from "expo-router";
import { CheckCircle2, ImageUp, ScanLine } from "lucide-react-native";
import { useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { FadeInDown } from "react-native-reanimated";
import { AppText } from "@/components/agropilot/app-text";
import { GlassCard } from "@/components/cards/glass-card";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { PremiumButton } from "@/components/ui/premium-button";
import { runDiagnosisAnalysis } from "@/hooks/diagnosis/use-diagnosis-analysis";
import { getApiErrorCopy, type ApiErrorCopy } from "@/lib/api-error";
import { colors } from "@/lib/theme";
import { useAppStore } from "@/store/use-app-store";

const steps = ["Image recue", "Modele selectionne", "Diagnostic en cours"];

export function LoadingScreen() {
  const [activeStep, setActiveStep] = useState(0);
  const [attempt, setAttempt] = useState(0);
  const [errorCopy, setErrorCopy] = useState<ApiErrorCopy | undefined>();
  const pendingDiagnosis = useAppStore((state) => state.pendingDiagnosis);

  useEffect(() => {
    if (!pendingDiagnosis) {
      setErrorCopy({ message: "Choisis une photo et une culture avant de lancer l'analyse.", action: "Changer la photo" });
      return;
    }

    let timeoutId: ReturnType<typeof setTimeout> | undefined;
    const controller = new AbortController();
    const interval = setInterval(() => {
      setActiveStep((step) => Math.min(step + 1, steps.length - 1));
    }, 700);

    runDiagnosisAnalysis(pendingDiagnosis, controller.signal)
      .then(async () => {
        clearInterval(interval);
        setActiveStep(steps.length - 1);
        if (process.env.EXPO_OS === "ios") {
          await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
        }
        timeoutId = setTimeout(() => router.replace("/diagnosis/result"), 450);
      })
      .catch((error) => {
        if (!isAbortError(error)) {
          clearInterval(interval);
          setErrorCopy(getApiErrorCopy(error));
        }
      });

    return () => {
      controller.abort();
      clearInterval(interval);
      if (timeoutId) {
        clearTimeout(timeoutId);
      }
    };
  }, [attempt, pendingDiagnosis]);

  function retry() {
    if (pendingDiagnosis) {
      setErrorCopy(undefined);
      setActiveStep(0);
      setAttempt((current) => current + 1);
      return;
    }

    router.replace("/(tabs)/diagnose");
  }

  return (
    <AgroGradientBackground>
      <View style={styles.container}>
        <Animated.View entering={FadeInDown.duration(500)} style={styles.hero}>
          <View style={styles.icon}>
            {errorCopy ? <ImageUp color={colors.black} size={34} /> : <ScanLine color={colors.black} size={34} />}
          </View>
          <AppText weight="extraBold" style={styles.title}>
            {errorCopy ? "Analyse interrompue" : "Analyse de l'image..."}
          </AppText>
          <AppText selectable tone="muted" style={styles.subtitle}>
            {errorCopy
              ? errorCopy.message
              : "AgroPilot transmet la photo a l'API securisee et prepare les actions prioritaires."}
          </AppText>
        </Animated.View>

        {errorCopy ? (
          <View style={styles.actions}>
            <PremiumButton label={errorCopy.action} onPress={retry} />
            <PremiumButton label="Changer la photo" variant="ghost" onPress={() => router.replace("/(tabs)/diagnose")} />
          </View>
        ) : (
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
        )}
      </View>
    </AgroGradientBackground>
  );
}

function isAbortError(error: unknown) {
  return error instanceof Error && error.name === "AbortError";
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    gap: 30,
    justifyContent: "center",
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
    fontSize: 36,
    textAlign: "center",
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
  actions: {
    gap: 12,
  },
});
