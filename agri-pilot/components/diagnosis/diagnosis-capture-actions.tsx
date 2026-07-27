import * as Haptics from "expo-haptics";
import { LinearGradient } from "expo-linear-gradient";
import { Camera, Check, ChevronRight, Images, Send } from "lucide-react-native";
import { Pressable, StyleSheet, useWindowDimensions, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { DiagnosisSourceAction } from "@/components/diagnosis/diagnosis-source-action";
import { colors, radii } from "@/lib/theme";

type DiagnosisCaptureActionsProps = {
  canAnalyze: boolean;
  hasImage: boolean;
  onAnalyze: () => void;
  onCapture: () => void;
  onPickImage: () => void;
};

export function DiagnosisCaptureActions({
  canAnalyze,
  hasImage,
  onAnalyze,
  onCapture,
  onPickImage,
}: DiagnosisCaptureActionsProps) {
  const { fontScale, width } = useWindowDimensions();
  const stackSources = width < 360 || fontScale > 1.18;

  return (
    <View style={styles.container}>
      <View style={[styles.sourceGrid, stackSources && styles.stackedSourceGrid]}>
        <DiagnosisSourceAction
          description={hasImage ? "Choisir une autre image" : "Depuis votre galerie"}
          icon={<Images color={colors.cream} size={22} />}
          onPress={onPickImage}
          title={hasImage ? "Remplacer" : "Importer"}
        />
        <DiagnosisSourceAction
          accent
          description="Cadrer la zone atteinte"
          icon={<Camera color={colors.black} size={24} />}
          onPress={onCapture}
          title="Prendre une photo"
        />
      </View>

      <Pressable
        accessibilityHint="Envoie la photo et les informations de culture au service de diagnostic"
        accessibilityRole="button"
        accessibilityState={{ disabled: !canAnalyze }}
        disabled={!canAnalyze}
        onPress={() => triggerAction(onAnalyze)}
        style={({ pressed }) => [
          styles.analyzePressable,
          !canAnalyze && styles.disabled,
          pressed && canAnalyze && styles.pressed,
        ]}
      >
        <LinearGradient
          colors={canAnalyze ? [colors.primary, colors.neon] : ["#66705F", "#485142"]}
          end={{ x: 1, y: 1 }}
          start={{ x: 0, y: 0 }}
          style={styles.analyzeButton}
        >
          <View style={styles.analyzeIcon}>
            {canAnalyze ? <Send color={colors.black} size={22} /> : <Check color={colors.cream} size={22} />}
          </View>
          <View style={styles.analyzeCopy}>
            <AppText tone={canAnalyze ? "dark" : "light"} weight="extraBold" style={styles.analyzeTitle}>
              Lancer l&apos;analyse
            </AppText>
            <AppText tone={canAnalyze ? "dark" : "muted"} style={styles.analyzeDescription}>
              {canAnalyze
                ? "Le modèle adapté à la culture sera sélectionné automatiquement."
                : "Ajoutez une photo et choisissez une culture pour continuer."}
            </AppText>
          </View>
          <ChevronRight color={canAnalyze ? colors.black : colors.muted} size={22} />
        </LinearGradient>
      </Pressable>
    </View>
  );
}

function triggerAction(action: () => void) {
  if (process.env.EXPO_OS === "ios") {
    void Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
  }
  action();
}

const styles = StyleSheet.create({
  container: {
    gap: 12,
  },
  sourceGrid: {
    flexDirection: "row",
    gap: 12,
  },
  stackedSourceGrid: {
    flexDirection: "column",
  },
  analyzePressable: {
    borderRadius: radii.md,
    boxShadow: "0 14px 30px rgba(34,197,94,0.22)",
    overflow: "hidden",
  },
  analyzeButton: {
    alignItems: "center",
    borderCurve: "continuous",
    borderRadius: radii.md,
    flexDirection: "row",
    gap: 12,
    minHeight: 72,
    paddingHorizontal: 16,
    paddingVertical: 12,
  },
  analyzeIcon: {
    alignItems: "center",
    backgroundColor: "rgba(5,10,4,0.1)",
    borderRadius: 18,
    height: 42,
    justifyContent: "center",
    width: 42,
  },
  analyzeCopy: {
    flex: 1,
    gap: 2,
    minWidth: 0,
  },
  analyzeTitle: {
    fontSize: 15,
  },
  analyzeDescription: {
    fontSize: 11,
    lineHeight: 15,
    opacity: 0.82,
  },
  disabled: {
    boxShadow: "none",
    opacity: 0.68,
  },
  pressed: {
    opacity: 0.82,
    transform: [{ scale: 0.985 }],
  },
});
