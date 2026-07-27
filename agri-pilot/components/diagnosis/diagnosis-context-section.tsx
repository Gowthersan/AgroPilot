import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { DiagnosisSectionHeader } from "@/components/diagnosis/diagnosis-section-header";
import { TextField } from "@/components/ui/text-field";
import { radii } from "@/lib/theme";

type DiagnosisContextSectionProps = {
  notes: string;
  onNotesChange: (value: string) => void;
  onSymptomsChange: (value: string) => void;
  symptoms: string;
};

export function DiagnosisContextSection({
  notes,
  onNotesChange,
  onSymptomsChange,
  symptoms,
}: DiagnosisContextSectionProps) {
  return (
    <View style={styles.section}>
      <DiagnosisSectionHeader
        description="Ces informations ne remplacent pas la photo, mais elles aident le conseiller IA à formuler des recommandations plus utiles."
        eyebrow="Contexte optionnel"
        title="Ajouter vos observations"
      />
      <FieldBlock
        hint="Exemple : taches brunes, feuilles jaunes, bords secs."
        label="Symptômes visibles"
      >
        <TextField
          containerStyle={styles.textArea}
          multiline
          onChangeText={onSymptomsChange}
          placeholder="Décrivez ce que vous observez sur la plante..."
          style={styles.textAreaInput}
          textAlignVertical="top"
          value={symptoms}
        />
      </FieldBlock>
      <FieldBlock
        hint="Ajoutez si utile la météo récente, l’arrosage ou les traitements appliqués."
        label="Notes terrain"
      >
        <TextField
          containerStyle={styles.textArea}
          multiline
          onChangeText={onNotesChange}
          placeholder="Contexte de la parcelle, évolution, interventions..."
          style={styles.textAreaInput}
          textAlignVertical="top"
          value={notes}
        />
      </FieldBlock>
    </View>
  );
}

function FieldBlock({
  children,
  hint,
  label,
}: {
  children: React.ReactNode;
  hint: string;
  label: string;
}) {
  return (
    <View style={styles.fieldBlock}>
      <AppText weight="bold" style={styles.fieldLabel}>
        {label}
      </AppText>
      {children}
      <AppText tone="muted" style={styles.fieldHint}>
        {hint}
      </AppText>
    </View>
  );
}

const styles = StyleSheet.create({
  section: {
    gap: 14,
  },
  fieldBlock: {
    gap: 7,
  },
  fieldLabel: {
    fontSize: 13,
  },
  fieldHint: {
    fontSize: 10,
    lineHeight: 15,
    paddingHorizontal: 4,
  },
  textArea: {
    alignItems: "flex-start",
    borderRadius: radii.md,
    minHeight: 88,
    paddingVertical: 4,
  },
  textAreaInput: {
    minHeight: 78,
    paddingVertical: 12,
  },
});
