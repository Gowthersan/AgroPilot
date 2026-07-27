import { CheckCircle2, MapPin, Sprout } from "lucide-react-native";
import { StyleSheet, View } from "react-native";
import { AppText } from "@/components/agropilot/app-text";
import { CropSelectionList } from "@/components/crops/crop-selection-list";
import { DiagnosisSectionHeader } from "@/components/diagnosis/diagnosis-section-header";
import { colors, radii } from "@/lib/theme";
import type { Crop } from "@/types";

type DiagnosisCropSectionProps = {
  crops: Crop[];
  isFetching: boolean;
  onSelect: (cropId: string) => void;
  selectedCrop?: Crop;
  selectedCropId?: string;
};

export function DiagnosisCropSection({
  crops,
  isFetching,
  onSelect,
  selectedCrop,
  selectedCropId,
}: DiagnosisCropSectionProps) {
  return (
    <View style={styles.section}>
      <DiagnosisSectionHeader
        description="La culture détermine les classes de maladies examinées et évite de mélanger les résultats entre espèces."
        eyebrow="Étape 2"
        title="Choisir la culture analysée"
      />
      <CropSelectionList crops={crops} selectedCropId={selectedCropId} onSelect={onSelect} />
      {selectedCrop ? <SelectedCropSummary crop={selectedCrop} /> : null}
      {!isFetching && crops.length === 0 ? (
        <AppText tone="muted">
          Aucune culture disponible. Rechargez la liste depuis votre compte.
        </AppText>
      ) : null}
    </View>
  );
}

function SelectedCropSummary({ crop }: { crop: Crop }) {
  return (
    <View style={styles.cropSummary}>
      <View style={styles.summaryIcon}>
        <Sprout color={colors.black} size={19} />
      </View>
      <View style={styles.summaryCopy}>
        <AppText weight="bold" style={styles.summaryTitle}>
          {crop.name} sélectionné
        </AppText>
        <View style={styles.summaryMeta}>
          <MapPin color={colors.muted} size={13} />
          <AppText tone="muted" style={styles.summaryText}>
            {crop.plot || "Parcelle non renseignée"} ·{" "}
            {crop.location || "Localisation non renseignée"}
          </AppText>
        </View>
      </View>
      <CheckCircle2 color={colors.primary} size={22} />
    </View>
  );
}

const styles = StyleSheet.create({
  section: {
    gap: 14,
  },
  cropSummary: {
    alignItems: "center",
    backgroundColor: "rgba(248,250,245,0.06)",
    borderColor: "rgba(248,250,245,0.14)",
    borderCurve: "continuous",
    borderRadius: radii.md,
    borderWidth: 1,
    flexDirection: "row",
    gap: 12,
    padding: 13,
  },
  summaryIcon: {
    alignItems: "center",
    backgroundColor: colors.primary,
    borderRadius: 16,
    height: 38,
    justifyContent: "center",
    width: 38,
  },
  summaryCopy: {
    flex: 1,
    gap: 4,
    minWidth: 0,
  },
  summaryTitle: {
    fontSize: 13,
  },
  summaryMeta: {
    alignItems: "center",
    flexDirection: "row",
    gap: 5,
  },
  summaryText: {
    flex: 1,
    fontSize: 10,
  },
});
