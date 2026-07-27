import { router } from "expo-router";
import { Lock, Mail, MapPin, Phone, UserRound } from "lucide-react-native";
import { useEffect, useRef, useState } from "react";
import { Pressable, StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { GlassCard } from "@/components/cards/glass-card";
import { AgroGradientBackground } from "@/components/layout/agro-gradient-background";
import { PremiumButton } from "@/components/ui/premium-button";
import { TextField } from "@/components/ui/text-field";
import { useAuthActions } from "@/hooks/auth/use-auth-actions";
import { getApiErrorCopy } from "@/lib/api-error";
import { colors } from "@/lib/theme";

export function RegisterScreen() {
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [location, setLocation] = useState("");
  const [name, setName] = useState("");
  const [password, setPassword] = useState("");
  const [phone, setPhone] = useState("");
  const abortRef = useRef<AbortController | undefined>(undefined);
  const { registerAccount } = useAuthActions();

  useEffect(() => () => abortRef.current?.abort(), []);

  async function submitRegister() {
    if (!name.trim() || !email.trim() || !password) {
      setError("Renseigne au minimum ton nom, ton email et ton mot de passe.");
      return;
    }

    abortRef.current?.abort();
    abortRef.current = new AbortController();
    setError("");
    setIsSubmitting(true);

    try {
      await registerAccount(
        {
          email: email.trim().toLowerCase(),
          full_name: name.trim(),
          location: location.trim() || undefined,
          password,
          phone: phone.trim() || undefined,
          preferred_language: "fr",
        },
        abortRef.current.signal,
      );
      router.replace("/(tabs)/crops");
    } catch (error) {
      if (!isAbortError(error)) {
        setError(getApiErrorCopy(error).message);
      }
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <AgroGradientBackground>
      <View style={styles.container}>
        <View style={styles.header}>
          <AppText weight="extraBold" style={styles.title}>
            Creer votre espace AgroPilot
          </AppText>
          <AppText tone="muted" style={styles.subtitle}>
            Votre espace terrain synchronise cultures, diagnostics et retours de validation.
          </AppText>
        </View>
        <GlassCard style={styles.form}>
          <TextField
            icon={<UserRound color={colors.deepGreen} size={18} />}
            onChangeText={setName}
            placeholder="Nom complet"
            value={name}
          />
          <TextField
            icon={<Mail color={colors.deepGreen} size={18} />}
            keyboardType="email-address"
            onChangeText={setEmail}
            placeholder="Email"
            value={email}
          />
          <TextField
            icon={<Phone color={colors.deepGreen} size={18} />}
            keyboardType="phone-pad"
            onChangeText={setPhone}
            placeholder="Telephone"
            value={phone}
          />
          <TextField
            icon={<MapPin color={colors.deepGreen} size={18} />}
            onChangeText={setLocation}
            placeholder="Localisation"
            value={location}
          />
          <TextField
            icon={<Lock color={colors.deepGreen} size={18} />}
            onChangeText={setPassword}
            placeholder="Mot de passe"
            secureTextEntry
            value={password}
          />
          {error ? (
            <AppText selectable tone="danger" weight="bold" style={styles.error}>
              {error}
            </AppText>
          ) : null}
          <PremiumButton
            disabled={isSubmitting}
            label={isSubmitting ? "Creation..." : "Creer mon compte"}
            onPress={submitRegister}
          />
        </GlassCard>
        <Pressable onPress={() => router.replace("/(auth)/login")}>
          <AppText tone="muted" weight="bold" style={styles.switchText}>
            Deja un compte ? Se connecter
          </AppText>
        </Pressable>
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
    gap: 24,
    justifyContent: "center",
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
  error: {
    fontSize: 13,
    lineHeight: 19,
    textAlign: "center",
  },
});
