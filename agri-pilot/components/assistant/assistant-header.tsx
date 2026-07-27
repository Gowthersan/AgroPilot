import { Bot, ShieldCheck } from "lucide-react-native";
import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { colors, radii } from "@/lib/theme";

type AssistantHeaderProps = {
  connected: boolean;
};

export function AssistantHeader({ connected }: AssistantHeaderProps) {
  return (
    <View style={styles.header}>
      <View style={styles.botIcon}>
        <Bot color={colors.black} size={25} />
      </View>
      <View style={styles.copy}>
        <View style={styles.titleRow}>
          <AppText weight="extraBold" style={styles.title}>
            Assistant IA
          </AppText>
          <View style={styles.status}>
            <View style={[styles.statusDot, !connected && styles.statusDotMuted]} />
            <AppText tone="muted" weight="bold" style={styles.statusText}>
              {connected ? "NVIDIA connecté" : "Connexion requise"}
            </AppText>
          </View>
        </View>
        <View style={styles.descriptionRow}>
          <ShieldCheck color={colors.primary} size={14} />
          <AppText tone="muted" style={styles.subtitle}>
            Conseils agricoles contextualisés par vos cultures et votre dernier diagnostic.
          </AppText>
        </View>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  header: {
    alignItems: "center",
    flexDirection: "row",
    gap: 12,
  },
  botIcon: {
    alignItems: "center",
    backgroundColor: colors.primary,
    borderRadius: 22,
    height: 50,
    justifyContent: "center",
    width: 50,
  },
  copy: {
    flex: 1,
    gap: 6,
    minWidth: 0,
  },
  titleRow: {
    alignItems: "center",
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 8,
  },
  title: {
    fontSize: 24,
    lineHeight: 30,
  },
  status: {
    alignItems: "center",
    backgroundColor: "rgba(248,250,245,0.08)",
    borderRadius: radii.pill,
    flexDirection: "row",
    gap: 5,
    paddingHorizontal: 8,
    paddingVertical: 5,
  },
  statusDot: {
    backgroundColor: colors.neon,
    borderRadius: 4,
    height: 7,
    width: 7,
  },
  statusDotMuted: {
    backgroundColor: colors.warning,
  },
  statusText: {
    fontSize: 9,
  },
  descriptionRow: {
    alignItems: "flex-start",
    flexDirection: "row",
    gap: 6,
  },
  subtitle: {
    flex: 1,
    fontSize: 11,
    lineHeight: 16,
  },
});
