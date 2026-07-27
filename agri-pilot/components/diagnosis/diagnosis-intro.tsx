import { ShieldCheck, Sparkles, Sprout } from "lucide-react-native";
import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { colors, radii } from "@/lib/theme";

type DiagnosisIntroProps = {
  compact?: boolean;
};

export function DiagnosisIntro({ compact = false }: DiagnosisIntroProps) {
  return (
    <View style={styles.container}>
      <View style={styles.titleBlock}>
        <View style={styles.secureBadge}>
          <ShieldCheck color={colors.primary} size={14} />
          <AppText tone="green" weight="bold" style={styles.secureBadgeText}>
            Analyse assistée et sécurisée
          </AppText>
        </View>
        <AppText weight="extraBold" style={[styles.title, compact && styles.compactTitle]}>
          Diagnostic agricole
        </AppText>
        <AppText tone="muted" style={styles.subtitle}>
          Photographiez une feuille ou une zone atteinte. AgroPilot sélectionne ensuite le
          modèle adapté à votre culture et prépare des actions terrain prudentes.
        </AppText>
      </View>

      <View style={styles.processStrip}>
        <ProcessStep icon={<Sparkles color={colors.primary} size={16} />} label="Photo nette" />
        <ProcessStep icon={<Sprout color={colors.primary} size={16} />} label="Culture choisie" />
        <ProcessStep icon={<ShieldCheck color={colors.primary} size={16} />} label="Conseils prudents" />
      </View>
    </View>
  );
}

function ProcessStep({ icon, label }: { icon: React.ReactNode; label: string }) {
  return (
    <View style={styles.processStep}>
      {icon}
      <AppText tone="muted" weight="semiBold" style={styles.processLabel}>
        {label}
      </AppText>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    gap: 18,
  },
  titleBlock: {
    alignItems: "flex-start",
    gap: 8,
  },
  secureBadge: {
    alignItems: "center",
    backgroundColor: "rgba(152,204,107,0.08)",
    borderColor: "rgba(152,204,107,0.28)",
    borderRadius: radii.pill,
    borderWidth: 1,
    flexDirection: "row",
    gap: 6,
    paddingHorizontal: 10,
    paddingVertical: 6,
  },
  secureBadgeText: {
    fontSize: 10,
    letterSpacing: 0.25,
  },
  title: {
    fontSize: 31,
    lineHeight: 38,
  },
  compactTitle: {
    fontSize: 27,
    lineHeight: 33,
  },
  subtitle: {
    fontSize: 14,
    lineHeight: 22,
    maxWidth: 560,
  },
  processStrip: {
    alignItems: "center",
    backgroundColor: "rgba(248,250,245,0.05)",
    borderColor: "rgba(248,250,245,0.12)",
    borderCurve: "continuous",
    borderRadius: radii.md,
    borderWidth: 1,
    flexDirection: "row",
    gap: 8,
    padding: 10,
  },
  processStep: {
    alignItems: "center",
    flex: 1,
    gap: 5,
    minWidth: 0,
  },
  processLabel: {
    fontSize: 9,
    lineHeight: 13,
    textAlign: "center",
  },
});
