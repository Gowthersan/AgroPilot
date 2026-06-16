import { router } from "expo-router";
import { Lock, Mail } from "lucide-react-native";
import { useState } from "react";
import { Pressable, StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { GlassCard } from "@/components/cards/glass-card";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { PremiumButton } from "@/components/ui/premium-button";
import { TextField } from "@/components/ui/text-field";
import { colors } from "@/lib/theme";

export function LoginScreen() {
  const [email, setEmail] = useState("morel@agropilot.ga");
  const [password, setPassword] = useState("agropilot");

  return (
    <AgroGradientBackground>
      <View style={styles.container}>
        <View style={styles.header}>
          <AppText weight="extraBold" style={styles.title}>
            Bon retour
          </AppText>
          <AppText tone="muted" style={styles.subtitle}>
            Connectez-vous pour retrouver vos parcelles et diagnostics.
          </AppText>
        </View>
        <GlassCard style={styles.form}>
          <TextField
            accessibilityLabel="Email"
            icon={<Mail color={colors.deepGreen} size={18} />}
            keyboardType="email-address"
            onChangeText={setEmail}
            placeholder="Email"
            value={email}
          />
          <TextField
            accessibilityLabel="Mot de passe"
            icon={<Lock color={colors.deepGreen} size={18} />}
            onChangeText={setPassword}
            placeholder="Mot de passe"
            secureTextEntry
            value={password}
          />
          <PremiumButton label="Se connecter" onPress={() => router.replace("/(tabs)")} />
          <PremiumButton label="Continuer avec Google" variant="ghost" onPress={() => router.replace("/(tabs)")} />
        </GlassCard>
        <Pressable onPress={() => router.replace("/(auth)/register")}>
          <AppText tone="muted" weight="bold" style={styles.switchText}>
            Pas encore de compte ? Créer un espace
          </AppText>
        </Pressable>
      </View>
    </AgroGradientBackground>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: "center",
    gap: 28,
    padding: 22,
  },
  header: {
    gap: 10,
  },
  title: {
    fontSize: 42,
  },
  subtitle: {
    fontSize: 16,
    lineHeight: 24,
  },
  form: {
    gap: 14,
  },
  switchText: {
    textAlign: "center",
  },
});
