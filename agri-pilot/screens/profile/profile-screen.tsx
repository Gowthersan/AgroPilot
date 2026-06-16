import { Bell, Database, Globe2, Info, Languages, Moon, UserRound } from "lucide-react-native";
import { ScrollView, StyleSheet, Switch, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { GlassCard } from "@/components/cards/glass-card";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { colors } from "@/lib/theme";

export function ProfileScreen() {
  return (
    <AgroGradientBackground>
      <ScrollView contentInsetAdjustmentBehavior="automatic" contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <View style={styles.profile}>
          <View style={styles.avatar}>
            <UserRound color={colors.black} size={34} />
          </View>
          <View style={styles.profileText}>
            <AppText weight="extraBold" style={styles.name}>
              Morel
            </AppText>
            <AppText tone="muted">Producteur pilote - Libreville / Akanda</AppText>
          </View>
        </View>

        <GlassCard>
          <SettingRow icon={<Languages color={colors.primary} size={22} />} title="Langue" value="Français" />
          <SettingRow icon={<Globe2 color={colors.primary} size={22} />} title="Cultures suivies" value="Manioc, tomate, bananier" />
          <SettingRow icon={<Bell color={colors.primary} size={22} />} title="Notifications" value="Rappels actifs" toggle />
          <SettingRow icon={<Moon color={colors.primary} size={22} />} title="Mode sombre" value="Toujours actif" toggle />
        </GlassCard>

        <GlassCard>
          <SettingRow icon={<Database color={colors.primary} size={22} />} title="Données locales" value="Diagnostics et cultures mockés" />
          <SettingRow icon={<Info color={colors.primary} size={22} />} title="À propos d'AgroPilot" value="MVP IA AgriTech pour le Gabon" />
        </GlassCard>

        <AppText tone="muted" style={styles.footer}>
          AgroPilot combine diagnostic photo, historique, recommandations et assistant IA. Les resultats du MVP sont simules pour la demonstration.
        </AppText>
      </ScrollView>
    </AgroGradientBackground>
  );
}

function SettingRow({ icon, title, value, toggle }: { icon: React.ReactNode; title: string; value: string; toggle?: boolean }) {
  return (
    <View style={styles.row}>
      <View style={styles.rowIcon}>{icon}</View>
      <View style={styles.rowText}>
        <AppText weight="bold">{title}</AppText>
        <AppText tone="muted" style={styles.rowValue}>
          {value}
        </AppText>
      </View>
      {toggle ? <Switch value trackColor={{ true: colors.primary }} /> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  content: {
    gap: 18,
    padding: 22,
    paddingBottom: 130,
  },
  profile: {
    alignItems: "center",
    flexDirection: "row",
    gap: 14,
  },
  avatar: {
    alignItems: "center",
    backgroundColor: colors.primary,
    borderRadius: 34,
    height: 68,
    justifyContent: "center",
    width: 68,
  },
  profileText: {
    flex: 1,
    gap: 4,
  },
  name: {
    fontSize: 34,
  },
  row: {
    alignItems: "center",
    flexDirection: "row",
    gap: 12,
    paddingVertical: 10,
  },
  rowIcon: {
    alignItems: "center",
    backgroundColor: "rgba(152,204,107,0.14)",
    borderRadius: 18,
    height: 38,
    justifyContent: "center",
    width: 38,
  },
  rowText: {
    flex: 1,
    gap: 4,
  },
  rowValue: {
    fontSize: 12,
  },
  footer: {
    lineHeight: 22,
    textAlign: "center",
  },
});
