import { router } from "expo-router";
import { BrainCircuit, Leaf, Radar } from "lucide-react-native";
import { StyleSheet, View } from "react-native";
import Animated, { FadeInDown, FadeInUp } from "react-native-reanimated";
import { AppText } from "@/components/agropilot/app-text";
import { AnimatedPulseButton } from "@/components/agropilot/animated-pulse-button";
import { GlassCard } from "@/components/cards/glass-card";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { PremiumButton } from "@/components/ui/premium-button";
import { colors } from "@/lib/theme";

export function WelcomeScreen() {
  return (
    <AgroGradientBackground>
      <View style={styles.container}>
        <Animated.View entering={FadeInUp.duration(700)} style={styles.logoRow}>
          <View style={styles.logo}>
            <Leaf color={colors.black} size={28} />
            <Radar color={colors.black} size={18} style={styles.logoRadar} />
          </View>
          <AppText weight="extraBold" style={styles.brand}>
            AgroPilot
          </AppText>
        </Animated.View>

        <Animated.View entering={FadeInDown.delay(160).duration(700)} style={styles.hero}>
          <AppText weight="extraBold" style={styles.title}>
            Pilotez vos cultures avec l'intelligence artificielle.
          </AppText>
          <AppText tone="muted" weight="medium" style={styles.subtitle}>
            Diagnostiquez, suivez et prenez de meilleures décisions agricoles depuis votre téléphone.
          </AppText>
        </Animated.View>

        <GlassCard style={styles.insight}>
          <View style={styles.insightRow}>
            <BrainCircuit color={colors.primary} size={24} />
            <View style={styles.insightText}>
              <AppText weight="bold">Votre copilote IA pour cultiver mieux.</AppText>
              <AppText tone="muted" style={styles.insightCopy}>
                Concu pour les producteurs, cooperatives et techniciens agricoles au Gabon.
              </AppText>
            </View>
          </View>
        </GlassCard>

        <View style={styles.actions}>
          <AnimatedPulseButton
            accessibilityLabel="Commencer"
            onPress={() => router.push("/onboarding")}
          >
            <Leaf color={colors.black} size={28} />
          </AnimatedPulseButton>
          <PremiumButton label="Commencer" onPress={() => router.push("/onboarding")} />
          <PremiumButton label="J'ai deja un compte" variant="ghost" onPress={() => router.push("/(auth)/login")} />
        </View>
      </View>
    </AgroGradientBackground>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: "space-between",
    padding: 22,
    paddingBottom: 34,
  },
  logoRow: {
    alignItems: "center",
    flexDirection: "row",
    gap: 12,
    marginTop: 8,
  },
  logo: {
    alignItems: "center",
    backgroundColor: colors.primary,
    borderRadius: 22,
    height: 50,
    justifyContent: "center",
    width: 50,
  },
  logoRadar: {
    position: "absolute",
    right: 8,
    top: 8,
  },
  brand: {
    fontSize: 24,
  },
  hero: {
    gap: 18,
  },
  title: {
    fontSize: 44,
    letterSpacing: -1.5,
    lineHeight: 50,
  },
  subtitle: {
    fontSize: 17,
    lineHeight: 26,
  },
  insight: {
    marginTop: 16,
  },
  insightRow: {
    flexDirection: "row",
    gap: 12,
  },
  insightText: {
    flex: 1,
    gap: 6,
  },
  insightCopy: {
    lineHeight: 20,
  },
  actions: {
    gap: 14,
  },
});
