import { router } from "expo-router";
import { CircleAlert, Lock, Mail } from "lucide-react-native";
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

export function LoginScreen() {
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [password, setPassword] = useState("");
  const abortRef = useRef<AbortController | undefined>(undefined);
  const { loginWithCredentials } = useAuthActions();

  useEffect(() => () => abortRef.current?.abort(), []);

  async function submitLogin() {
    if (!email.trim() || !password) {
      setError("Renseigne ton email et ton mot de passe.");
      return;
    }

    abortRef.current?.abort();
    abortRef.current = new AbortController();
    setError("");
    setIsSubmitting(true);

    try {
      await loginWithCredentials({ email: email.trim().toLowerCase(), password }, abortRef.current.signal);
      router.replace("/(tabs)/crops");
    } catch (error) {
      if (!isAbortError(error)) {
        setError(getApiErrorCopy(error, "login").message);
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
            Bon retour
          </AppText>
          <AppText tone="muted" style={styles.subtitle}>
            Connectez-vous pour retrouver vos parcelles et diagnostics.
          </AppText>
        </View>
        <GlassCard style={[styles.form, error && styles.formError]}>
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
          {error ? (
            <View accessibilityLiveRegion="polite" style={styles.errorBox}>
              <CircleAlert color={colors.danger} size={18} />
              <AppText selectable tone="danger" weight="bold" style={styles.error}>
                {error}
              </AppText>
            </View>
          ) : null}
          <PremiumButton
            disabled={isSubmitting}
            label={isSubmitting ? "Connexion..." : "Se connecter"}
            onPress={submitLogin}
          />
        </GlassCard>
        <Pressable onPress={() => router.replace("/(auth)/register")}>
          <AppText tone="muted" weight="bold" style={styles.switchText}>
            Pas encore de compte ? Creer un espace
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
    gap: 28,
    justifyContent: "center",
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
  formError: {
    borderColor: "rgba(225,29,72,0.5)",
    borderWidth: 1,
  },
  switchText: {
    textAlign: "center",
  },
  errorBox: {
    alignItems: "center",
    backgroundColor: "rgba(225,29,72,0.14)",
    borderColor: "rgba(225,29,72,0.34)",
    borderRadius: 18,
    borderWidth: 1,
    flexDirection: "row",
    gap: 8,
    paddingHorizontal: 12,
    paddingVertical: 10,
  },
  error: {
    flex: 1,
    fontSize: 13,
    lineHeight: 19,
  },
});
