import { CheckCircle2, Info } from "lucide-react-native";
import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { colors, radii } from "@/lib/theme";

type DiagnosisReadinessCardProps = {
  canAnalyze: boolean;
  cropName?: string;
};

export function DiagnosisReadinessCard({
  canAnalyze,
  cropName,
}: DiagnosisReadinessCardProps) {
  return (
    <View style={[styles.card, canAnalyze && styles.readyCard]}>
      <View style={[styles.icon, canAnalyze && styles.readyIcon]}>
        {canAnalyze ? (
          <CheckCircle2 color={colors.black} size={20} />
        ) : (
          <Info color={colors.cream} size={20} />
        )}
      </View>
      <View style={styles.copy}>
        <AppText tone={canAnalyze ? "dark" : "light"} weight="bold">
          {canAnalyze ? "Diagnostic prêt à démarrer" : "Préparez votre diagnostic"}
        </AppText>
        <AppText tone={canAnalyze ? "dark" : "muted"} style={styles.text}>
          {canAnalyze
            ? `La photo sera analysée pour ${cropName}. Vérifiez le cadrage avant de continuer.`
            : "Une photo nette et une culture sélectionnée sont nécessaires pour activer l’analyse."}
        </AppText>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    alignItems: "center",
    backgroundColor: "rgba(248,250,245,0.06)",
    borderColor: "rgba(248,250,245,0.14)",
    borderCurve: "continuous",
    borderRadius: radii.md,
    borderWidth: 1,
    flexDirection: "row",
    gap: 12,
    padding: 14,
  },
  readyCard: {
    backgroundColor: "rgba(152,204,107,0.9)",
    borderColor: colors.primary,
  },
  icon: {
    alignItems: "center",
    backgroundColor: "rgba(248,250,245,0.1)",
    borderRadius: 17,
    height: 40,
    justifyContent: "center",
    width: 40,
  },
  readyIcon: {
    backgroundColor: "rgba(5,10,4,0.1)",
  },
  copy: {
    flex: 1,
    gap: 3,
    minWidth: 0,
  },
  text: {
    fontSize: 11,
    lineHeight: 16,
    opacity: 0.82,
  },
});
