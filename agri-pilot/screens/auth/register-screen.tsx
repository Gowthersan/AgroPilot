import { router } from "expo-router";
import { Lock, Mail, Phone, UserRound } from "lucide-react-native";
import { useState } from "react";
import { Pressable, StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { GlassCard } from "@/components/cards/glass-card";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { PremiumButton } from "@/components/ui/premium-button";
import { TextField } from "@/components/ui/text-field";
import { colors } from "@/lib/theme";

export function RegisterScreen() {
  const [name, setName] = useState("Morel");
  const [email, setEmail] = useState("morel@agropilot.ga");
  const [phone, setPhone] = useState("+241 77 00 00 00");
  const [password, setPassword] = useState("agropilot");

  return (
    <AgroGradientBackground>
      <View style={styles.container}>
        <View style={styles.header}>
          <AppText weight="extraBold" style={styles.title}>
            Créer votre espace AgroPilot
          </AppText>
          <AppText tone="muted" style={styles.subtitle}>
            Un compte local de démonstration suffit pour explorer le MVP.
          </AppText>
        </View>
        <GlassCard style={styles.form}>
          <TextField icon={<UserRound color={colors.deepGreen} size={18} />} onChangeText={setName} placeholder="Nom complet" value={name} />
          <TextField icon={<Mail color={colors.deepGreen} size={18} />} keyboardType="email-address" onChangeText={setEmail} placeholder="Email" value={email} />
          <TextField icon={<Phone color={colors.deepGreen} size={18} />} keyboardType="phone-pad" onChangeText={setPhone} placeholder="Telephone" value={phone} />
          <TextField icon={<Lock color={colors.deepGreen} size={18} />} onChangeText={setPassword} placeholder="Mot de passe" secureTextEntry value={password} />
          <PremiumButton label="Créer mon compte" onPress={() => router.replace("/(tabs)")} />
        </GlassCard>
        <Pressable onPress={() => router.replace("/(auth)/login")}>
          <AppText tone="muted" weight="bold" style={styles.switchText}>
            Déjà un compte ? Se connecter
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
    gap: 24,
    padding: 22,
  },
  header: {
    gap: 10,
  },
  title: {
    fontSize: 38,
    lineHeight: 44,
  },
  subtitle: {
    fontSize: 16,
    lineHeight: 24,
  },
  form: {
    gap: 13,
  },
  switchText: {
    textAlign: "center",
  },
});
