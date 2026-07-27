import { router } from "expo-router";
import { ActivityIndicator, StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { PremiumButton } from "@/components/ui/premium-button";
import { useSessionBootstrap } from "@/hooks/auth/use-session-bootstrap";
import { colors } from "@/lib/theme";

export function SessionBootstrapScreen() {
  const { isBootstrapping } = useSessionBootstrap();

  return (
    <AgroGradientBackground>
      <View style={styles.container}>
        {isBootstrapping ? <ActivityIndicator color={colors.primary} size="large" /> : null}
        <AppText tone="muted" weight="bold">
          {isBootstrapping ? "Preparation de votre espace terrain..." : "Connectez-vous pour continuer."}
        </AppText>
        {!isBootstrapping ? (
          <View style={styles.actions}>
            <PremiumButton label="Se connecter" onPress={() => router.replace("/(auth)/login")} />
            <PremiumButton label="Creer un compte" variant="ghost" onPress={() => router.replace("/(auth)/register")} />
          </View>
        ) : null}
      </View>
    </AgroGradientBackground>
  );
}

const styles = StyleSheet.create({
  container: {
    alignItems: "center",
    flex: 1,
    gap: 16,
    justifyContent: "center",
    padding: 22,
  },
  actions: {
    alignSelf: "stretch",
    gap: 12,
    marginTop: 8,
  },
});
