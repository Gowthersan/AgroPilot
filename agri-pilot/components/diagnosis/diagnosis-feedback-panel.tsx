import { CheckCircle2, Edit3, XCircle } from "lucide-react-native";
import { useState } from "react";
import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { GlassCard } from "@/components/cards/glass-card";
import { PremiumButton } from "@/components/ui/premium-button";
import { TextField } from "@/components/ui/text-field";
import { useDiagnosisFeedback } from "@/hooks/diagnosis/use-diagnosis-feedback";
import { getApiErrorCopy } from "@/lib/api-error";
import { colors } from "@/lib/theme";
import type { DiagnosisAnalysisResult, DiagnosisFeedbackPayload } from "@/types/diagnosis/diagnosis";

type FeedbackMode = "idle" | "correcting" | "sent";

export function DiagnosisFeedbackPanel({ diagnosis }: { diagnosis: DiagnosisAnalysisResult }) {
  const [comment, setComment] = useState("");
  const [correctedCrop, setCorrectedCrop] = useState("");
  const [correctedDisease, setCorrectedDisease] = useState("");
  const [error, setError] = useState("");
  const [mode, setMode] = useState<FeedbackMode>("idle");
  const feedback = useDiagnosisFeedback(diagnosis.id);

  async function submitFeedback(payload: DiagnosisFeedbackPayload) {
    setError("");

    try {
      await feedback.mutateAsync(payload);
      setMode("sent");
    } catch (error) {
      setError(getApiErrorCopy(error).message);
    }
  }

  if (mode === "sent") {
    return (
      <GlassCard style={styles.card}>
        <AppText weight="extraBold" style={styles.title}>
          Merci, retour enregistre
        </AppText>
        <AppText tone="muted" style={styles.copy}>
          Votre validation aide AgroPilot a ameliorer les prochains diagnostics.
        </AppText>
      </GlassCard>
    );
  }

  return (
    <GlassCard style={styles.card}>
      <AppText weight="extraBold" style={styles.title}>
        Valider ce diagnostic
      </AppText>
      <AppText tone="muted" style={styles.copy}>
        Confirmez, corrigez ou rejetez le resultat apres observation terrain.
      </AppText>

      <View style={styles.actions}>
        <PremiumButton
          disabled={feedback.isPending}
          icon={<CheckCircle2 color={colors.black} size={18} />}
          label="Confirmer"
          onPress={() => submitFeedback({ validation: "confirmed", useful_decisions: getUsefulDecisions(diagnosis) })}
        />
        <PremiumButton
          disabled={feedback.isPending}
          icon={<Edit3 color={colors.cream} size={18} />}
          label="Corriger"
          variant="ghost"
          onPress={() => setMode("correcting")}
        />
        <PremiumButton
          disabled={feedback.isPending}
          icon={<XCircle color={colors.danger} size={18} />}
          label="Rejeter"
          variant="danger"
          onPress={() => submitFeedback({ comment, validation: "rejected" })}
        />
      </View>

      {mode === "correcting" ? (
        <View style={styles.form}>
          <TextField onChangeText={setCorrectedCrop} placeholder="Culture corrigee" value={correctedCrop} />
          <TextField onChangeText={setCorrectedDisease} placeholder="Maladie corrigee" value={correctedDisease} />
          <TextField onChangeText={setComment} placeholder="Commentaire" value={comment} />
          <PremiumButton
            disabled={feedback.isPending}
            label={feedback.isPending ? "Envoi..." : "Envoyer la correction"}
            onPress={() =>
              submitFeedback({
                comment: comment.trim() || undefined,
                corrected_crop: correctedCrop.trim() || undefined,
                corrected_disease: correctedDisease.trim() || undefined,
                validation: "corrected",
              })
            }
          />
        </View>
      ) : null}

      {error ? (
        <AppText selectable tone="danger" weight="bold" style={styles.error}>
          {error}
        </AppText>
      ) : null}
    </GlassCard>
  );
}

function getUsefulDecisions(diagnosis: DiagnosisAnalysisResult) {
  return diagnosis.decisions?.map((decision) => decision.title ?? decision.action ?? "Action recommandee");
}

const styles = StyleSheet.create({
  card: {
    gap: 14,
  },
  title: {
    fontSize: 21,
  },
  copy: {
    lineHeight: 20,
  },
  actions: {
    gap: 10,
  },
  form: {
    gap: 10,
  },
  error: {
    fontSize: 13,
    lineHeight: 19,
    textAlign: "center",
  },
});
